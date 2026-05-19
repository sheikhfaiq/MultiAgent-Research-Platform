from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field

class SessionCreate(BaseModel):
    goalId: str = Field(..., description="The associated goal UUID.")

class SessionResponse(BaseModel):
    id: str
    goalId: str
    status: str
    createdAt: datetime
    updatedAt: datetime

    class Config:
        from_attributes = True
