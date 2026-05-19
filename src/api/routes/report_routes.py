from typing import List
from fastapi import APIRouter
from src.api.schemas.report_schema import ReportResponse
from src.api.controllers.report_controller import report_controller

router = APIRouter()

@router.get("/sessions/{session_id}", response_model=List[ReportResponse])
async def get_session_reports(session_id: str):
    """Retrieve all synthesized reports compiled for a specific session."""
    return await report_controller.get_session_reports(session_id)

@router.get("/{id}", response_model=ReportResponse)
async def get_report(id: str):
    """Retrieve a specific synthesized publication report by its ID."""
    return await report_controller.get_report(id)
