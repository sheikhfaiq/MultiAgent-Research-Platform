import logging
from src.core.config.settings import settings

logger = logging.getLogger("autonomous_platform.qdrant")

try:
    from qdrant_client import AsyncQdrantClient
except ImportError:
    AsyncQdrantClient = None
    logger.warning("qdrant_client package is not installed. Qdrant features will be disabled.")

class QdrantClientWrapper:
    def __init__(self):
        self.client = None

    async def connect(self):
        """Establish a connection to the Qdrant vector store server asynchronously."""
        if AsyncQdrantClient is None:
            logger.warning("Skipping Qdrant connect because qdrant_client package is unavailable.")
            return None

        try:
            if not self.client:
                logger.info(f"Connecting to Qdrant at {settings.QDRANT_URL}...")
                self.client = AsyncQdrantClient(url=settings.QDRANT_URL)
                # Test connectivity
                await self.client.get_collections()
                logger.info("Successfully connected to Qdrant.")
            return self.client
        except Exception as e:
            logger.warning(
                f"Failed to connect to Qdrant: {e}. Qdrant vector store will be disabled for this session."
            )
            self.client = None
            return None

    async def disconnect(self):
        """Safely close the async Qdrant client connection."""
        try:
            if self.client:
                logger.info("Closing Qdrant connection...")
                await self.client.close()
                self.client = None
                logger.info("Successfully disconnected from Qdrant.")
        except Exception as e:
            logger.warning(f"Error during Qdrant disconnection: {e}", exc_info=True)

# Single global instance of the wrapper
qdrant_wrapper = QdrantClientWrapper()
