import logging
import asyncio
from src.repositories.session_repository import session_repository

logger = logging.getLogger("autonomous_platform.services.workflow")

class WorkflowService:
    async def restart_failed_session(self, session_id: str) -> bool:
        """Trigger a background execution restart on a failed session structure."""
        logger.info(f"WorkflowService attempting restart for session: {session_id}")
        
        session = await session_repository.get_by_id(session_id)
        if not session or session.status not in ["FAILED", "ERROR"]:
            logger.warning(f"Session {session_id} cannot be restarted because it is not in FAILED/ERROR status.")
            return False
            
        # Re-set status to RUNNING in database
        await session_repository.update_status(session_id, "RUNNING")
        
        # Dynamically trigger background task orchestration
        from src.services.session_service import session_service
        # Spawn execution loop asynchronously
        asyncio.create_task(session_service._trigger_workflow_orchestration(session_id))
        
        logger.info(f"Restart background task successfully spawned for session {session_id}.")
        return True

# Singleton global instance
workflow_service = WorkflowService()
