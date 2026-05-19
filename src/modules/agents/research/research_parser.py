import re
from typing import Tuple, Optional

class ResearchParser:
    @staticmethod
    def parse_action(output: str) -> Tuple[Optional[str], Optional[str]]:
        """Parse action commands (ACTION and INPUT) from the researcher model."""
        action_match = re.search(r'ACTION:\s*([a-zA-Z0-9_-]+)', output)
        input_match = re.search(r'INPUT:\s*(.*)', output, re.DOTALL)
        
        if action_match and input_match:
            return action_match.group(1).strip(), input_match.group(1).strip()
        return None, None

    @staticmethod
    def parse_final_answer(output: str) -> Optional[str]:
        """Parse the FINAL ANSWER output block from the researcher model."""
        match = re.search(r'FINAL ANSWER:\s*(.*)', output, re.DOTALL)
        if match:
            return match.group(1).strip()
        return None
