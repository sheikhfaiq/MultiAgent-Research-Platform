from datetime import datetime
from pydantic import BaseModel

class ReportResponse(BaseModel):
    id: str
    sessionId: str
    title: str
    content: str
    format: str
    createdAt: datetime
    updatedAt: datetime

    class Config:
        from_attributes = True
