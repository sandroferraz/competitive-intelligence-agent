import asyncio
from time import monotonic
from typing import Any

import pytest
from mcp.server.fastmcp import FastMCP
from mcp.shared.memory import create_connected_server_and_client_session
from mcp.types import ToolAnnotations

from competitive_intelligence.research import (
    CitedResearch,
    Limits,
    ResearchRequest,
    research,
)
from competitive_intelligence.tools import MCPTool, ToolRegistry

REQUEST = ResearchRequest(question="Compare Trello and Asana")
PERMISSIONS = ("web.search",)
HIT = {
    "url": "https://example.org/trello",
    "title": "Trello features",
    "excerpt": "Trello organizes work on boards using cards.",
}


def connect_to(server: FastMCP):
    return lambda: create_connected_server_and_client_session(server)


@pytest.mark.parametrize(
    ("server_id", "read_only", "permissions"),
    [
        ("another-server", True, PERMISSIONS),
        ("fixture", False, PERMISSIONS),
        ("fixture", True, ("fixture.read",)),
    ],
)
def test_registry_denies_before_connecting(server_id, read_only, permissions):
    registry = ToolRegistry(
        MCPTool(server_id, "search", read_only=read_only),
        allowed_servers={"fixture": lambda: pytest.fail("must not connect")},
    )
    with pytest.raises(PermissionError, match="Search tool denied"):
        registry.search(REQUEST, monotonic() + 1, permissions)


@pytest.mark.parametrize(
    ("registered_name", "read_only"), [("unknown", True), ("search", False)]
)
def test_registry_denies_unsanctioned_advertised_tools(registered_name, read_only):
    server = FastMCP("fixture")

    @server.tool(annotations=ToolAnnotations(readOnlyHint=read_only))
    def search(query: str) -> str:
        pytest.fail("must not invoke an unknown or writable tool")

    registry = ToolRegistry(
        MCPTool("fixture", registered_name, read_only=True),
        allowed_servers={"fixture": connect_to(server)},
    )
    with pytest.raises(PermissionError, match="Search tool denied"):
        registry.search(REQUEST, monotonic() + 1, PERMISSIONS)


@pytest.mark.parametrize(
    ("limits", "reason"),
    [
        (Limits(tools=0, permissions=PERMISSIONS), "tool_limit"),
        (Limits(calls=0, permissions=PERMISSIONS), "call_limit"),
        (Limits(seconds=0, permissions=PERMISSIONS), "deadline"),
    ],
)
def test_run_budget_exhaustion_does_not_connect(limits, reason):
    registry = ToolRegistry(
        MCPTool("fixture", "search", read_only=True),
        allowed_servers={"fixture": lambda: pytest.fail("must not connect")},
    )
    report = research(
        REQUEST,
        lambda _: pytest.fail("fixture lookup"),
        lambda *_: pytest.fail("model call"),
        limits,
        cited=CitedResearch(registry.search, lambda *_: pytest.fail("model call")),
    )
    assert report.status == "incomplete"
    assert report.reason == reason


@pytest.mark.parametrize("seconds", [0, -1])
def test_registry_does_not_connect_at_deadline(seconds):
    registry = ToolRegistry(
        MCPTool("fixture", "search", read_only=True),
        allowed_servers={"fixture": lambda: pytest.fail("must not connect")},
    )
    with pytest.raises(TimeoutError):
        registry.search(REQUEST, monotonic() + seconds, PERMISSIONS)


def test_mcp_timeout_cancels_call_without_retry_or_model():
    invoked: list[str] = []
    server = FastMCP("fixture")

    @server.tool(annotations=ToolAnnotations(readOnlyHint=True))
    async def search(query: str) -> str:
        invoked.append("started")
        try:
            await asyncio.sleep(10)
        finally:
            invoked.append("cancelled")
        return "unreachable"

    registry = ToolRegistry(
        MCPTool("fixture", "search", read_only=True),
        allowed_servers={"fixture": connect_to(server)},
        search_seconds=0.25,
    )
    report = research(
        REQUEST,
        lambda _: pytest.fail("fixture lookup"),
        lambda *_: pytest.fail("model call"),
        Limits(retries=2, calls=3, permissions=PERMISSIONS),
        cited=CitedResearch(registry.search, lambda *_: pytest.fail("model call")),
    )
    assert report.status == "incomplete"
    assert report.reason == "timeout"
    assert invoked == ["started", "cancelled"]


@pytest.mark.parametrize(
    ("payload", "limits", "reason"),
    [
        ({"sources": [HIT, HIT]}, {"max_sources": 1}, "source_limit"),
        (
            {"sources": [dict(HIT, excerpt="x" * 1000)]},
            {"max_response_bytes": 512},
            "response_limit",
        ),
        (
            {"sources": [dict(HIT, url="https://user:token@example.org/a")]},
            {},
            "tool_failure",
        ),
        ({"sources": [dict(HIT, url="http://127.0.0.1/a")]}, {}, "tool_failure"),
        ({"sources": [dict(HIT, url="javascript:alert(1)")]}, {}, "tool_failure"),
        ({"sources": [dict(HIT, title=" ")]}, {}, "tool_failure"),
        ({"unexpected": "secret payload"}, {}, "tool_failure"),
    ],
)
def test_invalid_search_results_do_not_reach_model(payload, limits, reason):
    server = FastMCP("fixture")

    @server.tool(annotations=ToolAnnotations(readOnlyHint=True))
    def search(query: str) -> dict[str, Any]:
        return payload

    registry = ToolRegistry(
        MCPTool("fixture", "search", read_only=True),
        allowed_servers={"fixture": connect_to(server)},
        **limits,
    )
    report = research(
        REQUEST,
        lambda _: pytest.fail("fixture lookup"),
        lambda *_: pytest.fail("model call"),
        Limits(permissions=PERMISSIONS),
        cited=CitedResearch(registry.search, lambda *_: pytest.fail("model call")),
    )
    assert report.status == ("failed" if reason == "tool_failure" else "incomplete")
    assert report.reason == reason
    assert not report.sources
    assert "secret payload" not in report.model_dump_json()
    assert "token" not in report.model_dump_json()


@pytest.mark.parametrize(
    ("limits", "reason"),
    [
        ({"max_sources": 0}, "source_limit"),
        ({"max_response_bytes": 0}, "response_limit"),
    ],
)
def test_empty_search_budget_does_not_connect(limits, reason):
    registry = ToolRegistry(
        MCPTool("fixture", "search", read_only=True),
        allowed_servers={"fixture": lambda: pytest.fail("must not connect")},
        **limits,
    )
    report = research(
        REQUEST,
        lambda _: pytest.fail("fixture lookup"),
        lambda *_: pytest.fail("model call"),
        Limits(permissions=PERMISSIONS),
        cited=CitedResearch(registry.search, lambda *_: pytest.fail("model call")),
    )
    assert report.status == "incomplete"
    assert report.reason == reason


def test_registry_does_not_invoke_tool_when_discovery_exhausts_time(monkeypatch):
    from mcp.server import Server
    from mcp.types import Tool

    from competitive_intelligence import tools

    clock = [0.0]
    monkeypatch.setattr(tools, "monotonic", lambda: clock[0])
    server = Server("fixture")

    @server.list_tools()
    async def list_tools():
        clock[0] = 1.0
        return [
            Tool(
                name="search",
                inputSchema={"type": "object"},
                annotations=ToolAnnotations(readOnlyHint=True),
            )
        ]

    @server.call_tool()
    async def search(name, arguments):
        pytest.fail("must not invoke after reaching deadline")

    registry = ToolRegistry(
        MCPTool("fixture", "search", read_only=True),
        allowed_servers={
            "fixture": lambda: create_connected_server_and_client_session(server)
        },
    )
    with pytest.raises(TimeoutError):
        registry.search(REQUEST, 1.0, PERMISSIONS)
