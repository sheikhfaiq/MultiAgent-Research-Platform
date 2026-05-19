from datetime import datetime
from pydantic import BaseModel

class AgentResponse(BaseModel):
    id: str
    sessionId: str
    name: str
    type: str
    status: str
    createdAt: datetime
    updatedAt: datetime

    class Config:
        from_attributes = True
