import logging
from src.infrastructure.vectorstore.qdrant_client import qdrant_wrapper

logger = logging.getLogger("autonomous_platform.infrastructure.vectorstore")

class VectorManager:
    async def get_collection_info(self, collection_name: str) -> dict:
        """Fetch general counts of upserted semantic embedding points from Qdrant vector database."""
        logger.info(f"VectorManager querying details for collection '{collection_name}'...")
        
        client = await qdrant_wrapper.connect()
        if not client:
            return {"status": "disconnected", "reason": "Qdrant server is offline"}
            
        try:
            info = await client.get_collection(collection_name)
            return {
                "status": "active",
                "collection_name": collection_name,
                "points_count": info.points_count,
                "vectors_count": info.vectors_count
            }
        except Exception as e:
            logger.warning(f"Failed to query information for collection '{collection_name}': {e}")
            return {"status": "error", "reason": str(e)}

# Singleton global instance
vector_manager = VectorManager()
