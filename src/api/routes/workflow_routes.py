from typing import List
from fastapi import APIRouter
from src.api.schemas.task_schema import TaskResponse
from src.api.schemas.agent_schema import AgentResponse
from src.api.controllers.workflow_controller import workflow_controller

router = APIRouter()

@router.get("/sessions/{session_id}/tasks", response_model=List[TaskResponse])
async def get_session_tasks(session_id: str):
    """Retrieve all planned and completed subtasks generated for a specific session."""
    return await workflow_controller.get_session_tasks(session_id)

@router.get("/sessions/{session_id}/agents", response_model=List[AgentResponse])
async def get_session_agents(session_id: str):
    """Retrieve all spawned worker agents active in a session."""
    return await workflow_controller.get_session_agents(session_id)
