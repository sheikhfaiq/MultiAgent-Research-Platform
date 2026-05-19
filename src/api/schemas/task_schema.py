from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel

class TaskResponse(BaseModel):
    id: str
    sessionId: str
    title: str
    description: Optional[str] = None
    status: str
    dependencies: Optional[Any] = None
    result: Optional[str] = None
    createdAt: datetime
    updatedAt: datetime

    class Config:
        from_attributes = True
