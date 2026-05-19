from datetime import datetime
from typing import List, Dict, Any

class AgentStateTracker:
    def __init__(self, agent_name: str, initial_status: str = "IDLE"):
        self.agent_name = agent_name
        self.status = initial_status
        self.last_updated = datetime.utcnow()
        self.history: List[Dict[str, Any]] = []

    def transition_to(self, new_status: str, detail: str = ""):
        """Log a state transition with the exact UTC timestamp and descriptions."""
        old_status = self.status
        self.status = new_status
        self.last_updated = datetime.utcnow()
        self.history.append({
            "timestamp": self.last_updated.isoformat(),
            "from_status": old_status,
            "to_status": new_status,
            "detail": detail
        })

    def get_history(self) -> List[Dict[str, Any]]:
        """Fetch full transition history of the agent."""
        return self.history
