from abc import ABC, abstractmethod
from typing import Any

class BaseTool(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """The tool name identifier used by agents."""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """The description explaining what the tool does and how agents should format its inputs."""
        pass

    @abstractmethod
    async def run(self, *args: Any, **kwargs: Any) -> str:
        """Execute the tool asynchronously and return a clean text response."""
        pass
