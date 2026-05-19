import logging
from typing import List, Optional
from prisma.models import Goal
from src.repositories.goal_repository import goal_repository

logger = logging.getLogger("autonomous_platform.services.goal")

class GoalService:
    async def create_goal(self, title: str, description: Optional[str] = None) -> Goal:
        """Business logic to register a high-level user goal."""
        logger.info(f"Creating high-level goal: '{title}'")
        return await goal_repository.create(title, description)

    async def get_goal_by_id(self, goal_id: str) -> Optional[Goal]:
        """Business logic to fetch a goal and its history."""
        logger.info(f"Retrieving goal info for ID: {goal_id}")
        return await goal_repository.get_by_id(goal_id)

    async def get_all_goals(self) -> List[Goal]:
        """Business logic to fetch all goals."""
        logger.info("Retrieving all user goals")
        return await goal_repository.get_all()

goal_service = GoalService()
