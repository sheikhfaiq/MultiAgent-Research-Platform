import re
import logging
from src.modules.tools.base_tool import BaseTool
from src.modules.tools.registry import tool_registry

logger = logging.getLogger("autonomous_platform.tools.parser")

class ParserTool(BaseTool):
    def __init__(self):
        super().__init__(
            name="data_parser",
            description="Extract specific information like email addresses, URLs, or pricing patterns from structured text using regular expressions."
        )

    async def _execute(self, query: str) -> str:
        """Parse structured metrics, emails, and links from raw block strings using regex."""
        logger.info(f"ParserTool running for text of length: {len(query)}")
        
        emails = re.findall(r'[\w\.-]+@[\w\.-]+\.\w+', query)
        urls = re.findall(r'https?://[^\s>]+', query)
        
        findings = []
        if emails:
            findings.append(f"Emails found: {', '.join(emails)}")
        if urls:
            findings.append(f"URLs found: {', '.join(urls)}")
            
        if not findings:
            return "Parser outcome: No specific email patterns or URLs detected in the input text block."
            
        return "\n".join(findings)

# Auto-register into central tool singleton registry on package load
tool_registry.register_tool(ParserTool())
