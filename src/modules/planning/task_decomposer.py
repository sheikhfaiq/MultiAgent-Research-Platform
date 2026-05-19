from typing import List, Dict

class TaskDecomposer:
    @staticmethod
    def decompose(goal_title: str, goal_description: str = "") -> List[Dict[str, object]]:
        """Create a small set of default subtasks for a high-level goal."""
        if not goal_title:
            return []

        title_lower = goal_title.lower()
        if any(keyword in title_lower for keyword in ["cyber", "security", "fintech"]):
            return [
                {
                    "title": "Analyze the fintech cybersecurity landscape",
                    "description": "Collect relevant threat models, regulatory drivers, and risk patterns.",
                    "dependencies": []
                },
                {
                    "title": "Validate compliance requirements",
                    "description": "Identify applicable fintech regulations and compliance controls.",
                    "dependencies": ["Analyze the fintech cybersecurity landscape"]
                },
                {
                    "title": "Synthesize a security report",
                    "description": "Produce a summarized report listing risks, mitigations, and recommendations.",
                    "dependencies": ["Validate compliance requirements"]
                }
            ]

        return [
            {
                "title": "Explore the goal domain",
                "description": f"Understand the scope and main objectives for: {goal_title}.",
                "dependencies": []
            },
            {
                "title": "Gather supporting information",
                "description": "Collect facts, examples, and relevant evidence to support the final output.",
                "dependencies": ["Explore the goal domain"]
            },
            {
                "title": "Compile the final summary",
                "description": "Combine the collected information into a structured deliverable.",
                "dependencies": ["Gather supporting information"]
            }
        ]
