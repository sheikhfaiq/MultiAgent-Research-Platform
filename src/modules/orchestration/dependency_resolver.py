from typing import List, Dict, Any

class DependencyResolver:
    @staticmethod
    def get_ready_tasks(tasks: List[Dict[str, Any]], completed: List[str]) -> List[Dict[str, Any]]:
        return [
            task for task in tasks
            if all(dep in completed for dep in task.get("dependencies", []))
        ]

dependency_resolver = DependencyResolver()
