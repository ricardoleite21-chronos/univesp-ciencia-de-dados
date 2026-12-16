"""Testes de métricas, prazos e recomendação por objetivo."""

from pathlib import Path

import pytest

from intelligent_scheduler.engine import Policy, simulate
from intelligent_scheduler.metrics import (
    Goal,
    calculate_metrics,
    compare_policies,
    recommend,
)
from intelligent_scheduler.models import Job, Workload, parse_workload

DATA = Path(__file__).resolve().parents[1] / "data"


def test_wait_turnaround_and_deadlines() -> None:
    workload = Workload(
        "Teste",
        (
            Job("a", "a", 5, 5, deadline_minute=10),
            Job("b", "b", 5, 5, deadline_minute=12),
            Job("c", "c", 20, 5),
        ),
    )
    metrics = calculate_metrics(simulate(workload, 1, Policy.FCFS), 1)
    assert metrics.makespan_minutes == 20
    assert metrics.mean_wait_minutes == pytest.approx(5 / 3)
    assert metrics.max_wait_minutes == 5
    assert metrics.mean_turnaround_minutes == pytest.approx(20 / 3)
    assert metrics.utilization_pct == 75
    assert metrics.jobs_with_deadline == 2
    assert metrics.missed_deadlines == 1
    assert metrics.sla_pct == 50
    assert metrics.mean_tardiness_minutes == 1.5


@pytest.mark.parametrize(
    ("goal", "expected"),
    [
        (Goal.SLA, Policy.EDD),
        (Goal.WAITING, Policy.SPT),
        (Goal.FAIRNESS, Policy.SPT),
        (Goal.MAKESPAN, Policy.LPT),
    ],
)
def test_recommendation_by_objective(goal: Goal, expected: Policy) -> None:
    workload = parse_workload((DATA / "sample_jobs.json").read_bytes())
    results = compare_policies(workload, 2)
    assert recommend(results, goal).policy == expected


def test_no_sla_fallback() -> None:
    workload = parse_workload((DATA / "batch_jobs.json").read_bytes())
    results = compare_policies(workload, 1)
    assert all(result.metrics.sla_pct is None for result in results)
    recommendation = recommend(results, Goal.SLA)
    assert recommendation.effective_goal == Goal.WAITING
    assert recommendation.policy == Policy.SPT
