from typing import List, Optional
from prisma.models import Report
from src.infrastructure.database.prisma_client import db

class ReportRepository:
    async def create(self, session_id: str, title: str, content: str, format_type: str) -> Report:
        """Create a new report record for a session."""
        return await db.report.create(
            data={
                "sessionId": session_id,
                "title": title,
                "content": content,
                "format": format_type
            }
        )

    async def get_by_id(self, report_id: str) -> Optional[Report]:
        """Fetch a specific report by its primary ID."""
        return await db.report.find_unique(
            where={"id": report_id}
        )

    async def get_all_by_session(self, session_id: str) -> List[Report]:
        """Fetch all reports generated under a specific session, ordered newest first."""
        return await db.report.find_many(
            where={"sessionId": session_id},
            order={"createdAt": "desc"}
        )

report_repository = ReportRepository()
