from typing import Dict, Any, List

class DependencyBuilder:
    @staticmethod
    def resolve_dependencies(tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Ensure dependency lists are normalized and deterministic."""
        for task in tasks:
            task["dependencies"] = list(task.get("dependencies") or [])
        return tasks
