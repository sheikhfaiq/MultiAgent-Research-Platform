import json
import logging
from typing import Optional, Any
from src.infrastructure.cache.redis_client import redis_client

logger = logging.getLogger("autonomous_platform.memory.short_term")

class ShortTermMemory:
    def __init__(self, ttl: int = 86400):  # Default 24 hour retention
        self.ttl = ttl

    async def get(self, session_id: str, key: str) -> Optional[Any]:
        """Fetch short-term session memory from Redis."""
        redis_key = f"session:{session_id}:{key}"
        try:
            val = await redis_client.get(redis_key)
            if val:
                return json.loads(val)
            return None
        except Exception as e:
            logger.error(f"Error fetching short-term memory for {redis_key}: {e}")
            return None

    async def set(self, session_id: str, key: str, value: Any):
        """Persist short-term session memory in Redis."""
        redis_key = f"session:{session_id}:{key}"
        try:
            serialized = json.dumps(value)
            await redis_client.set(redis_key, serialized, ex=self.ttl)
            logger.info(f"Successfully cached short-term memory: {redis_key}")
        except Exception as e:
            logger.error(f"Error persisting short-term memory for {redis_key}: {e}")

    async def delete(self, session_id: str, key: str):
        """Delete short-term session memory key in Redis."""
        redis_key = f"session:{session_id}:{key}"
        try:
            await redis_client.delete(redis_key)
        except Exception as e:
            logger.error(f"Error deleting short-term memory for {redis_key}: {e}")

short_term_memory = ShortTermMemory()
