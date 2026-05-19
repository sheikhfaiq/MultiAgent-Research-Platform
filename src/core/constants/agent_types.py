from enum import Enum

class AgentTypes(str, Enum):
    PLANNER = "PLANNER"
    RESEARCHER = "RESEARCHER"
    VALIDATOR = "VALIDATOR"
    CRITIC = "CRITIC"
    REPORTER = "REPORTER"
    MEMORY = "MEMORY"
