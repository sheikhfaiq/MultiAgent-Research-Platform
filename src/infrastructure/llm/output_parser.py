from typing import Any

class OutputParser:
    @staticmethod
    def parse_text(response: Any) -> str:
        if hasattr(response, "content"):
            return response.content
        return str(response)

output_parser = OutputParser()
