from typing import List, Optional
from prisma.models import Session
from src.infrastructure.database.prisma_client import db

class SessionRepository:
    async def create(self, goal_id: str) -> Session:
        """Create a new session record under a given goal."""
        return await db.session.create(
            data={
                "goalId": goal_id,
                "status": "RUNNING"
            }
        )

    async def get_by_id(self, session_id: str) -> Optional[Session]:
        """Fetch a session by ID including all child relations (goal, tasks, agents, reports)."""
        return await db.session.find_unique(
            where={"id": session_id},
            include={
                "goal": True,
                "tasks": True,
                "agents": True,
                "reports": True
            }
        )

    async def get_all_by_goal(self, goal_id: str) -> List[Session]:
        """Fetch all execution sessions belonging to a specific goal."""
        return await db.session.find_many(
            where={"goalId": goal_id},
            order={"createdAt": "desc"}
        )

    async def update_status(self, session_id: str, status: str) -> Optional[Session]:
        """Update the status of a session."""
        return await db.session.update(
            where={"id": session_id},
            data={"status": status}
        )

session_repository = SessionRepository()
