import logging
from src.core.config.settings import settings

logger = logging.getLogger("autonomous_platform.llm")

class DummyChatModel:
    def __init__(self, provider: str, model_name: str, temperature: float):
        self.provider = provider
        self.model_name = model_name
        self.temperature = temperature

    async def ainvoke(self, messages):
        # Very simple deterministic response fallback for the offline mode.
        prompt = "\n".join(
            [msg.content for msg in messages if hasattr(msg, "content")]
        )
        return type("Response", (), {"content": f"[Offline dummy response] {prompt[:100]}"})

try:
    from langchain_openai import ChatOpenAI
except ImportError:
    ChatOpenAI = None
    logger.warning("langchain_openai package not installed; using dummy offline chat model.")

class ModelFactory:
    @staticmethod
    def get_chat_model(provider: str = "openai", model_name: str = "gpt-4o-mini", temperature: float = 0.7):
        """Get the chat model for a given provider (default: OpenAI)."""
        provider_lower = provider.lower()
        if ChatOpenAI is None:
            logger.info("Creating dummy chat model because ChatOpenAI is unavailable.")
            return DummyChatModel(provider_lower, model_name, temperature)

        if provider_lower == "openai":
            logger.info(f"Initializing ChatOpenAI model: {model_name} with temperature {temperature}")
            return ChatOpenAI(
                model=model_name,
                temperature=temperature,
                openai_api_key=settings.OPENAI_API_KEY
            )
        elif provider_lower == "anthropic":
            logger.warning("Anthropic provider requested. Falling back to OpenAI as Anthropic credentials are not in settings.")
            return ChatOpenAI(
                model="gpt-4o-mini",
                temperature=temperature,
                openai_api_key=settings.OPENAI_API_KEY
            )
        else:
            logger.warning(f"Unknown provider '{provider}'. Defaulting to OpenAI gpt-4o-mini.")
            return ChatOpenAI(
                model="gpt-4o-mini",
                temperature=temperature,
                openai_api_key=settings.OPENAI_API_KEY
            )

model_factory = ModelFactory()
