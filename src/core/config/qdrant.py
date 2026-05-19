import os

QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")

class QdrantConfig:
    @staticmethod
    def get_url() -> str:
        return QDRANT_URL
