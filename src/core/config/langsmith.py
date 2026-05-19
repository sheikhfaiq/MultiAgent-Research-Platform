import os

LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY", "")
LANGCHAIN_PROJECT = os.getenv("LANGCHAIN_PROJECT", "multi-agent-platform")

class LangsmithConfig:
    @staticmethod
    def get_api_key() -> str:
        return LANGCHAIN_API_KEY

    @staticmethod
    def get_project() -> str:
        return LANGCHAIN_PROJECT
