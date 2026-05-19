from fastapi import APIRouter, status, WebSocket, WebSocketDisconnect
from src.api.schemas.session_schema import SessionCreate, SessionResponse
from src.api.controllers.session_controller import session_controller
from src.websocket.manager import websocket_manager

router = APIRouter()

@router.post("", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(session_in: SessionCreate):
    """Start a new agent execution session for a goal, triggering background agents."""
    return await session_controller.create_session(session_in)

@router.get("/{id}", response_model=SessionResponse)
async def get_session(id: str):
    """Retrieve the execution log and state of a session by ID."""
    return await session_controller.get_session(id)

@router.websocket("/{session_id}/ws")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """Live WebSocket connection point to stream real-time multi-agent execution telemetry."""
    await websocket_manager.connect(websocket)
    try:
        while True:
            # Keep client connection alive and listen for client disconnects
            await websocket.receive_text()
    except WebSocketDisconnect:
        websocket_manager.disconnect(websocket)

