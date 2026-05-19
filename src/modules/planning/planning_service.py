import logging
from typing import List, Dict
from src.modules.planning.task_decomposer import TaskDecomposer

logger = logging.getLogger("autonomous_platform.planning")

class PlanningService:
    async def create_plan(self, goal_title: str, goal_description: str = "") -> List[Dict[str, object]]:
        """Generate a sequence of subtasks from a high-level goal."""
        logger.info(f"PlanningService creating plan for goal: {goal_title}")
        return TaskDecomposer.decompose(goal_title, goal_description)

planning_service = PlanningService()
