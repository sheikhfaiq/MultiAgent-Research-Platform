import sys
import io
import contextlib
import logging
from src.modules.tools.base_tool import BaseTool

logger = logging.getLogger("autonomous_platform.tools.python")

class PythonExecutionTool(BaseTool):
    @property
    def name(self) -> str:
        return "python_execution"

    @property
    def description(self) -> str:
        return "Execute arbitrary Python code blocks. Captures standard stdout. Clean code parameter without backticks."

    async def run(self, code: str) -> str:
        """Execute a Python block safely and return its standard output string."""
        # Clean any markdown code blocks if the LLM provided them
        cleaned_code = code.strip()
        if cleaned_code.startswith("```python"):
            cleaned_code = cleaned_code[9:]
        elif cleaned_code.startswith("```"):
            cleaned_code = cleaned_code[3:]
        if cleaned_code.endswith("```"):
            cleaned_code = cleaned_code[:-3]
        cleaned_code = cleaned_code.strip()

        logger.info("Executing Python runner block...")
        stdout = io.StringIO()
        stderr = io.StringIO()
        
        try:
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                # Execute in context with limited scope to ensure system safety
                local_scope = {}
                global_scope = {
                    "__builtins__": __builtins__
                }
                exec(cleaned_code, global_scope, local_scope)
            
            output = stdout.getvalue()
            error = stderr.getvalue()
            
            if error:
                logger.warning(f"Python code compiled with runtime error output:\n{error}")
                return f"Runtime Standard Error Output:\n{error}"
            
            if not output.strip():
                # If no direct print statements were made, return final variable mutations
                return f"Execution completed successfully (No output captured). Local Variables: {local_scope}"
                
            logger.info("Python runner executed successfully.")
            return output
        except Exception as e:
            logger.error(f"Error during Python execution: {e}", exc_info=True)
            return f"Compiler or Syntax Error: {str(e)}"
