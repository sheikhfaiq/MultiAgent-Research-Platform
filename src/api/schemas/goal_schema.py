from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field

class GoalCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=150, description="The high-level goal name.")
    description: Optional[str] = Field(None, max_length=1000, description="Optional target description.")

class GoalResponse(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    status: str
    createdAt: datetime
    updatedAt: datetime

    class Config:
        from_attributes = True
