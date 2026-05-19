import logging
from typing import Any, Dict
from src.graphs.workflow_graph import workflow_graph

logger = logging.getLogger("autonomous_platform.orchestration")

class Orchestrator:
    async def run(self, initial_state: Dict[str, Any]) -> Any:
        logger.info("Orchestrator starting workflow execution")
        return await workflow_graph.ainvoke(initial_state)

orchestrator = Orchestrator()
