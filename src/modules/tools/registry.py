from typing import Dict
from src.modules.tools.base_tool import BaseTool
from src.modules.tools.web_tool import WebSearchTool
from src.modules.tools.python_tool import PythonExecutionTool
from src.modules.tools.calculator_tool import CalculatorTool

class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}
        # Register standard suite of tools
        self.register(WebSearchTool())
        self.register(PythonExecutionTool())
        self.register(CalculatorTool())

    def register(self, tool: BaseTool):
        """Add a tool to the platform registry."""
        self._tools[tool.name] = tool

    def get_tool(self, name: str) -> BaseTool:
        """Fetch a registered tool by its name."""
        if name not in self._tools:
            raise ValueError(f"Tool '{name}' not found in registry.")
        return self._tools[name]

    def get_all_tools(self) -> Dict[str, BaseTool]:
        """Fetch all registered tools in the platform."""
        return self._tools

# Singleton global instance of the ToolRegistry
tool_registry = ToolRegistry()
