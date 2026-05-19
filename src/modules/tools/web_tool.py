import httpx
import urllib.parse
import re
import logging
from src.modules.tools.base_tool import BaseTool

logger = logging.getLogger("autonomous_platform.tools.web")

class WebSearchTool(BaseTool):
    @property
    def name(self) -> str:
        return "web_search"

    @property
    def description(self) -> str:
        return "Search the web for up-to-date information on any topic. Input is a single search string."

    async def run(self, query: str) -> str:
        """Run a web search using DuckDuckGo HTML parser asynchronously."""
        try:
            logger.info(f"Executing web search for query: '{query}'")
            url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36"
            }
            
            async with httpx.AsyncClient() as client:
                resp = await client.get(url, headers=headers, timeout=10)
                if resp.status_code != 200:
                    return f"Web search failed with HTTP status code {resp.status_code}"
                
                # Fetch search snippets using robust regex parsing of result__snippet elements
                snippets = re.findall(r'<a class="result__snippet"[^>]*>(.*?)</a>', resp.text, re.DOTALL)
                if not snippets:
                    # Fallback to plain table result snippet layouts
                    snippets = re.findall(r'<td class="result-snippet"[^>]*>(.*?)</td>', resp.text, re.DOTALL)
                
                if not snippets:
                    logger.warning(f"No snippets returned for web search query: '{query}'")
                    return "No search results found. Try simplifying your query terms."
                
                clean_results = []
                for i, snip in enumerate(snippets[:4]):
                    # Strip any remaining inner HTML tags safely
                    clean = re.sub(r'<[^>]+>', '', snip)
                    clean = clean.replace('&quot;', '"').replace('&amp;', '&').replace('&#x27;', "'").strip()
                    clean_results.append(f"[{i+1}] {clean}")
                
                logger.info(f"Successfully retrieved {len(clean_results)} search snippets.")
                return "\n\n".join(clean_results)
        except Exception as e:
            logger.error(f"Error during web search execution: {e}", exc_info=True)
            return f"Error executing web search: {str(e)}"
