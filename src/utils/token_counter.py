import logging

logger = logging.getLogger("autonomous_platform.utils.token")

class TokenCounter:
    @staticmethod
    def estimate_tokens(text: str) -> int:
        """Estimate token count heuristically by checking character distribution (approx 4 chars/token)."""
        if not text:
            return 0
        # Standard NLP heuristic calculation
        return len(text) // 4

# Global class reference
token_counter = TokenCounter()
