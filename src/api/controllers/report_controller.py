import logging
from fastapi import HTTPException, status
from src.api.schemas.report_schema import ReportResponse
from src.repositories.report_repository import report_repository

logger = logging.getLogger("autonomous_platform.controllers.report")

class ReportController:
    async def get_session_reports(self, session_id: str) -> list[ReportResponse]:
        """Fetch all reports generated for a session."""
        try:
            reports = await report_repository.get_all_by_session(session_id)
            return [ReportResponse.model_validate(r) for r in reports]
        except Exception as e:
            logger.error(f"Error in ReportController.get_session_reports: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Unable to fetch session reports: {str(e)}"
            )

    async def get_report(self, report_id: str) -> ReportResponse:
        """Fetch a specific publication report by ID."""
        report = await report_repository.get_by_id(report_id)
        if not report:
            logger.warning(f"Report with ID {report_id} not found")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Report with ID {report_id} not found"
            )
        return ReportResponse.model_validate(report)

report_controller = ReportController()
