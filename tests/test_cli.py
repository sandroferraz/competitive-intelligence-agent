import json
import sys
from pathlib import Path
from subprocess import run


def cli(folder: Path, *args: str):
    return run(
        [Path(sys.executable).with_name("cia"), *args],
        check=False,
        cwd=folder,
        capture_output=True,
        text=True,
    )


def test_offline_comparison(tmp_path):
    result = cli(tmp_path, "Compare Trello and Asana")
    assert result.returncode == 0, result.stderr
    folder = tmp_path / result.stdout.strip()
    data = json.loads((folder / "report.json").read_text())
    md = (folder / "report.md").read_text()
    assert folder.parent == tmp_path / "artifacts"
    assert folder.name == data["execution_id"]
    assert data["status"] == "completed"
    assert {"source_origin", "sources", "claims"}.isdisjoint(data)
    assert data["estimated_usd"] == 0
    for value in (
        folder.name,
        "completed",
        "Trello",
        "Asana",
        data["evidence"],
        data["comparison"],
    ):
        assert value and value in md


def test_parameters(tmp_path):
    result = cli(
        tmp_path,
        "Compare",
        "--competitor",
        "Trello",
        "--competitor",
        "Asana",
        "--region",
        "US",
        "--language",
        "en",
        "--depth",
        "basic",
    )
    assert result.returncode == 0
    data = json.loads((tmp_path / result.stdout.strip() / "report.json").read_text())
    assert data["request"] == {
        "question": "Compare",
        "competitors": ["Trello", "Asana"],
        "region": "US",
        "language": "en",
        "depth": "basic",
    }


def test_invalid(tmp_path):
    for args in [
        (" ",),
        ("Compare", "--depth", "unknown"),
        ("Compare", "--competitor", " "),
    ]:
        result = cli(tmp_path, *args)
        assert result.returncode == 2 and "Invalid" in result.stderr
        assert not (tmp_path / "artifacts").exists()


def test_live_disabled(tmp_path):
    result = cli(tmp_path, "Compare", "--live")
    assert result.returncode == 1 and "manual authorization" in result.stderr
    assert not (tmp_path / "artifacts").exists()


def test_fixture_coverage(tmp_path):
    result = cli(tmp_path, "Compare", "--competitor", "Trello", "--competitor", "Asana")
    report = (tmp_path / result.stdout.strip() / "report.md").read_text()
    assert "Trello" in report and "ClickUp" not in report
    missing = cli(tmp_path, "Compare", "--competitor", "Unknown")
    assert missing.returncode == 3
    assert "incomplete" in (tmp_path / missing.stdout.strip() / "report.md").read_text()


def test_partial(tmp_path):
    for question in (
        "Compare Trello and Jira",
        "Trello vs superAsana",
        "Trello vs Trello",
    ):
        assert cli(tmp_path, question).returncode == 3
    result = cli(tmp_path, "Asana vs Trello")
    data = json.loads((tmp_path / result.stdout.strip() / "report.json").read_text())
    assert data["evidence"] not in data["comparison"]


def test_reason(tmp_path):
    result = cli(tmp_path, "Compare Jira and Trello")
    folder = tmp_path / result.stdout.strip()
    assert (
        json.loads((folder / "report.json").read_text())["reason"] == "missing_evidence"
    )
    assert "missing_evidence" in (folder / "report.md").read_text()
