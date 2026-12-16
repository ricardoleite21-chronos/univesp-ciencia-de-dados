"""Teste da exportação via linha de comando."""

import json
import subprocess
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def test_cli_exports_all_policies(tmp_path: Path) -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "intelligent_scheduler",
            str(DATA / "sample_jobs.json"),
            "--workers",
            "2",
            "--goal",
            "sla",
            "--output",
            str(tmp_path),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    summary = json.loads((tmp_path / "summary.json").read_text("utf-8"))
    assert summary["recommendation"]["policy"] == "EDD"
    assert len(list(tmp_path.glob("schedule_*.csv"))) == 5
    assert (tmp_path / "comparison.csv").is_file()
