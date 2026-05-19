import logging
from fastapi import HTTPException, status
from src.api.schemas.session_schema import SessionCreate, SessionResponse
from src.services.session_service import session_service

logger = logging.getLogger("autonomous_platform.controllers.session")

class SessionController:
    async def create_session(self, session_in: SessionCreate) -> SessionResponse:
        """Initialize an agent execution session for a goal."""
        try:
            session = await session_service.create_session(session_in.goalId)
            return SessionResponse.model_validate(session)
        except Exception as e:
            logger.error(f"Error in SessionController.create_session: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Unable to initialize session: {str(e)}"
            )

    async def get_session(self, session_id: str) -> SessionResponse:
        """Get the execution details for a specific session."""
        session = await session_service.get_session_by_id(session_id)
        if not session:
            logger.warning(f"Session with ID {session_id} not found")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session with ID {session_id} not found"
            )
        return SessionResponse.model_validate(session)

session_controller = SessionController()
