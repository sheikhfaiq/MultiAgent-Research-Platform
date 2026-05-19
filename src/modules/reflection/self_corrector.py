import logging
from typing import Dict, Any

logger = logging.getLogger("autonomous_platform.reflection.self_corrector")

class SelfCorrector:
    def apply_corrections(self, original_task: Dict[str, Any], feedback: str) -> Dict[str, Any]:
        """Modify subtask specifications to append self-correcting prompt instructions and critique details."""
        logger.info(f"Self-Corrector modifying subtask: '{original_task.get('title')}'")
        
        corrected_task = original_task.copy()
        description = original_task.get("description") or ""
        
        # Append clear reflection corrections
        corrected_task["description"] = (
            f"{description}\n\n"
            f"⚠️ [SELF-CORRECTION REFLECTION DETAILS RECEIVED]:\n"
            f"Please refine your research to address the following review gaps:\n{feedback}"
        )
        logger.info("Self-corrections injected successfully.")
        return corrected_task

# Singleton global instance
self_corrector = SelfCorrector()
