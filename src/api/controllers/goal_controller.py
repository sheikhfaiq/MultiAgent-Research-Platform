import logging
from fastapi import HTTPException, status
from src.api.schemas.goal_schema import GoalCreate, GoalResponse
from src.services.goal_service import goal_service

logger = logging.getLogger("autonomous_platform.controllers.goal")

class GoalController:
    async def create_goal(self, goal_in: GoalCreate) -> GoalResponse:
        """Create a new high-level goal."""
        try:
            goal = await goal_service.create_goal(goal_in.title, goal_in.description)
            return GoalResponse.model_validate(goal)
        except Exception as e:
            logger.error(f"Error in GoalController.create_goal: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Unable to create goal: {str(e)}"
            )

    async def get_goal(self, goal_id: str) -> GoalResponse:
        """Fetch a specific goal by UUID."""
        goal = await goal_service.get_goal_by_id(goal_id)
        if not goal:
            logger.warning(f"Goal with ID {goal_id} not found")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Goal with ID {goal_id} not found"
            )
        return GoalResponse.model_validate(goal)

    async def get_all_goals(self) -> list[GoalResponse]:
        """Fetch all user goals."""
        try:
            goals = await goal_service.get_all_goals()
            return [GoalResponse.model_validate(g) for g in goals]
        except Exception as e:
            logger.error(f"Error in GoalController.get_all_goals: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Unable to fetch goals."
            )

goal_controller = GoalController()
