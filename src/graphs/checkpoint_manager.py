from typing import Dict, Any

class CheckpointManager:
    def __init__(self):
        self.checkpoints: Dict[str, Any] = {}

    def save(self, key: str, value: Any):
        self.checkpoints[key] = value

    def load(self, key: str) -> Any:
        return self.checkpoints.get(key)

checkpoint_manager = CheckpointManager()
