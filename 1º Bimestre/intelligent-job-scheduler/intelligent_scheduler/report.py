"""Relatórios reproduzíveis de comparação e agendas de execução."""

import csv
import io
import json
from dataclasses import asdict

from .metrics import PolicyResult, Recommendation
from .models import Workload


def summary_json(
    workload: Workload,
    results: tuple[PolicyResult, ...],
    recommendation: Recommendation,
) -> str:
    """Serializar as métricas de cada política e a recomendação."""
    report = {
        "workload": workload.name,
        "recommendation": asdict(recommendation),
        "policies": [
            {"policy": result.policy, **asdict(result.metrics)}
            for result in results
        ],
    }
    return json.dumps(report, ensure_ascii=False, indent=2) + "\n"


def comparison_csv(results: tuple[PolicyResult, ...]) -> str:
    """Exportar indicadores de todas as políticas para CSV."""
    rows = [
        {"policy": result.policy, **asdict(result.metrics)}
        for result in results
    ]
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()


def _safe_cell(value: str) -> str:
    """Neutralizar fórmulas de planilhas em campos textuais."""
    if value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def schedule_csv(result: PolicyResult) -> str:
    """Exportar a agenda de uma única política, sem arredondamento."""
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(
        [
            "policy",
            "job_id",
            "name",
            "worker",
            "arrival_minute",
            "duration_minutes",
            "priority",
            "deadline_minute",
            "start_minute",
            "end_minute",
            "waiting_minutes",
            "turnaround_minutes",
            "tardiness_minutes",
            "deadline_status",
        ]
    )

    for item in result.schedule:
        job = item.job
        tardiness = item.tardiness_minutes
        if tardiness is None:
            status = "no_deadline"
        elif tardiness > 0:
            status = "missed"
        else:
            status = "met"

        writer.writerow(
            [
                result.policy,
                job.job_id,
                _safe_cell(job.name),
                item.worker,
                job.arrival_minute,
                job.duration_minutes,
                job.priority,
                job.deadline_minute,
                item.start_minute,
                item.end_minute,
                item.waiting_minutes,
                item.turnaround_minutes,
                tardiness,
                status,
            ]
        )
    return output.getvalue()
