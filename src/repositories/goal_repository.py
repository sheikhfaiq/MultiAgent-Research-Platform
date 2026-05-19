from typing import List, Optional
from prisma.models import Goal
from src.infrastructure.database.prisma_client import db

class GoalRepository:
    async def create(self, title: str, description: Optional[str] = None) -> Goal:
        """Create a new goal record."""
        return await db.goal.create(
            data={
                "title": title,
                "description": description,
                "status": "PENDING"
            }
        )

    async def get_by_id(self, goal_id: str) -> Optional[Goal]:
        """Fetch a goal by its primary ID including its execution sessions."""
        return await db.goal.find_unique(
            where={"id": goal_id},
            include={"sessions": True}
        )

    async def get_all(self) -> List[Goal]:
        """Fetch all goals, ordered by creation date."""
        return await db.goal.find_many(
            order={"createdAt": "desc"}
        )

    async def update_status(self, goal_id: str, status: str) -> Optional[Goal]:
        """Update the progress status of a goal."""
        return await db.goal.update(
            where={"id": goal_id},
            data={"status": status}
        )

    async def delete(self, goal_id: str) -> Optional[Goal]:
        """Delete a goal by its primary ID."""
        return await db.goal.delete(
            where={"id": goal_id}
        )

goal_repository = GoalRepository()
