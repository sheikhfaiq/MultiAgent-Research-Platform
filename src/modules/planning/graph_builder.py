from typing import Dict, Any, List

class GraphBuilder:
    @staticmethod
    def build_task_graph(tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Return a simple dependency graph of tasks."""
        return {
            task["title"]: {
                "description": task.get("description", ""),
                "dependencies": task.get("dependencies", [])
            }
            for task in tasks
        }
