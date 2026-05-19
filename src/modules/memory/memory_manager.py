import logging
from typing import Any, Dict, Optional
from src.modules.memory.short_term_memory import short_term_memory
from src.modules.memory.long_term_memory import long_term_memory
from src.modules.memory.memory_summarizer import memory_summarizer
from src.modules.memory.memory_retriever import memory_retriever

logger = logging.getLogger("autonomous_platform.memory.manager")

class MemoryManager:
    async def save_to_memory(self, session_id: str, key: str, value: Any, embed: bool = True):
        """Save execution data to memory, optionally condensing and vectorizing long text blocks."""
        logger.info(f"Saving memory record under key: '{key}' for session: {session_id}")
        
        # 1. Write key to Redis short-term cache
        await short_term_memory.set(session_id, key, value)
        
        # 2. If semantic long-term memory is enabled, summarize and embed
        if embed and isinstance(value, str) and len(value.strip()) > 100:
            dense_text = value
            # Avoid token bloat: summarize first if findings are long
            if len(value) > 1500:
                try:
                    dense_text = await memory_summarizer.summarize(value)
                except Exception as e:
                    logger.warning(f"Failed to summarize before embedding: {e}")
                    dense_text = value[:1500]
                    
            await long_term_memory.save(
                session_id=session_id,
                text=dense_text,
                metadata={"key": key}
            )

    async def retrieve_context(self, session_id: str, query: str) -> str:
        """Query memory retrievers to assemble rich context history for LLM processing."""
        return await memory_retriever.retrieve_context(session_id, query)

# Singleton global instance
memory_manager = MemoryManager()
