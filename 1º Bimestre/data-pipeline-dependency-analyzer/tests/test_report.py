"""Testes de exportação, ciclo e visualização."""

import csv
import io
import json
from pathlib import Path

from pipeline_analyzer.analysis import (
    analyze_impact,
    build_graph,
    critical_path,
)
from pipeline_analyzer.models import parse_pipeline
from pipeline_analyzer.report import build_report, impact_csv, report_json
from pipeline_analyzer.visualization import graph_figure

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def test_json_report_and_csv() -> None:
    graph = build_graph(
        parse_pipeline((DATA_DIR / "sample_pipeline.json").read_bytes())
    )
    report = json.loads(report_json(build_report(graph, "dim_customers")))
    assert report["status"] == "valid_dag"
    assert report["impact_percent"] == 41.67
    csv_data = impact_csv(graph, "dim_customers")
    rows = list(csv.DictReader(io.StringIO(csv_data)))
    assert len(rows) == 12
    assert sum(row["relation"] == "downstream" for row in rows) == 5
    assert (
        next(
            row["recovery_batch"]
            for row in rows
            if row["task_id"] == "dim_customers"
        )
        == "1"
    )


def test_invalid_cycle_report() -> None:
    graph = build_graph(
        parse_pipeline((DATA_DIR / "cyclic_pipeline.json").read_bytes())
    )
    report = build_report(graph, "task_a")
    assert report["status"] == "invalid_cycle"
    assert "impact" not in report


def test_csv_formula_neutralization() -> None:
    graph = build_graph(
        parse_pipeline(
            b'{"pipeline":"p","tasks":[{"id":"a","name":"=SUM(1)",'
            b'"owner":"@formula","duration_minutes":1,"dependencies":[]}]}'
        )
    )
    row = next(csv.DictReader(io.StringIO(impact_csv(graph, "a"))))
    assert row["name"] == "'=SUM(1)"
    assert row["owner"] == "'@formula"


def test_graph_visualization_contains_every_node_and_edge() -> None:
    graph = build_graph(
        parse_pipeline((DATA_DIR / "sample_pipeline.json").read_bytes())
    )
    impact = analyze_impact(graph, "dim_customers")
    figure = graph_figure(graph, impact, critical_path(graph))
    node_count = sum(len(trace.x) for trace in figure.data)
    assert node_count == graph.number_of_nodes()
    assert len(figure.layout.annotations) == graph.number_of_edges()
    assert figure.to_json()
