import logging

logger = logging.getLogger("autonomous_platform.reporting.markdown")

class MarkdownExporter:
    def export(self, title: str, content: str) -> str:
        """Export the raw report content into a beautifully structured, signed Markdown file."""
        logger.info("Exporting session report to Markdown layout...")
        
        formatted_md = (
            f"# 📄 {title}\n\n"
            f"{content}\n\n"
            f"---\n"
            f"*Generated autonomously by the Autonomous Multi-Agent AI Workforce Platform*"
        )
        return formatted_md

# Singleton global instance
markdown_exporter = MarkdownExporter()
