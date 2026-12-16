"""Construção de relatórios JSON e CSV para análise offline."""

import csv
import io
import json
from dataclasses import asdict

import networkx as nx

from .analysis import (
    analyze_impact,
    critical_path,
    execution_batches,
    find_cycle,
)


def build_report(graph: nx.DiGraph, selected: str) -> dict:
    """Consolide resultados ou retorne um diagnóstico de ciclo."""
    result = {
        "pipeline": graph.graph.get("name", ""),
        "task_count": graph.number_of_nodes(),
        "dependency_count": graph.number_of_edges(),
        "selected": selected,
        "cycle": find_cycle(graph),
    }
    if result["cycle"]:
        result["status"] = "invalid_cycle"
        return result

    impact = analyze_impact(graph, selected)
    result.update(
        status="valid_dag",
        impact=asdict(impact),
        impact_percent=round(
            100 * len(impact.downstream) / graph.number_of_nodes(),
            2,
        ),
        critical_path=asdict(critical_path(graph)),
        execution_batches=execution_batches(graph),
    )
    return result


def report_json(report: dict) -> str:
    """Serializar um relatório em formato legível e portável."""
    return json.dumps(report, ensure_ascii=False, indent=2) + "\n"


def _safe_cell(value: str) -> str:
    """Neutralize fórmulas de planilha em campos textuais exportados."""
    if value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def impact_csv(graph: nx.DiGraph, selected: str) -> str:
    """Exporte a classificação de todas as tarefas do DAG."""
    impact = analyze_impact(graph, selected)
    downstream = set(impact.downstream)
    upstream = set(impact.upstream)
    recovery_batch = {
        task: index
        for index, batch in enumerate(impact.recovery_batches, start=1)
        for task in batch
    }

    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(
        (
            "task_id",
            "name",
            "owner",
            "duration_minutes",
            "relation",
            "recovery_batch",
        )
    )
    for task_id, attributes in sorted(graph.nodes(data=True)):
        if task_id == selected:
            relation = "selected"
        elif task_id in downstream:
            relation = "downstream"
        elif task_id in upstream:
            relation = "upstream"
        else:
            relation = "unrelated"

        writer.writerow(
            (
                task_id,
                _safe_cell(attributes["name"]),
                _safe_cell(attributes["owner"]),
                attributes["duration_minutes"],
                relation,
                recovery_batch.get(task_id, ""),
            )
        )
    return output.getvalue()
