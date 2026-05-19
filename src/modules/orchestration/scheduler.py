import logging
from typing import Callable, Any

logger = logging.getLogger("autonomous_platform.scheduler")

class Scheduler:
    async def schedule(self, coro: Callable[..., Any], *args, **kwargs) -> Any:
        logger.info(f"Scheduling coroutine {coro.__name__}")
        return await coro(*args, **kwargs)

scheduler = Scheduler()
