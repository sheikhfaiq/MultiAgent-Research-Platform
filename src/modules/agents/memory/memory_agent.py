import logging
from src.modules.agents.base.base_agent import BaseAgent
from src.modules.memory.memory_summarizer import memory_summarizer

logger = logging.getLogger("autonomous_platform.agents.memory")

class MemoryAgent(BaseAgent):
    def __init__(self, provider: str = "openai", model_name: str = "gpt-4o-mini", temperature: float = 0.2):
        super().__init__(
            name="ContextIndexAgent",
            agent_type="MEMORY",
            provider=provider,
            model_name=model_name,
            temperature=temperature
        )

    async def summarize_context(self, findings: str) -> str:
        """Dynamically condense session context findings using ChatOpenAI."""
        logger.info("MemoryAgent consolidating long-term context findings...")
        return await memory_summarizer.summarize(findings)
