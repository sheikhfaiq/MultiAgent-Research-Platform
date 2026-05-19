import logging
from langsmith import Client
from src.core.config.settings import settings

logger = logging.getLogger("autonomous_platform.tracing")

class LangsmithClientWrapper:
    def __init__(self):
        self.client = None

    def get_client(self) -> Client:
        """Get the active LangSmith Client."""
        try:
            if not self.client:
                logger.info("Initializing LangSmith Trace Client...")
                self.client = Client()
                logger.info("LangSmith Trace Client successfully initialized.")
            return self.client
        except Exception as e:
            logger.error(f"Failed to initialize LangSmith Client: {e}", exc_info=True)
            raise e

langsmith_wrapper = LangsmithClientWrapper()
