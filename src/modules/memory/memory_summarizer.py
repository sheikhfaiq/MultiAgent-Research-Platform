import logging
from src.infrastructure.llm.model_factory import model_factory
from langchain_core.messages import SystemMessage, HumanMessage

logger = logging.getLogger("autonomous_platform.memory.summarizer")

class MemorySummarizer:
    def __init__(self, provider: str = "openai", model_name: str = "gpt-4o-mini"):
        self.llm = model_factory.get_chat_model(provider=provider, model_name=model_name, temperature=0.3)

    async def summarize(self, text: str) -> str:
        """Condense massive logs or task outputs into a dense bullet-point summary, keeping all critical statistics."""
        cleaned_text = text.strip()
        if len(cleaned_text) < 300:
            return cleaned_text
            
        logger.info(f"Summarizing verbose findings text (length {len(cleaned_text)}) for memory injection...")
        
        messages = [
            SystemMessage(content=(
                "You are an analytical summarizing AI agent. Condense the input text into a high-density summary list. "
                "Retain all critical facts, technical metrics, pricing figures, and links, but eliminate redundant explanations."
            )),
            HumanMessage(content=cleaned_text)
        ]
        
        try:
            response = await self.llm.ainvoke(messages)
            summary = response.content.strip()
            logger.info(f"Successfully summarized verbose text down to length {len(summary)}.")
            return summary
        except Exception as e:
            logger.error(f"Memory summarizer run failed: {e}", exc_info=True)
            # Safe truncation fallback
            return cleaned_text[:1000] + "\n\n... [Content Truncated due to Summarizer Failure] ..."

memory_summarizer = MemorySummarizer()
