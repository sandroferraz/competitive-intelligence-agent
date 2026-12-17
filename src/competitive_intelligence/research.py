from collections.abc import Callable
from dataclasses import dataclass
from time import monotonic
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict


class ResearchRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, str_min_length=1)
    question: str
    competitors: list[str] = []
    region: str | None = None
    language: str = "en"
    depth: Literal["basic", "detailed"] = "basic"


class Report(BaseModel):
    execution_id: str
    request: ResearchRequest
    status: Literal["completed", "incomplete", "failed"]
    evidence: str
    comparison: str
    estimated_usd: float = 0
    reason: str | None = None


@dataclass(frozen=True)
class Limits:
    tools: int = 1
    calls: int = 1
    retries: int = 0
    seconds: float = 30
    permissions: tuple[str, ...] = ("fixture.read",)


def research(
    request: ResearchRequest,
    lookup: Callable[[ResearchRequest], str],
    model: Callable[[ResearchRequest, str], str],
    limits: Limits = Limits(),
) -> Report:
    deadline = monotonic() + limits.seconds
    report = Report(
        execution_id=uuid4().hex,
        request=request,
        status="incomplete",
        evidence="",
        comparison="",
    )
    if limits.tools < 1:
        report.reason = "tool_limit"
    elif "fixture.read" not in limits.permissions:
        report.reason = "permission_denied"
    elif monotonic() >= deadline:
        report.reason = "deadline"
    if report.reason:
        return report
    try:
        report.evidence = lookup(request)
    except TimeoutError:
        report.reason = "timeout"
        return report
    except (OSError, ValueError, RuntimeError):
        report.status = "failed"
        report.reason = "tool_failure"
        return report
    if not report.evidence:
        report.reason = "missing_evidence"
        report.comparison = "No matching evidence available."
        return report
    report.reason = "call_limit"
    for _ in range(min(limits.calls, limits.retries + 1)):
        if monotonic() >= deadline:
            report.reason = "deadline"
            break
        try:
            report.comparison = model(request, report.evidence)
        except TimeoutError:
            report.reason = "timeout"
            continue
        except (OSError, ValueError, RuntimeError):
            report.status = "failed"
            report.reason = "provider_failure"
            break
        if monotonic() < deadline:
            report.status = "completed"
            report.reason = None
        else:
            report.reason = "deadline"
        break
    return report
