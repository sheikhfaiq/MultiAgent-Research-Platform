from typing import Dict, Any, List

class AgentContext:
    def __init__(self, session_id: str, metadata: Dict[str, Any] = None):
        self.session_id = session_id
        self.metadata = metadata or {}
        self.variables: Dict[str, Any] = {}
        self.trace_history: List[str] = []

    def set(self, key: str, value: Any):
        """Set a contextual variable for the agent."""
        self.variables[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        """Fetch a contextual variable for the agent."""
        return self.variables.get(key, default)

    def add_trace(self, message: str):
        """Log a local execution trace message."""
        self.trace_history.append(message)

    def get_traces(self) -> List[str]:
        """Fetch all execution traces recorded in this context."""
        return self.trace_history
