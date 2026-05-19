import logging
import asyncio
from typing import Callable, Coroutine

logger = logging.getLogger("autonomous_platform.workers.queue")

class QueueManager:
    def __init__(self):
        self.queue: asyncio.Queue = asyncio.Queue()

    async def enqueue(self, task_coro: Callable[[], Coroutine]):
        """Enqueue an asynchronous task coroutine into the execution buffer."""
        logger.info("Enqueuing new task into background queue buffer...")
        await self.queue.put(task_coro)

    async def dequeue(self) -> Callable[[], Coroutine]:
        """Fetch the next pending task coroutine from the queue buffer."""
        return await self.queue.get()

    def task_done(self):
        """Signal that a dequeued task has successfully finished execution."""
        self.queue.task_done()

# Singleton global instance
queue_manager = QueueManager()
