import logging
from typing import Dict, Any
from src.repositories.execution_repository import execution_repository

logger = logging.getLogger("autonomous_platform.services.execution")

class ExecutionService:
    async def get_execution_metrics(self, session_id: str) -> Dict[str, Any]:
        """Fetch active execution load counters for a session."""
        logger.info(f"ExecutionService fetching metrics for session: {session_id}")
        
        active_tasks = await execution_repository.get_active_tasks(session_id)
        return {
            "session_id": session_id,
            "active_tasks_count": len(active_tasks),
            "active_tasks": [t.title for t in active_tasks]
        }

# Singleton global instance
execution_service = ExecutionService()
