import logging
import json
from typing import Dict, Any

logger = logging.getLogger("autonomous_platform.reporting.json")

class JsonExporter:
    def export(self, title: str, content: str) -> str:
        """Export findings and structural layout as a serialized JSON string for machine ingestion."""
        logger.info("Exporting session report to JSON string serialization...")
        
        report_data = {
            "title": title,
            "report_summary": content[:400],
            "full_content": content,
            "metadata": {
                "exporter": "JsonExporter",
                "version": "1.0.0",
                "standards": "autonomous-industry-grade"
            }
        }
        return json.dumps(report_data, indent=2)

# Singleton global instance
json_exporter = JsonExporter()
