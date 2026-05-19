import os

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

class RedisConfig:
    @staticmethod
    def get_url() -> str:
        return REDIS_URL
