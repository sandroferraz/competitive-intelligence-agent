import re

from .research import Claim, ResearchRequest, Source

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


WORKFLOW_FOCUS = {
    "Trello": ("visual card movement", "boards and cards"),
    "Asana": ("project task tracking", "tasks and projects"),
    "ClickUp": ("grouping related lists", "spaces and lists"),
}


def compare(request: ResearchRequest, evidence: str) -> str:
    return "Compare by workflow: " + "; ".join(
        f"{name} emphasizes {focus}"
        for name, (focus, _) in WORKFLOW_FOCUS.items()
        if name in evidence
    )


def compare_cited(request: ResearchRequest, sources: list[Source]) -> list[Claim]:
    requested = _workflow_competitors(request)
    if len(requested) < 2:
        return [
            Claim(
                kind="unknown",
                text="The fixture covers workflow comparisons of at least two distinct, named products.",
            )
        ]

    candidates = {name.casefold(): focus for name, focus in WORKFLOW_FOCUS.items()}
    claims = []
    for key, name in requested.items():
        candidate = candidates.get(key)
        if candidate is None:
            claims.append(
                Claim(kind="unknown", text=f"The workflow focus of {name} is unknown.")
            )
            continue
        proposal, supported_focus = candidate
        # Only known fixture statements support a workflow inference. All other
        # excerpts remain source observations, including contradictory text.
        expected = FIXTURES[key].casefold()
        citations = [
            source.id for source in sources if source.excerpt.casefold() == expected
        ]
        if citations:
            claims.append(
                Claim(
                    kind="inference",
                    text=f"{name} may suit a workflow focused on {supported_focus}.",
                    source_ids=citations,
                )
            )
        elif any(
            key in re.findall(r"\w+", source.excerpt.casefold()) for source in sources
        ):
            claims.append(
                Claim(kind="unsupported", text=f"{name} emphasizes {proposal}.")
            )
        else:
            claims.append(
                Claim(kind="unknown", text=f"The workflow focus of {name} is unknown.")
            )
    return claims


def _workflow_competitors(request: ResearchRequest) -> dict[str, str]:
    question = " ".join(request.question.split()).rstrip("?")
    if question.casefold() in {"compare", "compare products", "compare workflows"}:
        return {name.casefold(): name for name in request.competitors}
    comparison = re.fullmatch(
        r"(?:compare +)?([\w-]+) +(and|with|vs\.?|versus) +([\w-]+)(?: +workflows?)?",
        question,
        flags=re.IGNORECASE,
    )
    if comparison is None:
        return {}
    first, _, second = comparison.groups()
    requested = {name.casefold(): name for name in (first, second)}
    if request.competitors and set(requested) != {
        name.casefold() for name in request.competitors
    }:
        return {}
    return requested
