import logging
from typing import List
from prisma.models import Task
from src.infrastructure.database.prisma_client import db

logger = logging.getLogger("autonomous_platform.repositories.execution")

class ExecutionRepository:
    async def get_active_tasks(self, session_id: str) -> List[Task]:
        """Fetch all tasks in a session that are currently in a RUNNING execution state."""
        try:
            return await db.task.find_many(
                where={
                    "sessionId": session_id,
                    "status": "RUNNING"
                }
            )
        except Exception as e:
            logger.error(f"Error fetching active tasks for session {session_id}: {e}", exc_info=True)
            return []

# Singleton global instance
execution_repository = ExecutionRepository()
