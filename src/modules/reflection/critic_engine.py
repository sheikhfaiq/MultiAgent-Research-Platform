import logging
from src.infrastructure.llm.model_factory import model_factory
from langchain_core.messages import SystemMessage, HumanMessage

logger = logging.getLogger("autonomous_platform.reflection.critic")

class CriticEngine:
    def __init__(self, provider: str = "openai", model_name: str = "gpt-4o-mini"):
        self.llm = model_factory.get_chat_model(provider=provider, model_name=model_name, temperature=0.2)

    async def critique(self, goal: str, findings: str) -> str:
        """Asynchronously run LLM critique on compiled session findings to list gaps, errors, or formatting recommendations."""
        logger.info("Critique Engine evaluating session findings...")
        
        messages = [
            SystemMessage(content=(
                "You are an analytical, constructive peer review Critic. Analyze the compiled multi-agent findings "
                "for a high-level goal and output a concise critique listing any technical gaps, logical errors, or "
                "formatting improvements required. Be extremely direct and practical."
            )),
            HumanMessage(content=f"High-Level Goal: {goal}\n\nCompiled Findings:\n{findings}")
        ]
        
        try:
            response = await self.llm.ainvoke(messages)
            critique_report = response.content.strip()
            logger.info("Critique evaluation completed successfully.")
            return critique_report
        except Exception as e:
            logger.error(f"Critic Engine evaluation call failed: {e}", exc_info=True)
            return "Critic Engine: Critique execution failed. Subtasks could not be verified."

# Singleton global instance
critic_engine = CriticEngine()
