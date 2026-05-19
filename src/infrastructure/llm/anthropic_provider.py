from typing import Dict

class AnthropicProvider:
    def __init__(self, api_key: str):
        self.api_key = api_key

    def get_models(self) -> Dict[str, str]:
        return {"default": "claude-3"}

anthropic_provider = AnthropicProvider
