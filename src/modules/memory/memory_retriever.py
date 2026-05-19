import logging
from typing import List, Dict, Any
from src.modules.memory.short_term_memory import short_term_memory
from src.modules.memory.long_term_memory import long_term_memory

logger = logging.getLogger("autonomous_platform.memory.retriever")

class MemoryRetriever:
    async def retrieve_context(self, session_id: str, query: str) -> str:
        """Consolidate short-term cache values and semantic long-term search vectors matching the query."""
        logger.info(f"Retrieving memory context for query: '{query}' in session: {session_id}")
        
        # 1. Query short-term cache variables
        st_context = await short_term_memory.get(session_id, "latest_findings")
        st_str = f"=== Recent Cached Findings ===\n{st_context}" if st_context else ""
        
        # 2. Query Qdrant vector memory matching semantic content
        matches = await long_term_memory.search(session_id, query, limit=2)
        lt_pieces = []
        for i, m in enumerate(matches):
            lt_pieces.append(f"[{i+1}] (Score {m['score']:.2f}): {m['text']}")
        lt_str = "=== Long-Term Semantic Matches ===\n" + "\n\n".join(lt_pieces) if lt_pieces else ""
        
        # Combine blocks
        combined = []
        if st_str:
            combined.append(st_str)
        if lt_str:
            combined.append(lt_str)
            
        context_output = "\n\n".join(combined).strip()
        return context_output if context_output else "No relevant historical session memory retrieved."

memory_retriever = MemoryRetriever()
