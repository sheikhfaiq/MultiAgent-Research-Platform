import logging
from src.infrastructure.llm.model_factory import model_factory

logger = logging.getLogger("autonomous_platform.agents.base")

class BaseAgent:
    def __init__(
        self, 
        name: str, 
        agent_type: str, 
        provider: str = "openai", 
        model_name: str = "gpt-4o-mini", 
        temperature: float = 0.5
    ):
        self.name = name
        self.type = agent_type
        self.provider = provider
        self.model_name = model_name
        self.temperature = temperature
        
        # Instantiate the chat model from the factory
        self.llm = model_factory.get_chat_model(
            provider=provider, 
            model_name=model_name, 
            temperature=temperature
        )
        logger.info(f"Agent '{self.name}' ({self.type}) successfully initialized.")
