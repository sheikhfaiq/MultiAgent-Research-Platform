import logging
from typing import Dict, Any
from src.modules.reporting.markdown_exporter import markdown_exporter
from src.modules.reporting.pdf_exporter import pdf_exporter
from src.modules.reporting.json_exporter import json_exporter

logger = logging.getLogger("autonomous_platform.reporting.generator")

class ReportGenerator:
    def generate_all_formats(self, title: str, content: str) -> Dict[str, Any]:
        """Compile a session's research findings into Markdown, JSON, and PDF formats."""
        logger.info(f"Report Generator compiling all formats for report: '{title}'")
        
        md_report = markdown_exporter.export(title, content)
        json_report = json_exporter.export(title, content)
        pdf_report_bytes = pdf_exporter.export(title, content)
        
        return {
            "markdown": md_report,
            "json": json_report,
            "pdf_bytes_len": len(pdf_report_bytes),
            "pdf_data": pdf_report_bytes
        }

# Singleton global instance
report_generator = ReportGenerator()
