import logging
import asyncio
from typing import List, Optional
from prisma.models import Session
from src.repositories.session_repository import session_repository

logger = logging.getLogger("autonomous_platform.services.session")

class SessionService:
    async def create_session(self, goal_id: str) -> Session:
        """Business logic to initialize an execution session and trigger agents."""
        logger.info(f"Initializing session under goal ID: {goal_id}")
        session = await session_repository.create(goal_id)
        
        # Fire-and-forget orchestration run in the background (we will hook our actual 
        # LangGraph Orchestrator here in Phase 4 / 6!)
        asyncio.create_task(self._trigger_workflow_orchestration(session.id))
        
        return session

    async def get_session_by_id(self, session_id: str) -> Optional[Session]:
        """Business logic to fetch execution details and relationships."""
        logger.info(f"Retrieving execution details for session ID: {session_id}")
        return await session_repository.get_by_id(session_id)

    async def _trigger_workflow_orchestration(self, session_id: str):
        """Asynchronously trigger the LangGraph orchestration flow for the session."""
        try:
            logger.info(f"[Orchestrator] Starting background multi-agent flow for session: {session_id}")
            from src.graphs.workflow_graph import workflow_graph
            
            # Initialize the shared WorkflowState structure
            initial_state = {
                "session_id": session_id,
                "goal_id": "",
                "goal_title": "",
                "goal_desc": "",
                "tasks": [],
                "research_findings": "",
                "validation_results": [],
                "critic_feedback": "",
                "approved": False,
                "iteration": 0,
                "report_content": "",
                "errors": []
            }
            
            # Asynchronously invoke our LangGraph execution pipeline
            await workflow_graph.ainvoke(initial_state)
            logger.info(f"[Orchestrator] Finished background workflow execution for session: {session_id}")
        except Exception as e:
            logger.error(f"[Orchestrator] Error running background flow for session {session_id}: {e}", exc_info=True)
            await session_repository.update_status(session_id, "FAILED")


session_service = SessionService()
