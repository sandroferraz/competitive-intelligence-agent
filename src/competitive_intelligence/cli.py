import re
from html import escape
from pathlib import Path
from typing import cast

import typer
from pydantic import ValidationError

from . import simulated
from .research import (
    CitedResearch,
    Limits,
    Report,
    ResearchRequest,
    SourceLookup,
    research,
)

app = typer.Typer(pretty_exceptions_enable=False)


@app.command()
def run(
    ctx: typer.Context,
    question: str,
    live: bool = False,
    competitor: list[str] | None = None,
    region: str | None = None,
    language: str = "en",
    depth: str = "basic",
):
    try:
        request = ResearchRequest.model_validate(
            {
                "question": question,
                "competitors": competitor or [],
                "region": region,
                "language": language,
                "depth": depth,
            }
        )
    except ValidationError as error:
        field = error.errors()[0]["loc"][0]
        raise typer.BadParameter(f"Invalid {field}") from None
    if live:
        typer.echo("Live mode disabled pending manual authorization.", err=True)
        raise typer.Exit(1)
    source_lookup = cast(SourceLookup | None, ctx.obj)
    cited = (
        CitedResearch(source_lookup, simulated.compare_cited) if source_lookup else None
    )
    limits = Limits(permissions=("web.search",)) if cited else Limits()
    report = research(request, simulated.lookup, simulated.compare, limits, cited=cited)
    typer.echo(write_report(report))
    raise typer.Exit({"completed": 0, "failed": 1, "incomplete": 3}[report.status])


def write_report(report: Report, root: Path = Path("artifacts")) -> Path:
    folder = root / report.execution_id
    folder.mkdir(parents=True)
    legacy_exclusions = (
        {"source_origin", "sources", "claims"} if report.source_origin is None else None
    )
    (folder / "report.json").write_text(
        report.model_dump_json(indent=2, exclude=legacy_exclusions), encoding="utf-8"
    )
    (folder / "report.md").write_text(markdown(report), encoding="utf-8")
    return folder


def markdown(report: Report) -> str:
    output = (
        f"# {report.execution_id} ({report.status})\n\n"
        f"Reason: {report.reason or 'none'}\n\n"
        f"## Comparison\n{report.comparison}\n\n"
    )
    if report.source_origin == "fixture":
        output += "Fixture-backed MCP evidence.\n\n"
    elif report.source_origin == "live_public_search":
        output += "Live public MCP search.\n\n"
    if report.claims:
        for claim in report.claims:
            citations = " ".join(f"[{source_id}]" for source_id in claim.source_ids)
            output += f"- {'observed in source' if claim.kind == 'observed' else claim.kind}: {_text(claim.text)} {citations}\n"
        output += "\n"
    if report.sources:
        output += "## Evidence\n"
        for source in report.sources:
            output += (
                f"- [{source.id}] {_text(source.title)} <{source.url}> "
                f"({source.retrieved_on}): {_text(source.excerpt)}\n"
            )
        output += "\n"
    else:
        output += f"## Evidence\n{report.evidence}\n\n"
    return output + f"Estimated USD: {report.estimated_usd}\n"


def _text(value: str) -> str:
    single_line = " ".join(value.split())
    return re.sub(
        r"([\\`*_{}\[\]()#+.!|~-])", r"\\\1", escape(single_line, quote=False)
    )
