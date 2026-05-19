import logging
import redis.asyncio as aioredis
from src.core.config.settings import settings

logger = logging.getLogger("autonomous_platform.redis")

class RedisClient:
    def __init__(self):
        self.client = None

    async def connect(self) -> aioredis.Redis:
        """Establish an async connection to the Redis cache server."""
        try:
            if not self.client:
                logger.info(f"Connecting to Redis at {settings.REDIS_URL}...")
                self.client = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
                # Quick health check test to ensure we can ping Redis
                await self.client.ping()
                logger.info("Successfully connected and pinged Redis.")
            return self.client
        except Exception as e:
            logger.warning(
                f"Unable to connect to Redis: {e}. Redis features will be disabled for this session."
            )
            self.client = None
            return None

    async def disconnect(self):
        """Close the Redis client connection safely."""
        try:
            if self.client:
                logger.info("Closing Redis connection...")
                await self.client.close()
                self.client = None
                logger.info("Successfully disconnected from Redis.")
        except Exception as e:
            logger.error(f"Error during Redis disconnection: {e}", exc_info=True)

# Single global instance of RedisClient
redis_client = RedisClient()
