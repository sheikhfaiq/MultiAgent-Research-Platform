from typing import List
from fastapi import APIRouter, status, Depends
from src.api.schemas.goal_schema import GoalCreate, GoalResponse
from src.api.controllers.goal_controller import goal_controller

router = APIRouter()

@router.post("", response_model=GoalResponse, status_code=status.HTTP_201_CREATED)
async def create_goal(goal_in: GoalCreate):
    """Create a new high-level user goal for autonomous planning and execution."""
    return await goal_controller.create_goal(goal_in)

@router.get("", response_model=List[GoalResponse])
async def get_all_goals():
    """List all created goals."""
    return await goal_controller.get_all_goals()

@router.get("/{id}", response_model=GoalResponse)
async def get_goal(id: str):
    """Retrieve details of a specific high-level goal by ID."""
    return await goal_controller.get_goal(id)
