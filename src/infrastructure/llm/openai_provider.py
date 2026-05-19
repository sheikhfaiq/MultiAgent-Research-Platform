from typing import Dict

class OpenAIProvider:
    def __init__(self, api_key: str):
        self.api_key = api_key

    def get_models(self) -> Dict[str, str]:
        return {"default": "gpt-4o-mini"}

openai_provider = OpenAIProvider
