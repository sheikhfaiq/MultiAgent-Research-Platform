import logging
from fastapi import HTTPException, status
from src.api.schemas.task_schema import TaskResponse
from src.api.schemas.agent_schema import AgentResponse
from src.repositories.task_repository import task_repository
from src.repositories.agent_repository import agent_repository

logger = logging.getLogger("autonomous_platform.controllers.workflow")

class WorkflowController:
    async def get_session_tasks(self, session_id: str) -> list[TaskResponse]:
        """Fetch all execution tasks generated within a session."""
        try:
            tasks = await task_repository.get_all_by_session(session_id)
            return [TaskResponse.model_validate(t) for t in tasks]
        except Exception as e:
            logger.error(f"Error in WorkflowController.get_session_tasks: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Unable to fetch session tasks: {str(e)}"
            )

    async def get_session_agents(self, session_id: str) -> list[AgentResponse]:
        """Fetch all dynamically spawned worker agents active in a session."""
        try:
            agents = await agent_repository.get_all_by_session(session_id)
            return [AgentResponse.model_validate(a) for a in agents]
        except Exception as e:
            logger.error(f"Error in WorkflowController.get_session_agents: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Unable to fetch session agents: {str(e)}"
            )

workflow_controller = WorkflowController()
