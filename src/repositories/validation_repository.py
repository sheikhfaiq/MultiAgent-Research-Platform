import logging
from typing import List
from prisma.models import Task
from src.infrastructure.database.prisma_client import db

logger = logging.getLogger("autonomous_platform.repositories.validation")

class ValidationRepository:
    async def get_failed_validation_tasks(self, session_id: str) -> List[Task]:
        """Fetch all tasks in a session that failed validation or critique audits."""
        try:
            return await db.task.find_many(
                where={
                    "sessionId": session_id,
                    "status": "FAILED"
                }
            )
        except Exception as e:
            logger.error(f"Error fetching failed validation tasks for session {session_id}: {e}", exc_info=True)
            return []

# Singleton global instance
validation_repository = ValidationRepository()
