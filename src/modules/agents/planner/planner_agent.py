import logging
from typing import List, Dict, Any
from src.modules.agents.base.base_agent import BaseAgent
from src.modules.agents.planner.planner_prompt import PLANNER_SYSTEM_PROMPT
from src.modules.agents.planner.planner_parser import PlannerParser
from langchain_core.messages import SystemMessage, HumanMessage

logger = logging.getLogger("autonomous_platform.agents.planner")

class PlannerAgent(BaseAgent):
    def __init__(self, provider: str = "openai", model_name: str = "gpt-4o-mini", temperature: float = 0.2):
        super().__init__(
            name="OrchestrationPlanner",
            agent_type="PLANNER",
            provider=provider,
            model_name=model_name,
            temperature=temperature
        )

    async def generate_plan(self, goal_title: str, goal_description: str = "") -> List[Dict[str, Any]]:
        """Decompose a high-level goal into structured JSON subtasks."""
        logger.info(f"Generating workflow execution plan for goal: '{goal_title}'")
        
        goal_content = f"Goal Title: {goal_title}\nGoal Description: {goal_description if goal_description else 'No description provided'}"
        messages = [
            SystemMessage(content=PLANNER_SYSTEM_PROMPT),
            HumanMessage(content=goal_content)
        ]
        
        try:
            response = await self.llm.ainvoke(messages)
            raw_content = response.content
            logger.info(f"Planner LLM returned raw content of length {len(raw_content)}")
            
            plan = PlannerParser.parse_plan(raw_content)
            logger.info(f"Successfully generated and parsed plan with {len(plan)} subtasks.")
            return plan
        except Exception as e:
            logger.warning(f"Failed to generate plan via LLM: {e}. Falling back to dry-run mock plan.")
            
            # Dynamic goal-aware mock subtasks
            lower_goal = goal_title.lower()
            if "cyber" in lower_goal or "fintech" in lower_goal or "security" in lower_goal:
                return [
                    {
                        "title": "Cybersecurity & Fintech Risk Assessment",
                        "description": "Perform deep research on threat models, cybersecurity risks, and regulatory standards for modern fintech startups.",
                        "dependencies": []
                    },
                    {
                        "title": "Security Compliance Audit",
                        "description": "Review industry best practices (e.g. ISO 27001, SOC2, PCI-DSS compliance) suited for fintech startups.",
                        "dependencies": ["Cybersecurity & Fintech Risk Assessment"]
                    },
                    {
                        "title": "Synthesis & Mitigation Reporting",
                        "description": "Outline key threat mitigations and synthesize the risk management framework into the final report.",
                        "dependencies": ["Security Compliance Audit"]
                    }
                ]
            else:
                return [
                    {
                        "title": "Topic Requirements Analysis",
                        "description": f"Identify the primary goals, target audience, and research domains for: '{goal_title}'.",
                        "dependencies": []
                    },
                    {
                        "title": "Data Gathering & Research",
                        "description": "Perform comprehensive factual gathering, identifying technical details and benchmarks.",
                        "dependencies": ["Topic Requirements Analysis"]
                    },
                    {
                        "title": "Executive Report Formulation",
                        "description": "Synthesize the gathered findings into clear, structured executive highlights.",
                        "dependencies": ["Data Gathering & Research"]
                    }
                ]

