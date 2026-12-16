"""Testes do contrato de entrada em JSON."""

import json

import pytest

from intelligent_scheduler.models import (
    MAX_BYTES,
    WorkloadError,
    parse_workload,
)


def job(job_id: str = "job_a") -> dict:
    """Crie uma tarefa mínima válida para testes."""
    return {
        "id": job_id,
        "name": "Job de exemplo",
        "arrival_minute": 0,
        "duration_minutes": 5,
    }


def encode(jobs: list[dict]) -> bytes:
    """Converta uma lista de tarefas para JSON."""
    return json.dumps({"workload": "Teste", "jobs": jobs}).encode()


def test_defaults() -> None:
    result = parse_workload(encode([job()]))
    assert result.jobs[0].priority == 3
    assert result.jobs[0].deadline_minute is None


@pytest.mark.parametrize(
    "payload",
    [b"{}", b"invalid", b"[]", b"\xff", b" " * (MAX_BYTES + 1)],
)
def test_invalid_payload(payload: bytes) -> None:
    with pytest.raises(WorkloadError):
        parse_workload(payload)


@pytest.mark.parametrize(
    "jobs",
    [
        [],
        [job(), job()],
        [job("-invalid")],
        [job() | {"duration_minutes": 0}],
        [job() | {"duration_minutes": 1.5}],
        [job() | {"duration_minutes": True}],
        [job() | {"arrival_minute": -1}],
        [job() | {"priority": 0}],
        [job() | {"priority": 6}],
        [job() | {"arrival_minute": 10, "deadline_minute": 9}],
        [job() | {"name": ""}],
    ],
)
def test_invalid_job_metadata(jobs: list[dict]) -> None:
    with pytest.raises(WorkloadError):
        parse_workload(encode(jobs))


def test_direct_model_validation() -> None:
    from intelligent_scheduler.models import Job, Workload

    with pytest.raises(WorkloadError):
        Job("a", "a", 0, -5)
    with pytest.raises(WorkloadError):
        Workload("vazia", ())
