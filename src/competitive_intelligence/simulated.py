import re

from .research import ResearchRequest

FIXTURES = {
    "trello": "Trello organizes work on boards using cards.",
    "asana": "Asana organizes tasks into projects.",
    "clickup": "ClickUp groups lists in spaces.",
}


def lookup(request: ResearchRequest) -> str:
    requested = [name.casefold() for name in request.competitors]
    if not requested:
        requested = [
            name
            for name in FIXTURES
            if name in re.findall(r"\w+", request.question.casefold())
        ]
    if len(set(requested)) < 2 or any(name not in FIXTURES for name in requested):
        return ""
    return "Simulated fixture: " + " ".join(FIXTURES[name] for name in requested)


def compare(request: ResearchRequest, evidence: str) -> str:
    emphasis = {
        "Trello": "visual card movement",
        "Asana": "project task tracking",
        "ClickUp": "grouping related lists",
    }
    return "Compare by workflow: " + "; ".join(
        f"{name} emphasizes {focus}"
        for name, focus in emphasis.items()
        if name in evidence
    )
