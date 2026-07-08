"""
Mock Data Tool: provides plausible placeholder data when the user's
request omits information the document needs (budget figures, team
names, sample metrics, etc.).

The agent uses this sparingly and always records what it filled in
as an "assumption" so the final document is transparent about what
was invented versus what the user actually specified.
"""

import random
from typing import List


def sample_team_members(count: int = 4) -> List[str]:
    names = [
        "Alex Rivera", "Priya Nair", "Jordan Lee", "Sam Okafor",
        "Maria Chen", "Daniel Kim", "Fatima Rahman", "Chris Novak",
    ]
    return random.sample(names, k=min(count, len(names)))


def sample_budget_range() -> str:
    options = ["$25,000 - $50,000", "$50,000 - $100,000", "$100,000 - $250,000", "$250,000 - $500,000"]
    return random.choice(options)


def sample_timeline_weeks() -> int:
    return random.choice([4, 6, 8, 12, 16])


def sample_kpis() -> List[str]:
    return [
        "User adoption rate",
        "Monthly active users",
        "Customer satisfaction score",
        "Time-to-value for new customers",
        "Revenue growth rate",
    ]


def sample_risk_items() -> List[str]:
    return [
        "Scope creep due to evolving requirements",
        "Dependency on third-party vendor availability",
        "Key personnel availability during critical phases",
        "Budget overruns from unplanned integration work",
    ]
