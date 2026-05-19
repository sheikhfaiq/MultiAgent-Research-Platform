import json
import logging
from typing import Any, Optional

logger = logging.getLogger("autonomous_platform.utils.json")

class JsonHelper:
    @staticmethod
    def clean_and_parse(text: str) -> Optional[Any]:
        """Strip surrounding markdown JSON backticks and parse raw string contents securely."""
        if not text:
            return None
            
        cleaned = text.strip()
        # Clean markdown code blocks wrappers
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        elif cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
            
        cleaned = cleaned.strip()
        
        try:
            return json.loads(cleaned)
        except Exception as e:
            logger.error(f"JsonHelper parsing block failed: {e}. Raw content: {text[:200]}")
            return None

# Global class reference
json_helper = JsonHelper()
