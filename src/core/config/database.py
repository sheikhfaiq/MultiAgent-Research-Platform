import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/ai_platform")

class DatabaseConfig:
    @staticmethod
    def get_url() -> str:
        return DATABASE_URL
