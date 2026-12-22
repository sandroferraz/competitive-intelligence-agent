import asyncio
import json
import sys
from pathlib import Path
from subprocess import run

import httpx
import pytest

from competitive_intelligence.cli import markdown, write_report

URL = "https://mcp.exa.ai/mcp?tools=web_search_advanced_exa"
TOOL = "web_search_advanced_exa"
SOURCES = [
    {
        "url": "https://trello.com/guide",
        "title": "Trello guide",
        "highlights": ["Use boards and cards."],
    },
    {
        "url": "https://asana.com/guide",
        "title": "Asana guide",
        "highlights": ["Organize work into projects."],
    },
]


def peer(method, result):
    if method == "initialize":
        return {
            "protocolVersion": "2025-03-26",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "fixture", "version": "1"},
        }
    if method == "tools/list":
        return {
            "tools": [
                {
                    "name": TOOL,
                    "inputSchema": {"type": "object"},
                    "annotations": {"readOnlyHint": True},
                }
            ]
        }
    return {"content": [{"type": "text", "text": json.dumps({"results": result})}]}


@pytest.mark.parametrize("streamed", [False, True])
def test_smoke_makes_one_anonymous_bounded_search_and_attributes_sources(
    tmp_path, streamed
):
    from competitive_intelligence.exa import run_exa_smoke

    methods = []

    def handle(request):
        assert str(request.url) == URL
        assert request.method == "POST"
        assert request.headers["accept-encoding"] == "identity"
        assert (
            "authorization" not in request.headers and "cookie" not in request.headers
        )
        body = json.loads(request.content)
        method = body["method"]
        methods.append(method)
        if method == "notifications/initialized":
            return httpx.Response(202)
        if method == "tools/call":
            assert body["params"]["name"] == TOOL
            args = body["params"]["arguments"]
            assert args == {
                "query": "Compare Trello and Asana workflows using official Trello and Asana product documentation.",
                "numResults": 3,
                "type": "lite",
                "enableHighlights": True,
                "highlightsMaxCharacters": 600,
            }
        sources = (
            SOURCES
            if not streamed
            else [
                {
                    **SOURCES[0],
                    "url": "https://support.atlassian.com/trello/docs/guide",
                },
                {**SOURCES[1], "url": "https://help.asana.com/guide"},
            ]
        )
        payload = {"jsonrpc": "2.0", "id": body["id"], "result": peer(method, sources)}
        if streamed:
            return httpx.Response(
                200,
                headers={"Content-Type": "text/event-stream"},
                content=f"event: message\ndata: {json.dumps(payload)}\n\n",
            )
        return httpx.Response(200, json=payload)

    report = run_exa_smoke(transport=httpx.MockTransport(handle))
    assert sorted(methods) == sorted(
        ["initialize", "notifications/initialized", "tools/list", "tools/call"]
    )
    assert report.status == "completed"
    assert report.source_origin == "live_public_search"
    assert "Live public MCP search" in markdown(report)
    assert {claim.kind for claim in report.claims} == {"observed", "inference"}
    finding = next(claim for claim in report.claims if claim.kind == "inference")
    assert finding.source_ids == ["S1", "S2"]
    assert "task organization" in finding.text
    for source in report.sources:
        assert markdown(report).count(source.excerpt.rstrip(".")) == 1
    assert all(claim.source_ids for claim in report.claims)
    assert "S1" in markdown(report) and "S2" in markdown(report)
    folder = write_report(report, tmp_path)
    artifact = json.loads((folder / "report.json").read_text())
    assert artifact["source_origin"] == "live_public_search"
    assert artifact["request"]["question"] == report.request.question
    assert (folder / "report.md").read_text() == markdown(report)


@pytest.mark.parametrize("mode", ["redirect", "compressed", "oversized"])
def test_smoke_rejects_bad_transport_before_retry_or_decode(mode):
    from competitive_intelligence.exa import run_exa_smoke

    calls = []

    class Oversized(httpx.AsyncByteStream):
        async def __aiter__(self):
            yield b"x" * (128 * 1024 + 1)
            pytest.fail("must stop consuming when byte budget is exhausted")

    def handle(request):
        calls.append(str(request.url))
        if mode == "redirect":
            return httpx.Response(307, headers={"Location": URL + "&retry=true"})
        if mode == "compressed":
            return httpx.Response(
                200, headers={"Content-Encoding": "gzip"}, stream=Oversized()
            )
        return httpx.Response(
            200, headers={"Content-Type": "application/json"}, stream=Oversized()
        )

    report = run_exa_smoke(transport=httpx.MockTransport(handle))
    assert calls == [URL]
    assert report.status != "completed"
    assert report.reason == (
        "response_limit" if mode == "oversized" else "tool_failure"
    )


@pytest.mark.parametrize(
    ("result_text", "expected_reason"),
    [
        ('{"results": "secret payload"}', "tool_failure"),
        (
            "No search results found. Please try a different query or adjust your filters.",
            "missing_evidence",
        ),
        (
            json.dumps(
                {
                    "results": [
                        SOURCES[0],
                        {**SOURCES[1], "url": "https://unrelated.example/asana"},
                    ]
                }
            ),
            "insufficient_evidence",
        ),
        (
            json.dumps(
                {
                    "results": [
                        {
                            **SOURCES[0],
                            "url": "https://support.atlassian.com/trello-enterprise/guide",
                        },
                        SOURCES[1],
                    ]
                }
            ),
            "insufficient_evidence",
        ),
    ],
)
def test_smoke_reports_empty_malformed_or_unmatched_sources(
    result_text, expected_reason
):
    from competitive_intelligence.exa import run_exa_smoke

    def handle(request):
        body = json.loads(request.content)
        method = body["method"]
        if method == "notifications/initialized":
            return httpx.Response(202)
        if method == "tools/call":
            result = {"content": [{"type": "text", "text": result_text}]}
        else:
            result = peer(method, [])
        return httpx.Response(
            200, json={"jsonrpc": "2.0", "id": body["id"], "result": result}
        )

    report = run_exa_smoke(transport=httpx.MockTransport(handle))
    assert report.reason == expected_reason
    assert report.status != "completed"
    assert "secret payload" not in report.model_dump_json()
    if expected_reason != "tool_failure":
        assert any(claim.kind == "unknown" for claim in report.claims)


def test_transport_limit_is_shared_across_rpc_responses():
    from competitive_intelligence.exa import run_exa_smoke

    calls = []

    class Padded(httpx.AsyncByteStream):
        def __init__(self, value: bytes):
            self.value = value

        async def __aiter__(self):
            yield self.value
            yield b" " * (70 * 1024)

    def handle(request):
        assert request.method == "POST"
        body = json.loads(request.content)
        method = body["method"]
        calls.append(method)
        if method == "notifications/initialized":
            return httpx.Response(202)
        assert method != "tools/call"
        payload = json.dumps(
            {"jsonrpc": "2.0", "id": body["id"], "result": peer(method, [])}
        ).encode()
        return httpx.Response(
            200,
            headers={
                "Content-Type": "application/json",
                "Mcp-Session-Id": "fixture-session",
            },
            stream=Padded(payload),
        )

    report = run_exa_smoke(transport=httpx.MockTransport(handle))
    assert report.reason == "response_limit"
    assert calls.count("initialize") == 1
    assert calls.count("tools/list") == 1


def test_origin_api_key_does_not_reach_transport():
    from competitive_intelligence.exa import _HTTPBudget

    async def request_with_key():
        budget = _HTTPBudget()
        transport = httpx.MockTransport(
            lambda _: pytest.fail("must not send credentials")
        )
        async with httpx.AsyncClient(
            transport=transport, event_hooks={"request": [budget.request]}
        ) as client:
            with pytest.raises(RuntimeError, match="credentials are forbidden"):
                await client.post(
                    URL, json={"method": "initialize"}, headers={"X-API-Key": "test"}
                )

    asyncio.run(request_with_key())


def test_off_topic_vendor_pages_do_not_complete_the_comparison():
    from competitive_intelligence.exa import run_exa_smoke

    sources = [
        {
            "url": "https://trello.com/privacy",
            "title": "Trello Privacy Policy",
            "highlights": [
                "Our privacy policy describes how Trello uses cookies and collects personal information."
            ],
        },
        {
            "url": "https://asana.com/terms",
            "title": "Asana Terms",
            "highlights": ["The Asana terms set out your contract with us."],
        },
    ]

    report = run_exa_smoke(transport=fixture_transport(sources))
    assert report.status == "incomplete"
    assert report.reason == "insufficient_evidence"
    assert {claim.kind for claim in report.claims} == {"unknown"}


def fixture_transport(sources):
    def handle(request):
        body = json.loads(request.content)
        method = body["method"]
        if method == "notifications/initialized":
            return httpx.Response(202)
        return httpx.Response(
            200,
            json={"jsonrpc": "2.0", "id": body["id"], "result": peer(method, sources)},
        )

    return httpx.MockTransport(handle)


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        ((), 2),
        (("--help",), 0),
        (("--confirm-live", "private query"), 2),
        (("--confirm",), 2),
    ],
)
def test_smoke_script_is_installed_and_requires_explicit_fixed_opt_in(
    tmp_path, args, expected
):
    result = run(
        [str(Path(sys.executable).with_name("cia-mcp-smoke")), *args],
        check=False,
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert result.returncode == expected
    assert "--confirm-live" in result.stdout + result.stderr
    assert not (tmp_path / "artifacts").exists()


def test_explicit_smoke_command_writes_artifacts_with_offline_sdk_transport(
    tmp_path, monkeypatch, capsys
):
    from competitive_intelligence.exa import main

    monkeypatch.chdir(tmp_path)
    assert main(["--confirm-live"], transport=fixture_transport(SOURCES)) == 0
    report_file = Path(capsys.readouterr().out.strip()) / "report.json"
    report = json.loads(report_file.read_text())
    assert report["status"] == "completed"
    assert report["source_origin"] == "live_public_search"


@pytest.mark.parametrize(
    "excerpt",
    [
        "Asana supports task management? The vendor page asks whether this is true.",
        "## Headline about Asana. Asana supports task management.",
    ],
)
def test_smoke_does_not_treat_questions_or_headings_as_workflow_evidence(excerpt):
    from competitive_intelligence.exa import run_exa_smoke

    sources = [SOURCES[0], {**SOURCES[1], "highlights": [excerpt]}]
    report = run_exa_smoke(transport=fixture_transport(sources))
    assert report.status == "incomplete"
    assert report.reason == "insufficient_evidence"
    assert any(
        claim.kind == "unknown" and "Asana" in claim.text for claim in report.claims
    )
