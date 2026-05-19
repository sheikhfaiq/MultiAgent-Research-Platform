import logging
from src.websocket.manager import websocket_manager
from src.websocket.events import WebsocketEvent

logger = logging.getLogger("autonomous_platform.websocket.broadcaster")

class Broadcaster:
    async def broadcast_status(self, session_id: str, status_type: str, message: str, payload: dict = None):
        """Standardized interface to assemble, format, and broadcast session state changes to the WebSocket network."""
        logger.info(f"Broadcaster preparing status update: '{status_type}' for session {session_id}")
        
        event = WebsocketEvent(
            session_id=session_id,
            event_type=status_type,
            message=message,
            payload=payload or {}
        )
        await websocket_manager.broadcast(event.to_dict())

# Singleton global instance
broadcaster = Broadcaster()
