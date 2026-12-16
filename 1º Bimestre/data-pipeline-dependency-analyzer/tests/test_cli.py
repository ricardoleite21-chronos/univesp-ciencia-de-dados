"""Testes de execução da interface de linha de comando."""

import json
import subprocess
import sys
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def test_cli_exports_valid_reports(tmp_path: Path) -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pipeline_analyzer",
            str(DATA_DIR / "sample_pipeline.json"),
            "--task",
            "dim_customers",
            "--output",
            str(tmp_path),
        ],
        capture_output=True,
        check=False,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "impact.csv").is_file()
    report = json.loads((tmp_path / "analysis.json").read_text("utf-8"))
    assert report["critical_path"]["duration_minutes"] == 87


def test_cli_reports_cycles_without_recovery(tmp_path: Path) -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pipeline_analyzer",
            str(DATA_DIR / "cyclic_pipeline.json"),
            "--task",
            "task_a",
            "--output",
            str(tmp_path),
        ],
        capture_output=True,
        check=False,
        text=True,
    )
    assert result.returncode == 2
    assert (tmp_path / "cycle_diagnostic.json").is_file()
    assert not (tmp_path / "impact.csv").exists()
