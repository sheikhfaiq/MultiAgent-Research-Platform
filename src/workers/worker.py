import logging
import asyncio
from src.workers.queue_manager import queue_manager

logger = logging.getLogger("autonomous_platform.workers.worker")

class BackgroundWorker:
    def __init__(self):
        self.running = False
        self._loop_task = None

    def start(self):
        """Boot up the background worker polling consumer loop daemon."""
        if not self.running:
            self.running = True
            logger.info("Starting Background Worker polling consumer loop...")
            self._loop_task = asyncio.create_task(self._poll_loop())

    def stop(self):
        """Safely terminate the background worker loop."""
        if self.running:
            self.running = False
            logger.info("Terminating Background Worker daemon...")
            if self._loop_task:
                self._loop_task.cancel()
                self._loop_task = None

    async def _poll_loop(self):
        """Indefinitely consume and execute tasks enqueued in our queue buffer."""
        while self.running:
            try:
                task_coro = await queue_manager.dequeue()
                logger.info("Background Worker dequeued task. Initiating async execution...")
                
                try:
                    await task_coro()
                except Exception as e:
                    logger.error(f"Error occurred during background task execution: {e}", exc_info=True)
                finally:
                    queue_manager.task_done()
                    
            except asyncio.CancelledError:
                logger.info("Background Worker consumer loop task cancelled.")
                break
            except Exception as e:
                logger.error(f"Error in background worker main consumer loop: {e}", exc_info=True)
                # Prevent CPU-locking retry cycles
                await asyncio.sleep(1.0)

# Singleton global instance
background_worker = BackgroundWorker()
