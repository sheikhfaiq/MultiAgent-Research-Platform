from datetime import datetime
from typing import Dict, Any

class WebsocketEvent:
    def __init__(self, session_id: str, event_type: str, message: str, payload: Dict[str, Any] = None):
        self.session_id = session_id
        self.event_type = event_type
        self.message = message
        self.payload = payload or {}
        self.timestamp = datetime.utcnow().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        """Convert the event parameters into a clean, serializable dictionary."""
        return {
            "session_id": self.session_id,
            "type": self.event_type,
            "message": self.message,
            "payload": self.payload,
            "timestamp": self.timestamp
        }
