"""One fixed, anonymous Exa smoke test. The normal CLI does not invoke it."""

import argparse
import asyncio
import json
import re
from collections.abc import AsyncIterator, Iterator, Sequence
from contextlib import asynccontextmanager
from typing import Any

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp.types import CallToolResult, TextContent

from . import simulated
from .cli import write_report
from .research import (
    CitedResearch,
    Claim,
    Limits,
    Report,
    ResearchRequest,
    SearchLimitExceeded,
    Source,
    research,
)
from .tools import MCPTool, ToolRegistry

ENDPOINT = "https://mcp.exa.ai/mcp?tools=web_search_advanced_exa"
TOOL = "web_search_advanced_exa"
QUERY = "Compare Trello and Asana workflows using official Trello and Asana product documentation."
MAX_HTTP_BYTES = 128 * 1024
SMOKE_SECONDS = 12
_METHODS = frozenset(
    {"initialize", "notifications/initialized", "tools/list", "tools/call"}
)


class _HTTPBudget:
    def __init__(self) -> None:
        self.remaining = MAX_HTTP_BYTES
        self.exhausted = False
        self.sent: set[str] = set()
        self.owner = asyncio.current_task()

    async def request(self, request: httpx.Request) -> None:
        if request.method != "POST" or request.url != httpx.URL(ENDPOINT):
            raise RuntimeError("Unexpected MCP request")
        if self.exhausted or self.remaining <= 0:
            self.consume(1)
        method = json.loads(request.content)["method"]
        if method not in _METHODS or method in self.sent:
            raise RuntimeError("Unexpected MCP method")
        if any(
            header in request.headers
            for header in (
                "authorization",
                "cookie",
                "proxy-authorization",
                "x-api-key",
            )
        ):
            raise RuntimeError("MCP credentials are forbidden")
        request.headers["Accept-Encoding"] = "identity"
        self.sent.add(method)

    def consume(self, size: int) -> None:
        if size > self.remaining:
            self.exhausted = True
            # The SDK can log a stream parsing error without waking its caller.
            if self.owner is not None:
                self.owner.cancel()
            raise SearchLimitExceeded("response_limit")
        self.remaining -= size

    async def response(self, response: httpx.Response) -> None:
        if (
            response.is_redirect
            or response.headers.get("content-encoding", "identity").lower()
            != "identity"
        ):
            raise RuntimeError("Unexpected MCP HTTP response")
        length = response.headers.get("content-length")
        if length is not None and int(length) > self.remaining:
            self.consume(int(length))
        if response.is_stream_consumed:
            self.consume(len(response.content))
        elif isinstance(response.stream, httpx.AsyncByteStream):
            response.stream = _BoundedStream(response.stream, self)
        else:
            raise TypeError("Invalid MCP response stream")


class _BoundedStream(httpx.AsyncByteStream):
    def __init__(self, stream: httpx.AsyncByteStream, budget: _HTTPBudget) -> None:
        self.stream = stream
        self.budget = budget

    async def __aiter__(self) -> AsyncIterator[bytes]:
        async for chunk in self.stream:
            self.budget.consume(len(chunk))
            yield chunk

    async def aclose(self) -> None:
        await self.stream.aclose()


@asynccontextmanager
async def _connect(
    transport: httpx.AsyncBaseTransport | None,
) -> AsyncIterator[ClientSession]:
    budget = _HTTPBudget()
    try:
        async with (
            httpx.AsyncClient(
                transport=transport,
                follow_redirects=False,
                event_hooks={
                    "request": [budget.request],
                    "response": [budget.response],
                },
            ) as client,
            streamable_http_client(
                ENDPOINT, http_client=client, terminate_on_close=False
            ) as (read, write, _),
            ClientSession(read, write) as session,
        ):
            await session.initialize()
            yield session
    finally:
        if budget.exhausted:
            raise SearchLimitExceeded("response_limit") from None


def _decode(result: CallToolResult) -> list[dict[str, Any]]:
    if len(result.content) != 1 or not isinstance(result.content[0], TextContent):
        raise ValueError("Invalid Exa response")
    text = result.content[0].text
    if (
        text
        == "No search results found. Please try a different query or adjust your filters."
    ):
        return []
    payload = json.loads(text)
    if not isinstance(payload, dict) or not isinstance(payload.get("results"), list):
        raise TypeError("Invalid Exa response")
    hits = []
    for hit in payload["results"]:
        if not isinstance(hit, dict):
            raise TypeError("Invalid Exa source")
        highlights = hit.get("highlights", [])
        if not isinstance(highlights, list) or not all(
            isinstance(part, str) for part in highlights
        ):
            raise ValueError("Invalid Exa highlight")
        excerpt = " ".join(highlights).strip() or hit.get("text")
        if not isinstance(excerpt, str) or not excerpt.strip():
            raise ValueError("Missing Exa excerpt")
        hits.append(
            {"url": hit["url"], "title": hit["title"], "excerpt": excerpt[:600]}
        )
    return hits


_WORKFLOW_EVIDENCE = {
    "Trello": re.compile(
        r"^(?:use boards and cards\b|(?:add and customize|organize|move) cards?\b[^.!?]{0,80}\b(?:on|across) (?:a |the )?boards?\b)",
        re.IGNORECASE,
    ),
    "Asana": re.compile(
        r"^(?:organize work into projects\b|asana (?:natively )?supports (?:advanced )?task management\b)",
        re.IGNORECASE,
    ),
}


def _compare(_request: ResearchRequest, sources: list[Source]) -> list[Claim]:
    claims: list[Claim] = []
    supporting_ids = []
    observations = {
        "Trello": "The Trello vendor source describes task organization with boards and cards.",
        "Asana": "The Asana vendor source describes project organization or task management.",
    }
    for name, pattern in _WORKFLOW_EVIDENCE.items():
        match = next(
            (
                source
                for source in sources
                if _official_documentation(name, source)
                and any(
                    pattern.match(sentence) for sentence in _statements(source.excerpt)
                )
            ),
            None,
        )
        if match is None:
            claims.append(
                Claim(
                    kind="unknown",
                    text=f"No relevant {name} vendor excerpt supported task organization.",
                )
            )
        else:
            supporting_ids.append(match.id)
            claims.append(
                Claim(kind="observed", text=observations[name], source_ids=[match.id])
            )
    if len(supporting_ids) == len(_WORKFLOW_EVIDENCE):
        claims.append(
            Claim(
                kind="inference",
                text="Both vendor sources address task organization. The evidence supports comparing Trello's board-and-card description with Asana's project or task-management description, without establishing feature parity.",
                source_ids=supporting_ids,
            )
        )
    return claims


def _statements(excerpt: str) -> Iterator[str]:
    for line in excerpt.splitlines():
        if line.lstrip().startswith("#"):
            continue
        for candidate in re.split(r"(?<=[.!?])\s+", line):
            sentence = candidate.strip()
            if sentence and not sentence.rstrip("*_`\"'”’").endswith("?"):
                yield sentence


def _official_documentation(name: str, source: Source) -> bool:
    host = source.url.host
    if name == "Asana":
        return host in {"asana.com", "www.asana.com", "help.asana.com"}
    path = source.url.path or ""
    return host in {"trello.com", "www.trello.com"} or (
        host == "support.atlassian.com"
        and (path == "/trello" or path.startswith("/trello/"))
    )


def run_exa_smoke(*, transport: httpx.AsyncBaseTransport | None = None) -> Report:
    """Use fixed public input and one authorized read-only search."""
    registry = ToolRegistry(
        MCPTool(
            "exa",
            TOOL,
            True,
            {
                "numResults": 3,
                "type": "lite",
                "enableHighlights": True,
                "highlightsMaxCharacters": 600,
            },
            _decode,
        ),
        allowed_servers={"exa": lambda: _connect(transport)},
        search_seconds=SMOKE_SECONDS,
        max_sources=3,
        max_response_bytes=MAX_HTTP_BYTES,
    )
    return research(
        ResearchRequest(question=QUERY),
        simulated.lookup,
        simulated.compare,
        Limits(seconds=SMOKE_SECONDS, permissions=("web.search",)),
        cited=CitedResearch(registry.search, _compare, "live_public_search"),
    )


def main(
    argv: Sequence[str] | None = None,
    *,
    transport: httpx.AsyncBaseTransport | None = None,
) -> int:
    parser = argparse.ArgumentParser(
        description="Run one fixed live Trello and Asana comparison using Exa MCP.",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--confirm-live",
        action="store_true",
        required=True,
        help="Authorize the fixed public query to be sent once to the anonymous Exa MCP endpoint.",
    )
    parser.parse_args(argv)
    report = run_exa_smoke(transport=transport)
    print(write_report(report))
    return {"completed": 0, "failed": 1, "incomplete": 3}[report.status]
