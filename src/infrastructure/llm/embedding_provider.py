import logging
from langchain_openai import OpenAIEmbeddings
from src.core.config.settings import settings

logger = logging.getLogger("autonomous_platform.embeddings")

class EmbeddingProvider:
    def __init__(self):
        self._embeddings = None

    def get_embeddings(self) -> OpenAIEmbeddings:
        """Retrieve OpenAIEmbeddings instance."""
        if not self._embeddings:
            logger.info("Initializing OpenAIEmbeddings...")
            self._embeddings = OpenAIEmbeddings(
                model="text-embedding-3-small",
                openai_api_key=settings.OPENAI_API_KEY
            )
        return self._embeddings

embedding_provider = EmbeddingProvider()
