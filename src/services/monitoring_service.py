import logging
from typing import Dict, Any
from src.repositories.execution_repository import execution_repository
from src.repositories.memory_repository import memory_repository

logger = logging.getLogger("autonomous_platform.services.monitoring")

class MonitoringService:
    async def get_session_status(self, session_id: str) -> Dict[str, Any]:
        """Aggregate dynamic agent load metrics and active subtask steps for live socket dashboards."""
        logger.info(f"MonitoringService auditing session workload for session: {session_id}")
        
        active_tasks = await execution_repository.get_active_tasks(session_id)
        busy_agents = await memory_repository.get_busy_agents(session_id)
        
        # Estimate overall platform workforce load factor
        workforce_load = min(100.0, len(busy_agents) * 20.0)
        
        return {
            "session_id": session_id,
            "running_tasks": [t.title for t in active_tasks],
            "active_busy_agents": [a.name for a in busy_agents],
            "platform_workforce_load_factor": workforce_load
        }

# Singleton global instance
monitoring_service = MonitoringService()
