from typing import Callable, Dict, Any

class ConditionalRoute:
    def __init__(self, condition: Callable[[Dict[str, Any]], str], route_map: Dict[str, str]):
        self.condition = condition
        self.route_map = route_map

    def route(self, state: Dict[str, Any]) -> str:
        return self.route_map[self.condition(state)]
