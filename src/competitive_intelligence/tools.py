import asyncio
from collections.abc import Callable, Mapping
from contextlib import AbstractAsyncContextManager
from dataclasses import dataclass, field
from datetime import UTC, datetime
from math import isfinite
from time import monotonic
from typing import Any

from mcp import ClientSession
from mcp.types import CallToolResult

from .research import ResearchRequest, SearchLimitExceeded, Source

Connection = Callable[[], AbstractAsyncContextManager[ClientSession]]


def _structured_hits(result: CallToolResult) -> list[dict[str, Any]]:
    hits = (result.structuredContent or {}).get("sources")
    if not isinstance(hits, list):
        raise TypeError("Invalid source list")
    return hits


@dataclass(frozen=True)
class MCPTool:
    server: str
    name: str
    read_only: bool
    arguments: Mapping[str, Any] = field(default_factory=dict)
    decode: Callable[[CallToolResult], list[dict[str, Any]]] = _structured_hits


@dataclass(frozen=True)
class ToolRegistry:
    """One registered, read-only MCP search with a bound on each lookup."""

    tool: MCPTool
    allowed_servers: Mapping[str, Connection]
    search_seconds: float = 5
    max_sources: int = 5
    max_response_bytes: int = 24_000
    utc_now: Callable[[], datetime] = lambda: datetime.now(UTC)

    def search(
        self, request: ResearchRequest, deadline: float, permissions: tuple[str, ...]
    ) -> list[Source]:
        connect = self.allowed_servers.get(self.tool.server)
        if (
            connect is None
            or not self.tool.read_only
            or "web.search" not in permissions
        ):
            raise PermissionError("Search tool denied")
        if self.max_sources <= 0:
            raise SearchLimitExceeded("source_limit")
        if self.max_response_bytes <= 0:
            raise SearchLimitExceeded("response_limit")
        if not isfinite(deadline) or not isfinite(self.search_seconds):
            raise TimeoutError("Invalid search deadline")
        search_deadline = min(deadline, monotonic() + self.search_seconds)
        _remaining(search_deadline)
        return asyncio.run(self._search(request, search_deadline, connect))

    async def _search(
        self, request: ResearchRequest, deadline: float, connect: Connection
    ) -> list[Source]:
        query = [request.question]
        if request.competitors:
            query.append(f"Competitors: {', '.join(request.competitors)}")
        if request.region:
            query.append(f"Region: {request.region}")
        result = None
        try:
            async with asyncio.timeout(_remaining(deadline)), connect() as session:
                _remaining(deadline)
                available = await session.list_tools()
                for tool in available.tools:
                    if (
                        tool.name == self.tool.name
                        and tool.annotations
                        and tool.annotations.readOnlyHint is True
                    ):
                        _remaining(deadline)
                        result = await session.call_tool(
                            self.tool.name,
                            {**self.tool.arguments, "query": "\n".join(query)},
                        )
                        break
        except SearchLimitExceeded:
            raise
        except TimeoutError:
            raise TimeoutError("Search timed out") from None
        except Exception:  # noqa: BLE001
            # MCP can wrap errors from the active session in an exception group.
            _remaining(deadline)
            raise RuntimeError("Search tool failed") from None
        _remaining(deadline)
        if result is None:
            raise PermissionError("Search tool denied")
        try:
            if result.isError:
                raise ValueError("Invalid search response")
            if len(result.model_dump_json().encode("utf-8")) > self.max_response_bytes:
                raise SearchLimitExceeded("response_limit")
            hits = self.tool.decode(result)
            if len(hits) > self.max_sources:
                raise SearchLimitExceeded("source_limit")
            retrieved_on = self.utc_now().astimezone(UTC).date()
            return [
                Source.model_validate(
                    {
                        "id": f"S{index}",
                        "url": hit["url"],
                        "title": hit["title"],
                        "excerpt": hit["excerpt"],
                        "retrieved_on": retrieved_on,
                    }
                )
                for index, hit in enumerate(hits, start=1)
            ]
        except (ValueError, KeyError, TypeError):
            raise RuntimeError("Search tool failed") from None


def _remaining(deadline: float) -> float:
    remaining = deadline - monotonic()
    if remaining <= 0:
        raise TimeoutError("Search timed out")
    return remaining
