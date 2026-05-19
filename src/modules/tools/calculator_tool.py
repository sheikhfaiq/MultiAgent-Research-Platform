import math
import logging
from src.modules.tools.base_tool import BaseTool

logger = logging.getLogger("autonomous_platform.tools.calc")

class CalculatorTool(BaseTool):
    @property
    def name(self) -> str:
        return "calculator"

    @property
    def description(self) -> str:
        return "Compute mathematical expressions like '2 * 3 + math.sqrt(16)'. Input is a single math expression string."

    async def run(self, expression: str) -> str:
        """Safely evaluate mathematical expressions using Python's math library scope."""
        try:
            logger.info(f"Computing math evaluation: '{expression}'")
            # Build a safe mapping containing only functions inside Python's math module
            allowed_names = {k: v for k, v in math.__dict__.items() if not k.startswith("__")}
            
            # Safe evaluation restricting default standard builtins
            result = eval(expression, {"__builtins__": {}}, allowed_names)
            return str(result)
        except Exception as e:
            logger.error(f"Failed to evaluate mathematical expression: '{expression}'. Error: {e}")
            return f"Error: Failed to evaluate mathematical expression. {str(e)}"
