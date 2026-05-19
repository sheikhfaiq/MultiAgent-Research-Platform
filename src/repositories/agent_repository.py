from typing import List, Optional
from prisma.models import Agent
from src.infrastructure.database.prisma_client import db

class AgentRepository:
    async def create(self, session_id: str, name: str, agent_type: str) -> Agent:
        """Create a new AI agent tracker record."""
        return await db.agent.create(
            data={
                "sessionId": session_id,
                "name": name,
                "type": agent_type,
                "status": "IDLE"
            }
        )

    async def get_by_id(self, agent_id: str) -> Optional[Agent]:
        """Fetch an agent record by ID."""
        return await db.agent.find_unique(
            where={"id": agent_id}
        )

    async def get_all_by_session(self, session_id: str) -> List[Agent]:
        """Fetch all agents active inside a session."""
        return await db.agent.find_many(
            where={"sessionId": session_id}
        )

    async def update_status(self, agent_id: str, status: str) -> Optional[Agent]:
        """Update an agent's current state (e.g., IDLE, BUSY, ERROR)."""
        return await db.agent.update(
            where={"id": agent_id},
            data={"status": status}
        )

agent_repository = AgentRepository()
