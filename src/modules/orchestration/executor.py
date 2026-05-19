import logging
from typing import Any, Callable

logger = logging.getLogger("autonomous_platform.executor")

class Executor:
    async def execute(self, func: Callable[..., Any], *args, **kwargs) -> Any:
        logger.info(f"Executing task {func.__name__}")
        return await func(*args, **kwargs)

executor = Executor()
