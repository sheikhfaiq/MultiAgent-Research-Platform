import logging
from typing import Callable, Any

logger = logging.getLogger("autonomous_platform.retry")

class RetryManager:
    async def run_with_retries(self, func: Callable[..., Any], max_attempts: int = 2, *args, **kwargs) -> Any:
        last_exception = None
        for attempt in range(1, max_attempts + 1):
            try:
                return await func(*args, **kwargs)
            except Exception as exc:
                last_exception = exc
                logger.warning(f"Attempt {attempt} failed for {func.__name__}: {exc}")
        raise last_exception

retry_manager = RetryManager()
