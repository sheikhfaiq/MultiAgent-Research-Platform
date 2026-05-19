import asyncio
import logging
from typing import Callable, Any

logger = logging.getLogger("autonomous_platform.utils.retry")

class RetryHelper:
    @staticmethod
    async def retry_async(func: Callable, *args, max_retries: int = 3, delay: float = 1.0, **kwargs) -> Any:
        """Asynchronously retry a method call using incremental linear backoffs."""
        for attempt in range(max_retries):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                logger.warning(
                    f"Retry attempt {attempt+1}/{max_retries} for '{func.__name__}' failed with error: {e}"
                )
                if attempt == max_retries - 1:
                    # Final attempt failed - bubble up the exception
                    logger.error(f"All retry attempts exhausted for '{func.__name__}'.")
                    raise e
                await asyncio.sleep(delay * (attempt + 1))

# Global class reference
retry_helper = RetryHelper()
