import logging
from typing import List
from fastapi import WebSocket

logger = logging.getLogger("autonomous_platform.websocket.manager")

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """Accept new incoming WebSocket connections and register in local active list."""
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket client connected. Total active connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        """De-register disconnected WebSocket sockets."""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"WebSocket client disconnected. Total active connections: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        """Broadcast status update logs in JSON to all active listening clients."""
        logger.info(f"Broadcasting WebSocket message event: {message.get('type')}")
        broken_connections = []
        
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.warning(f"Error sending payload to client socket: {e}. Marking for disconnection.")
                broken_connections.append(connection)
                
        # Clean up stale connections
        for connection in broken_connections:
            self.disconnect(connection)

# Singleton global instance
websocket_manager = ConnectionManager()
