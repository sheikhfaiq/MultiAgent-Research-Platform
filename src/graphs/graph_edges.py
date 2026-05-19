from typing import Dict, Optional

class GraphEdge:
    def __init__(self, source: str, target: str, condition: Optional[str] = None):
        self.source = source
        self.target = target
        self.condition = condition

class GraphEdges:
    def __init__(self):
        self.edges = []

    def add(self, edge: GraphEdge):
        self.edges.append(edge)

    def get_edges(self):
        return self.edges
