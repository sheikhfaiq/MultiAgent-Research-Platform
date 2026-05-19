from typing import List, Optional, Any
from prisma.models import Task
from prisma import Json
from src.infrastructure.database.prisma_client import db

class TaskRepository:
    async def create(self, session_id: str, title: str, description: Optional[str] = None, dependencies: Optional[Any] = None) -> Task:
        """Create a new subtask record with optional dependency relations in JSON format."""
        deps_json = Json(dependencies) if dependencies is not None else None
        return await db.task.create(
            data={
                "sessionId": session_id,
                "title": title,
                "description": description,
                "status": "PENDING",
                "dependencies": deps_json
            }
        )

    async def get_by_id(self, task_id: str) -> Optional[Task]:
        """Fetch a specific subtask by its ID."""
        return await db.task.find_unique(
            where={"id": task_id}
        )

    async def get_all_by_session(self, session_id: str) -> List[Task]:
        """Fetch all subtasks in a session, in the order they were planned."""
        return await db.task.find_many(
            where={"sessionId": session_id},
            order={"createdAt": "asc"}
        )

    async def update_status(self, task_id: str, status: str, result: Optional[str] = None) -> Optional[Task]:
        """Update a subtask's status and its text result."""
        data = {"status": status}
        if result is not None:
            data["result"] = result
        return await db.task.update(
            where={"id": task_id},
            data=data
        )

task_repository = TaskRepository()
