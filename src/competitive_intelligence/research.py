from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from ipaddress import ip_address
from time import monotonic
from typing import Literal
from uuid import uuid4

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field, field_validator


class ResearchRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, str_min_length=1)
    question: str
    competitors: list[str] = []
    region: str | None = None
    language: str = "en"
    depth: Literal["basic", "detailed"] = "basic"


class Source(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, str_min_length=1)
    id: str
    url: AnyHttpUrl
    title: str
    retrieved_on: date
    excerpt: str

    @field_validator("url")
    @classmethod
    def public_url(cls, value: AnyHttpUrl) -> AnyHttpUrl:
        if (
            value.username is not None
            or value.password is not None
            or value.host is None
        ):
            raise ValueError("Source URL must be public and contain no credentials")
        hostname = value.host.rstrip(".").lower()
        try:
            address = ip_address(hostname.strip("[]"))
        except ValueError:
            if "." not in hostname or hostname.endswith(
                (".localhost", ".local", ".internal")
            ):
                raise ValueError("Source URL must be public") from None
        else:
            if not address.is_global or address.is_multicast:
                raise ValueError("Source URL must be public")
        return value


class Claim(BaseModel):
    kind: Literal["observed", "inference", "unknown", "unsupported"]
    text: str
    source_ids: list[str] = Field(default_factory=list)


class SearchLimitExceeded(Exception):
    def __init__(self, reason: Literal["source_limit", "response_limit"]):
        super().__init__(reason)
        self.reason = reason


SourceLookup = Callable[[ResearchRequest, float, tuple[str, ...]], list[Source]]


@dataclass(frozen=True)
class CitedResearch:
    lookup: SourceLookup
    analyze: Callable[[ResearchRequest, list[Source]], list[Claim]]
    source_origin: Literal["fixture", "live_public_search"] = "fixture"


class Report(BaseModel):
    execution_id: str
    request: ResearchRequest
    status: Literal["completed", "incomplete", "failed"]
    evidence: str
    comparison: str
    estimated_usd: float = 0
    reason: str | None = None
    sources: list[Source] = Field(default_factory=list)
    claims: list[Claim] = Field(default_factory=list)
    source_origin: Literal["fixture", "live_public_search"] | None = None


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
    *,
    cited: CitedResearch | None = None,
) -> Report:
    deadline = monotonic() + limits.seconds
    report = Report(
        execution_id=uuid4().hex,
        request=request,
        status="incomplete",
        evidence="",
        comparison="",
        source_origin=cited.source_origin if cited else None,
    )
    if limits.tools < 1:
        report.reason = "tool_limit"
    elif cited is None and "fixture.read" not in limits.permissions:
        report.reason = "permission_denied"
    elif monotonic() >= deadline:
        report.reason = "deadline"
    elif cited is not None and limits.calls < 1:
        report.reason = "call_limit"
    if report.reason:
        return report
    try:
        if cited is None:
            report.evidence = lookup(request)
        else:
            report.sources = cited.lookup(request, deadline, limits.permissions)
            report.evidence = "\n".join(source.excerpt for source in report.sources)
            if cited.source_origin == "fixture":
                report.claims = [
                    Claim(kind="observed", text=source.excerpt, source_ids=[source.id])
                    for source in report.sources
                ]
    except SearchLimitExceeded as error:
        report.reason = error.reason
        return report
    except TimeoutError:
        report.reason = "timeout"
        return report
    except PermissionError:
        if cited is None:
            report.status = "failed"
            report.reason = "tool_failure"
        else:
            report.reason = "permission_denied"
        return report
    except (OSError, ValueError, RuntimeError):
        report.status = "failed"
        report.reason = "tool_failure"
        return report
    if not report.evidence:
        report.reason = "missing_evidence"
        report.comparison = "No matching evidence available."
        if cited is not None:
            report.claims = [
                Claim(
                    kind="unknown", text="No sources support the requested comparison."
                )
            ]
        return report
    report.reason = "call_limit"
    for _ in range(min(limits.calls, limits.retries + 1)):
        if monotonic() >= deadline:
            report.reason = "deadline"
            break
        try:
            if cited is None:
                analysis: str | list[Claim] = model(request, report.evidence)
            else:
                analysis = cited.analyze(request, report.sources)
        except TimeoutError:
            report.reason = "timeout"
            continue
        except (OSError, ValueError, RuntimeError):
            report.status = "failed"
            report.reason = "provider_failure"
            break
        if isinstance(analysis, str):
            report.comparison = analysis
        if monotonic() >= deadline:
            report.reason = "deadline"
            break
        if isinstance(analysis, list):
            report.comparison = "See the classified comparison claims below."
            report.claims.extend(analysis)
            if any(claim.kind in ("unknown", "unsupported") for claim in analysis):
                report.reason = "insufficient_evidence"
                break
        report.status = "completed"
        report.reason = None
        break
    return report
