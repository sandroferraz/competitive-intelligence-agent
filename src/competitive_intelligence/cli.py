from pathlib import Path

import typer
from pydantic import ValidationError

from . import simulated
from .research import ResearchRequest, research

app = typer.Typer(pretty_exceptions_enable=False)


@app.command()
def run(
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
        typer.echo("Live mode disabled pending model and budget approval.", err=True)
        raise typer.Exit(1)
    report = research(request, simulated.lookup, simulated.compare)
    folder = Path("artifacts") / report.execution_id
    folder.mkdir(parents=True)
    (folder / "report.json").write_text(
        report.model_dump_json(indent=2), encoding="utf-8"
    )
    (folder / "report.md").write_text(
        f"# {report.execution_id} ({report.status})\n\n"
        f"Reason: {report.reason or 'none'}\n\n"
        f"## Comparison\n{report.comparison}\n\n"
        f"## Evidence\n{report.evidence}\n\n"
        f"Estimated USD: {report.estimated_usd}\n",
        encoding="utf-8",
    )
    typer.echo(folder)
    raise typer.Exit({"completed": 0, "failed": 1, "incomplete": 3}[report.status])
