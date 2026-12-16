"""Testes de relatórios, neutralização de fórmulas e figuras."""

import csv
import io
import json
from pathlib import Path

from intelligent_scheduler.metrics import Goal, compare_policies, recommend
from intelligent_scheduler.models import Job, Workload, parse_workload
from intelligent_scheduler.report import (
    comparison_csv,
    schedule_csv,
    summary_json,
)
from intelligent_scheduler.visualization import (
    comparison_figure,
    timeline_figure,
)

DATA = Path(__file__).resolve().parents[1] / "data"


def test_export_summary_and_comparison() -> None:
    workload = parse_workload((DATA / "sample_jobs.json").read_bytes())
    results = compare_policies(workload, 2)
    summary = json.loads(
        summary_json(workload, results, recommend(results, Goal.SLA))
    )
    assert summary["recommendation"]["policy"] == "EDD"
    rows = list(csv.DictReader(io.StringIO(comparison_csv(results))))
    assert len(rows) == 5
    assert all(row["job_count"] == "12" for row in rows)


def test_csv_formula_neutralization() -> None:
    workload = Workload("Teste", (Job("a", "=SUM(1)", 0, 3),))
    result = compare_policies(workload, 1)[0]
    row = next(csv.DictReader(io.StringIO(schedule_csv(result))))
    assert row["name"] == "'=SUM(1)"
    assert row["deadline_status"] == "no_deadline"


def test_figures_contain_all_jobs_and_policies() -> None:
    workload = parse_workload((DATA / "sample_jobs.json").read_bytes())
    results = compare_policies(workload, 2)
    timeline = timeline_figure(results[0])
    assert sum(len(trace.x) for trace in timeline.data) == 12
    comparison = comparison_figure(results)
    assert all(len(trace.x) == 5 for trace in comparison.data)
    assert timeline.to_json()
    assert comparison.to_json()
