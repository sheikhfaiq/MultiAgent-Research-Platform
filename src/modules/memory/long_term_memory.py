import uuid
import logging
from typing import List, Dict, Any, Optional
from qdrant_client.http import models

from src.infrastructure.vectorstore.qdrant_client import qdrant_wrapper
from src.infrastructure.llm.embedding_provider import embedding_provider

logger = logging.getLogger("autonomous_platform.memory.long_term")

class LongTermMemory:
    def __init__(self, collection_name: str = "session_memory"):
        self.collection_name = collection_name
        self._initialized = False

    async def _ensure_collection(self, client):
        """Ensure that the Qdrant vector collection exists and is configured for 1536 dimension embeddings."""
        if self._initialized:
            return
            
        try:
            collections_resp = await client.get_collections()
            collection_names = [c.name for c in collections_resp.collections]
            
            if self.collection_name not in collection_names:
                logger.info(f"Creating Qdrant collection: '{self.collection_name}' with 1536 dimensions...")
                await client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=models.VectorParams(
                        size=1536,  # Size of text-embedding-3-small
                        distance=models.Distance.COSINE
                    )
                )
                logger.info(f"Collection '{self.collection_name}' created successfully.")
            self._initialized = True
        except Exception as e:
            logger.error(f"Error ensuring Qdrant collection exists: {e}")

    async def save(self, session_id: str, text: str, metadata: Optional[Dict[str, Any]] = None):
        """Embed text and upsert it into the Qdrant long-term vector memory."""
        try:
            client = await qdrant_wrapper.connect()
            if not client:
                logger.warning("Qdrant client not connected. Skipping long-term memory save.")
                return
                
            await self._ensure_collection(client)
            
            # Generate embeddings
            embed_engine = embedding_provider.get_embeddings()
            vector = await embed_engine.aembed_query(text)
            
            # Prepare payload
            payload = metadata or {}
            payload["session_id"] = session_id
            payload["text"] = text
            
            # Upsert into Qdrant
            point_id = str(uuid.uuid4())
            await client.upsert(
                collection_name=self.collection_name,
                points=[
                    models.PointStruct(
                        id=point_id,
                        vector=vector,
                        payload=payload
                    )
                ]
            )
            logger.info(f"Successfully upserted long-term semantic memory point: {point_id}")
        except Exception as e:
            logger.error(f"Failed to save to long-term memory: {e}", exc_info=True)

    async def search(self, session_id: str, query: str, limit: int = 3) -> List[Dict[str, Any]]:
        """Search long-term semantic memory for relevant context matching the query."""
        try:
            client = await qdrant_wrapper.connect()
            if not client:
                logger.warning("Qdrant client not connected. Returning empty long-term search.")
                return []
                
            await self._ensure_collection(client)
            
            # Embed query string
            embed_engine = embedding_provider.get_embeddings()
            vector = await embed_engine.aembed_query(query)
            
            # Filter specifically by current session_id
            filter_query = models.Filter(
                must=[
                    models.FieldCondition(
                        key="session_id",
                        match=models.MatchValue(value=session_id)
                    )
                ]
            )
            
            # Query Qdrant
            results = await client.search(
                collection_name=self.collection_name,
                query_vector=vector,
                query_filter=filter_query,
                limit=limit
            )
            
            findings = []
            for r in results:
                findings.append({
                    "text": r.payload.get("text", ""),
                    "score": r.score,
                    "metadata": {k: v for k, v in r.payload.items() if k not in ["text", "session_id"]}
                })
            logger.info(f"Retrieved {len(findings)} semantic memory matches.")
            return findings
        except Exception as e:
            logger.error(f"Failed to search long-term memory: {e}", exc_info=True)
            return []

long_term_memory = LongTermMemory()
