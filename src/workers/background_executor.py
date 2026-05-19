import logging
from typing import Callable, Coroutine
from src.workers.queue_manager import queue_manager

logger = logging.getLogger("autonomous_platform.workers.executor")

class BackgroundExecutor:
    async def submit(self, task_coro: Callable[[], Coroutine]):
        """Submit an asynchronous task coroutine directly to the polling queue manager."""
        logger.info("Submitting new background task execution request...")
        await queue_manager.enqueue(task_coro)

# Singleton global instance
background_executor = BackgroundExecutor()
