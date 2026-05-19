import logging
import asyncio
from typing import Dict, Any, List
from langgraph.graph import StateGraph, END

from src.graphs.workflow_state import WorkflowState
from src.repositories.goal_repository import goal_repository
from src.repositories.session_repository import session_repository
from src.repositories.task_repository import task_repository
from src.repositories.agent_repository import agent_repository
from src.repositories.report_repository import report_repository

from src.modules.agents.planner.planner_agent import PlannerAgent
from src.modules.agents.research.research_agent import ResearchAgent
from src.modules.agents.validator.validator_agent import validator_agent
from src.modules.agents.critic.critic_agent import critic_agent
from src.modules.agents.reporter.reporter_agent import reporter_agent
from src.websocket.broadcaster import broadcaster

logger = logging.getLogger("autonomous_platform.graphs.workflow")

# Node 1: Decompose goal into subtasks via Planner Agent
async def planner_node(state: WorkflowState) -> Dict[str, Any]:
    session_id = state["session_id"]
    logger.info(f"[Planner Node] Generating execution plan for session: {session_id}")
    
    # 1. Fetch Goal details
    session = await session_repository.get_by_id(session_id)
    if not session or not session.goal:
        raise ValueError(f"Session or Goal not found for ID: {session_id}")
        
    goal_title = session.goal.title
    goal_desc = session.goal.description or ""
    
    await broadcaster.broadcast_status(
        session_id, "PLANNING_STARTED", f"Planner agent started decomposing goal: '{goal_title}'"
    )
    
    # Update Session status in Database
    await session_repository.update_status(session_id, "PLANNING")
    await goal_repository.update_status(session.goalId, "ACTIVE")
    
    # 2. Register Planner Agent in Postgres
    db_planner = await agent_repository.create(session_id, "PlannerAgent", "PLANNER")
    await agent_repository.update_status(db_planner.id, "BUSY")
    
    # 3. Generate the execution plan
    planner = PlannerAgent()
    try:
        plan = await planner.generate_plan(goal_title, goal_desc)
    except Exception as e:
        logger.error(f"Planner failed: {e}")
        await agent_repository.update_status(db_planner.id, "ERROR")
        await broadcaster.broadcast_status(session_id, "PLANNING_FAILED", f"Planner failed: {str(e)}")
        return {"errors": [f"Planner failed: {str(e)}"]}
        
    await agent_repository.update_status(db_planner.id, "IDLE")
    
    # 4. Save planned subtasks to PostgreSQL
    saved_tasks = []
    for task_def in plan:
        title = task_def.get("title", "Untitled Subtask")
        desc = task_def.get("description", "")
        deps = task_def.get("dependencies", [])
        
        db_task = await task_repository.create(
            session_id=session_id,
            title=title,
            description=desc,
            dependencies=deps
        )
        saved_tasks.append({
            "id": db_task.id,
            "title": db_task.title,
            "description": db_task.description,
            "dependencies": deps,
            "status": "PENDING",
            "result": None
        })
        
    # 5. Register Researcher Agent in Postgres
    await agent_repository.create(session_id, "ResearcherAgent", "RESEARCHER")
    
    await broadcaster.broadcast_status(
        session_id,
        "PLANNING_COMPLETED",
        f"Planner successfully decomposed goal into {len(saved_tasks)} subtasks",
        {"tasks": saved_tasks}
    )
    
    return {
        "goal_id": session.goalId,
        "goal_title": goal_title,
        "goal_desc": goal_desc,
        "tasks": saved_tasks,
        "errors": []
    }


# Node 2: Run Research Agents (fan-out / fan-in parallel execution)
async def research_node(state: WorkflowState) -> Dict[str, Any]:
    session_id = state["session_id"]
    tasks = state["tasks"]
    critic_feedback = state.get("critic_feedback", "")
    logger.info(f"[Research Node] Executing tasks for session {session_id}. Batching dependencies...")
    
    await session_repository.update_status(session_id, "RESEARCHING")
    
    # Find active researcher agent tracker in DB
    db_agents = await agent_repository.get_all_by_session(session_id)
    researcher_db = next((a for a in db_agents if a.type == "RESEARCHER"), None)
    if researcher_db:
        await agent_repository.update_status(researcher_db.id, "BUSY")
        
    researcher = ResearchAgent()
    
    # Map tasks by title to monitor completed results during the session
    completed_task_results: Dict[str, str] = {
        t["title"]: t["result"] for t in tasks if t["result"] is not None
    }
    
    # Build list of tasks to execute (those that don't have results yet)
    pending_tasks = [t for t in tasks if t["result"] is None]
    
    await broadcaster.broadcast_status(
        session_id, "RESEARCH_STARTED", f"Research agents starting parallel execution of {len(pending_tasks)} pending subtasks"
    )
    
    # Dynamic topological batch execution (Fan-out / Fan-in parallel batches)
    while pending_tasks:
        # 1. Identify tasks whose dependencies are fully completed
        ready_batch = []
        for task in pending_tasks:
            deps = task.get("dependencies") or []
            if all(dep in completed_task_results for dep in deps):
                ready_batch.append(task)
                
        if not ready_batch:
            # Dependency deadlock occurred, fallback to run whatever is left
            logger.warning("Dependency deadlock detected. Executing remaining tasks sequentially.")
            ready_batch = [pending_tasks[0]]
            
        logger.info(f"[Research Node] Spawning parallel execution fan-out for {len(ready_batch)} tasks...")
        
        await broadcaster.broadcast_status(
            session_id, "RESEARCH_BATCH_READY", f"Spawning parallel execution fan-out for batch of {len(ready_batch)} tasks",
            {"ready_tasks": [t["title"] for t in ready_batch]}
        )
        
        # 2. Spawn concurrent researchers asynchronously (fan-out)
        async def run_single_research_task(t):
            # Compile dependent results as context
            deps = t.get("dependencies") or []
            context_pieces = []
            for dep in deps:
                res = completed_task_results.get(dep, "No findings recorded.")
                context_pieces.append(f"=== Dependency: {dep} ===\n{res}")
            
            if critic_feedback:
                context_pieces.append(f"=== Critic Polishing Guidance ===\n{critic_feedback}")
                
            context_str = "\n\n".join(context_pieces)
            
            # Update task in DB
            await task_repository.update_status(t["id"], "RUNNING")
            await broadcaster.broadcast_status(
                session_id, "TASK_RUNNING", f"Research agent started task: '{t['title']}'",
                {"task_id": t["id"], "title": t["title"]}
            )
            
            # Run LLM ReAct research
            result = await researcher.execute_task(t["title"], t["description"], context_str)
            
            # Save task completed status in DB
            await task_repository.update_status(t["id"], "COMPLETED", result)
            await broadcaster.broadcast_status(
                session_id, "TASK_COMPLETED", f"Research agent finished task: '{t['title']}'",
                {"task_id": t["id"], "title": t["title"], "result_preview": result[:200]}
            )
            return t["title"], result
            
        # Gather concurrent results (fan-in)
        batch_results = await asyncio.gather(*(run_single_research_task(t) for t in ready_batch))
        
        # 3. Save results to session state
        for title, res in batch_results:
            completed_task_results[title] = res
            # Update state tasks array
            for t in tasks:
                if t["title"] == title:
                    t["result"] = res
                    t["status"] = "COMPLETED"
                    
        # Remove completed batch from pending list
        pending_titles = [t["title"] for t in ready_batch]
        pending_tasks = [t for t in pending_tasks if t["title"] not in pending_titles]
        
    if researcher_db:
        await agent_repository.update_status(researcher_db.id, "IDLE")
        
    # Compile a single massive context string of all results for validation/reporting
    compiled_findings_list = []
    for title, res in completed_task_results.items():
        compiled_findings_list.append(f"### Subtask: {title}\n{res}")
    compiled_findings = "\n\n".join(compiled_findings_list)
    
    await broadcaster.broadcast_status(
        session_id, "RESEARCH_COMPLETED", "All subtasks gathered and compiled successfully into findings."
    )
    
    return {
        "tasks": tasks,
        "research_findings": compiled_findings
    }


# Node 3: Validate research outcomes for truthfulness & completeness
async def validation_node(state: WorkflowState) -> Dict[str, Any]:
    session_id = state["session_id"]
    tasks = state["tasks"]
    logger.info(f"[Validation Node] Validating task outcomes for session: {session_id}")
    
    await session_repository.update_status(session_id, "VALIDATING")
    await broadcaster.broadcast_status(
        session_id, "VALIDATING_STARTED", f"Validator agent starting quality audit on {len(tasks)} task outcomes..."
    )
    
    # Register Validator Agent in DB
    db_validator = await agent_repository.create(session_id, "ValidatorAgent", "VALIDATOR")
    await agent_repository.update_status(db_validator.id, "BUSY")
    
    validation_results = []
    for t in tasks:
        # Validate each individual task findings
        outcome = await validator_agent.validate_task(t["title"], t["description"], t["result"] or "")
        validation_results.append({
            "task_id": t["id"],
            "title": t["title"],
            "valid": outcome.get("valid", True),
            "reason": outcome.get("reason", "")
        })
        
    await agent_repository.update_status(db_validator.id, "IDLE")
    
    await broadcaster.broadcast_status(
        session_id, "VALIDATING_COMPLETED", "Validator completed audit checks.",
        {"results": validation_results}
    )
    
    return {"validation_results": validation_results}

# Node 4: Critique and review synthesized research
async def critic_node(state: WorkflowState) -> Dict[str, Any]:
    session_id = state["session_id"]
    goal_title = state["goal_title"]
    findings = state["research_findings"]
    iteration = state.get("iteration", 0)
    logger.info(f"[Critic Node] Analyzing findings for goal: '{goal_title}', Iteration: {iteration}")
    
    await session_repository.update_status(session_id, "CRITIQUING")
    await broadcaster.broadcast_status(
        session_id, "CRITIQUING_STARTED", f"Critic agent reviewing compiled research (Iteration: {iteration+1})"
    )
    
    # Register Critic Agent in DB
    db_critic = await agent_repository.create(session_id, "CriticAgent", "CRITIC")
    await agent_repository.update_status(db_critic.id, "BUSY")
    
    # Run the critic
    outcome = await critic_agent.critique_findings(goal_title, findings)
    
    # Check validation fails too - if any validation failed, force approved = False
    validation_results = state.get("validation_results") or []
    any_invalid = any(not vr["valid"] for vr in validation_results)
    
    approved = outcome.get("approved", True)
    feedback = outcome.get("feedback", "")
    
    if any_invalid:
        approved = False
        invalid_reasons = "; ".join([f"Task '{v['title']}' failed: {v['reason']}" for v in validation_results if not v["valid"]])
        feedback = f"Critic forced rejection because validation failed: {invalid_reasons}. Feedback: {feedback}"
        
    await agent_repository.update_status(db_critic.id, "IDLE")
    
    # Safe guard: Maximum of 2 critiques loops to prevent infinite token usage
    if not approved and iteration >= 1:
        logger.warning(f"Reaching max critique iteration limit ({iteration+1}). Forcing approval to generate final report.")
        approved = True
        feedback = f"Maximum corrections reached. Approved with final feedback: {feedback}"
        
    await broadcaster.broadcast_status(
        session_id, "CRITIQUING_COMPLETED", f"Critic review finished. Approved: {approved}",
        {"approved": approved, "feedback": feedback, "iteration": iteration + 1}
    )
    
    return {
        "approved": approved,
        "critic_feedback": feedback,
        "iteration": iteration + 1
    }

# Node 5: Reporter Agent builds final Markdown document
async def reporter_node(state: WorkflowState) -> Dict[str, Any]:
    session_id = state["session_id"]
    goal_title = state["goal_title"]
    findings = state["research_findings"]
    feedback = state.get("critic_feedback", "")
    logger.info(f"[Reporter Node] Generating final executive report for goal: '{goal_title}'")
    
    await session_repository.update_status(session_id, "REPORTING")
    await broadcaster.broadcast_status(
        session_id, "REPORTING_STARTED", "Reporter agent is organizing findings into executive summary report..."
    )
    
    # Register Reporter Agent in DB
    db_reporter = await agent_repository.create(session_id, "ReporterAgent", "REPORTER")
    await agent_repository.update_status(db_reporter.id, "BUSY")
    
    # Generate final report
    report_content = await reporter_agent.generate_report(goal_title, findings, feedback)
    
    # Save Report to PostgreSQL
    await report_repository.create(
        session_id=session_id,
        title=f"Final Report: {goal_title}",
        content=report_content,
        format_type="MARKDOWN"
    )
    
    await agent_repository.update_status(db_reporter.id, "IDLE")
    
    # Finalize Goal & Session status
    await session_repository.update_status(session_id, "COMPLETED")
    await goal_repository.update_status(state["goal_id"], "COMPLETED")
    
    await broadcaster.broadcast_status(
        session_id, "REPORTING_COMPLETED", f"Reporter finished compiling final Markdown document for goal '{goal_title}'"
    )
    
    return {"report_content": report_content}


# Routing logic: Decide whether to loop back to research or finish to reporter
def should_continue(state: WorkflowState):
    if state["approved"]:
        logger.info("[Routing] Findings approved! Progressing to final reporting.")
        return "reporter"
    else:
        logger.info(f"[Routing] Gaps identified. Routing back to Research Agent for self-correction. Iteration: {state['iteration']}")
        # Clear subtask result states for invalid tasks so researchers run them again with critic feedback
        validation_results = state.get("validation_results") or []
        invalid_titles = [vr["title"] for vr in validation_results if not vr["valid"]]
        
        for t in state["tasks"]:
            if t["title"] in invalid_titles or not state["approved"]:
                # Force reset result to None so researcher re-executes
                t["result"] = None
                t["status"] = "PENDING"
                
        return "researcher"

# --- Graph Assembly ---
workflow = StateGraph(WorkflowState)

# Add Nodes
workflow.add_node("planner", planner_node)
workflow.add_node("researcher", research_node)
workflow.add_node("validator", validation_node)
workflow.add_node("critic", critic_node)
workflow.add_node("reporter", reporter_node)

# Set Entry Point
workflow.set_entry_point("planner")

# Add Static Edges
workflow.add_edge("planner", "researcher")
workflow.add_edge("researcher", "validator")
workflow.add_edge("validator", "critic")

# Add Conditional Route Edges from Critic
workflow.add_conditional_edges(
    "critic",
    should_continue,
    {
        "researcher": "researcher",
        "reporter": "reporter"
    }
)

# Set Finish Edge
workflow.add_edge("reporter", END)

# Compile the Graph
workflow_graph = workflow.compile()
