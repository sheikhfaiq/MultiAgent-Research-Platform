from typing import Callable, Any

class GraphNode:
    def __init__(self, name: str, handler: Callable[..., Any]):
        self.name = name
        self.handler = handler

    async def execute(self, *args, **kwargs) -> Any:
        return await self.handler(*args, **kwargs)
