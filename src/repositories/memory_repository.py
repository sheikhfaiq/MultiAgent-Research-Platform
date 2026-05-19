import logging
from typing import List
from prisma.models import Agent
from src.infrastructure.database.prisma_client import db

logger = logging.getLogger("autonomous_platform.repositories.memory")

class MemoryRepository:
    async def get_busy_agents(self, session_id: str) -> List[Agent]:
        """Fetch all dynamic session agents currently in a BUSY active workforce state."""
        try:
            return await db.agent.find_many(
                where={
                    "sessionId": session_id,
                    "status": "BUSY"
                }
            )
        except Exception as e:
            logger.error(f"Error fetching busy agents for session {session_id}: {e}", exc_info=True)
            return []

# Singleton global instance
memory_repository = MemoryRepository()
