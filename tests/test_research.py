import pytest

from competitive_intelligence.research import Limits, ResearchRequest, research

request = ResearchRequest(question="Compare")


@pytest.mark.parametrize(
    "limits", [Limits(tools=0), Limits(seconds=0), Limits(permissions=())]
)
def test_denied_lookup(limits):
    report = research(
        request,
        lambda _: pytest.fail("lookup denied"),
        lambda *_: pytest.fail("no evidence"),
        limits,
    )
    assert report.status == "incomplete"


def test_timeout_stops_at_call_limit():
    attempts = []

    def timeout(*args):
        attempts.append(1)
        raise TimeoutError("secret")

    report = research(request, lambda _: "fixture", timeout, Limits(calls=1, retries=1))
    assert attempts == [1]
    assert report.reason == "timeout"
    assert report.status == "incomplete"
    assert "secret" not in report.model_dump_json()


def test_provider_failure():
    def fail(*args):
        raise ValueError("secret")

    report = research(request, lambda _: "fixture", fail)
    assert report.status == "failed"
    assert report.reason == "provider_failure"
    assert "secret" not in report.model_dump_json()


@pytest.mark.parametrize(
    ("limits", "reason"),
    [
        (Limits(seconds=0), "deadline"),
        (Limits(tools=0), "tool_limit"),
        (Limits(calls=0), "call_limit"),
        (Limits(permissions=()), "permission_denied"),
    ],
)
def test_limits(limits, reason):
    report = research(
        request, lambda _: "fixture", lambda *_: pytest.fail("blocked"), limits
    )
    assert report.reason == reason


def test_fixture_permissionerror_remains_a_tool_failure():
    def denied(_request):
        raise PermissionError("secret")

    report = research(request, denied, lambda *_: pytest.fail("model call"))
    assert report.status == "failed"
    assert report.reason == "tool_failure"
    assert "secret" not in report.model_dump_json()


def test_existing_comparison_is_retained_when_the_model_returns_late(monkeypatch):
    from importlib import import_module

    research_module = import_module("competitive_intelligence.research")
    times = iter((0, 0, 0, 1))
    monkeypatch.setattr(research_module, "monotonic", lambda: next(times))
    report = research(
        request, lambda _: "evidence", lambda *_: "comparison", Limits(seconds=1)
    )
    assert report.status == "incomplete"
    assert report.reason == "deadline"
    assert report.comparison == "comparison"
