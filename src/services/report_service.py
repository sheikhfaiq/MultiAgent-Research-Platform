import logging
from typing import Dict, Any, Optional
from src.repositories.report_repository import report_repository
from src.modules.reporting.report_generator import report_generator

logger = logging.getLogger("autonomous_platform.services.report")

class ReportService:
    async def get_compiled_downloads(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve the primary Markdown report and compile Markdown, JSON, and PDF binary formats."""
        logger.info(f"ReportService compiling all format downloads for session: {session_id}")
        
        reports = await report_repository.get_all_by_session(session_id)
        if not reports:
            logger.warning(f"No reports found for session: {session_id}")
            return None
            
        primary_report = reports[0]
        return report_generator.generate_all_formats(primary_report.title, primary_report.content)

# Singleton global instance
report_service = ReportService()
