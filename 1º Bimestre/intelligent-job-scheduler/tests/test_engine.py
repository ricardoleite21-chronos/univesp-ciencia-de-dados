"""Testes de escalonamento e invariantes temporais."""

import itertools
from pathlib import Path

import pytest

from intelligent_scheduler.engine import Policy, simulate
from intelligent_scheduler.models import (
    Job,
    Workload,
    WorkloadError,
    parse_workload,
)

DATA = Path(__file__).resolve().parents[1] / "data"

WORKLOAD = Workload(
    "Teste",
    (
        Job("a", "Longa", 0, 10, 3, 15),
        Job("b", "Curta", 0, 2, 2, 20),
        Job("c", "Média", 0, 5, 1, 7),
    ),
)


@pytest.mark.parametrize(
    ("policy", "expected"),
    [
        (Policy.FCFS, ("a", "b", "c")),
        (Policy.SPT, ("b", "c", "a")),
        (Policy.PRIORITY, ("c", "b", "a")),
        (Policy.EDD, ("c", "a", "b")),
        (Policy.LPT, ("a", "c", "b")),
    ],
)
def test_known_policy_orders(
    policy: Policy, expected: tuple[str, ...]
) -> None:
    schedule = simulate(WORKLOAD, 1, policy)
    assert tuple(item.job.job_id for item in schedule) == expected


def test_non_preemption_and_simultaneous_arrival() -> None:
    workload = Workload(
        "Teste",
        (
            Job("a", "Longa", 0, 10),
            Job("b", "Espera", 1, 3),
            Job("c", "Nova", 10, 1),
        ),
    )
    schedule = simulate(workload, 1, Policy.SPT)
    assert [(item.job.job_id, item.start_minute) for item in schedule] == [
        ("a", 0),
        ("c", 10),
        ("b", 11),
    ]


def test_deterministic_ties_independent_of_input_order() -> None:
    workload = Workload(
        "Empate",
        tuple(Job(key, key, 0, 3) for key in ("c", "a", "b")),
    )
    reversed_workload = Workload(workload.name, workload.jobs[::-1])
    first = simulate(workload, 2, Policy.SPT)
    assert first == simulate(reversed_workload, 2, Policy.SPT)
    assert [(item.job.job_id, item.worker) for item in first] == [
        ("a", 1),
        ("b", 2),
        ("c", 1),
    ]


@pytest.mark.parametrize("workers", [1, 2, 4, 16])
@pytest.mark.parametrize("policy", list(Policy))
def test_no_overlap_and_complete_schedule(
    workers: int, policy: Policy
) -> None:
    workload = parse_workload((DATA / "sample_jobs.json").read_bytes())
    schedule = simulate(workload, workers, policy)
    assert len(schedule) == len(workload.jobs)
    assert {item.job.job_id for item in schedule} == {
        job.job_id for job in workload.jobs
    }
    for item in schedule:
        assert item.start_minute >= item.job.arrival_minute
        assert item.end_minute - item.start_minute == item.job.duration_minutes
        assert 1 <= item.worker <= workers

    for first, second in itertools.combinations(schedule, 2):
        if first.worker == second.worker:
            assert (
                first.end_minute <= second.start_minute
                or second.end_minute <= first.start_minute
            )


@pytest.mark.parametrize("workers", [0, -1, 33, True, 1.5])
def test_invalid_workers(workers: int) -> None:
    with pytest.raises(WorkloadError):
        simulate(WORKLOAD, workers, Policy.FCFS)
