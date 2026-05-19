from typing import TypedDict, List, Dict, Any, Optional

class WorkflowState(TypedDict):
    session_id: str
    goal_id: str
    goal_title: str
    goal_desc: str
    
    # Plans & execution records
    tasks: List[Dict[str, Any]]
    research_findings: str
    
    # Validation & Critiques
    validation_results: List[Dict[str, Any]]
    critic_feedback: str
    approved: bool
    
    # Loop counts & Reports
    iteration: int
    report_content: str
    errors: List[str]
