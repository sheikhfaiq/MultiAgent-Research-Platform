import json
import re
import logging
from typing import List, Dict, Any

logger = logging.getLogger("autonomous_platform.agents.planner.parser")

class PlannerParser:
    @staticmethod
    def parse_plan(raw_output: str) -> List[Dict[str, Any]]:
        """Clean markdown markers and parse raw LLM output into a python list of dictionaries."""
        cleaned = raw_output.strip()
        
        # Strip markdown tags
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        elif cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()
        
        try:
            plan = json.loads(cleaned)
            if not isinstance(plan, list):
                raise ValueError("Parsed output is not a JSON list.")
            return plan
        except Exception as e:
            logger.warning(f"Initial JSON decode failed, attempting regex fallback on: '{raw_output}'")
            # Try to extract the JSON array using regex match
            match = re.search(r'\[\s*\{.*\}\s*\]', cleaned, re.DOTALL)
            if match:
                try:
                    plan = json.loads(match.group(0))
                    return plan
                except Exception:
                    pass
            logger.error(f"Failed all JSON parsing strategies for Planner output: {e}")
            raise ValueError(f"Failed to parse Planner output as a JSON list. Error: {e}")
