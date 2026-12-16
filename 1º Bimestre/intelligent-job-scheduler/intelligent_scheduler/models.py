"""Modelos imutáveis e validação da carga de trabalho."""

import json
import re
from dataclasses import dataclass

MAX_JOBS = 250
MAX_BYTES = 1_000_000
MAX_WORKERS = 32
JOB_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,47}")


class WorkloadError(ValueError):
    """Indique uma carga de trabalho inválida."""


@dataclass(frozen=True)
class Job:
    """Uma tarefa não preemptiva, com tempos em minutos."""

    job_id: str
    name: str
    arrival_minute: int
    duration_minutes: int
    priority: int = 3
    deadline_minute: int | None = None

    def __post_init__(self) -> None:
        """Valide também as tarefas criadas diretamente em Python."""
        if not isinstance(self.job_id, str) or not JOB_ID.fullmatch(
            self.job_id
        ):
            raise WorkloadError("Identificador de tarefa inválido.")
        _text(self.name, f"{self.job_id}.name")
        _integer(self.arrival_minute, "arrival_minute", 0, 100_000)
        _integer(self.duration_minutes, "duration_minutes", 1, 10_080)
        _integer(self.priority, "priority", 1, 5)
        if self.deadline_minute is not None:
            _integer(
                self.deadline_minute,
                "deadline_minute",
                self.arrival_minute,
                1_000_000,
            )


@dataclass(frozen=True)
class Workload:
    """Nome e conjunto de tarefas de uma carga de trabalho."""

    name: str
    jobs: tuple[Job, ...]

    def __post_init__(self) -> None:
        """Garanta uma carga não vazia e identificadores únicos."""
        _text(self.name, "workload")
        if (
            not isinstance(self.jobs, tuple)
            or not 1 <= len(self.jobs) <= MAX_JOBS
        ):
            raise WorkloadError(f"Informe entre 1 e {MAX_JOBS} tarefas.")
        if not all(isinstance(job, Job) for job in self.jobs):
            raise WorkloadError("A carga deve conter objetos Job.")
        if len({job.job_id for job in self.jobs}) != len(self.jobs):
            raise WorkloadError("Identificadores de tarefas duplicados.")


@dataclass(frozen=True)
class ScheduledJob:
    """Execução simulada, com worker e instantes de início e término."""

    job: Job
    worker: int
    start_minute: int
    end_minute: int

    @property
    def waiting_minutes(self) -> int:
        """Retorne o tempo entre chegada e início."""
        return self.start_minute - self.job.arrival_minute

    @property
    def turnaround_minutes(self) -> int:
        """Retorne o tempo entre chegada e conclusão."""
        return self.end_minute - self.job.arrival_minute

    @property
    def tardiness_minutes(self) -> int | None:
        """Retorne o atraso positivo; None indica ausência de prazo."""
        if self.job.deadline_minute is None:
            return None
        return max(0, self.end_minute - self.job.deadline_minute)


def _text(value: object, field: str) -> str:
    """Valide um nome não vazio com até 120 caracteres."""
    if not isinstance(value, str) or not value.strip():
        raise WorkloadError(f"{field}: informe um texto não vazio.")
    if len(value.strip()) > 120 or any(ord(char) < 32 for char in value):
        raise WorkloadError(f"{field}: texto fora dos limites aceitos.")
    return value.strip()


def _integer(value: object, field: str, low: int, high: int) -> int:
    """Valide inteiros e exclua explicitamente valores booleanos."""
    if type(value) is not int or not low <= value <= high:
        raise WorkloadError(f"{field}: inteiro entre {low} e {high}.")
    return value


def _parse_job(raw: object, index: int) -> Job:
    """Valide os campos individuais de uma tarefa."""
    if not isinstance(raw, dict):
        raise WorkloadError(f"jobs[{index}]: esperado objeto JSON.")

    job_id = raw.get("id")
    if not isinstance(job_id, str) or not JOB_ID.fullmatch(job_id):
        raise WorkloadError(f"jobs[{index}].id: identificador inválido.")

    return Job(
        job_id=job_id,
        name=_text(raw.get("name"), f"{job_id}.name"),
        arrival_minute=raw.get("arrival_minute"),
        duration_minutes=raw.get("duration_minutes"),
        priority=raw.get("priority", 3),
        deadline_minute=raw.get("deadline_minute"),
    )


def parse_workload(payload: bytes) -> Workload:
    """Converta JSON UTF-8 em uma carga de trabalho validada."""
    if len(payload) > MAX_BYTES:
        raise WorkloadError("Arquivo excede o limite de 1 MB.")

    try:
        raw = json.loads(payload.decode("utf-8-sig"))
    except (ValueError, RecursionError) as exc:
        raise WorkloadError("JSON inválido ou codificação incorreta.") from exc

    if not isinstance(raw, dict):
        raise WorkloadError("O JSON deve conter um objeto na raiz.")

    name = _text(raw.get("workload"), "workload")
    raw_jobs = raw.get("jobs")
    if not isinstance(raw_jobs, list) or not 1 <= len(raw_jobs) <= MAX_JOBS:
        raise WorkloadError(f"Informe entre 1 e {MAX_JOBS} tarefas.")

    jobs = tuple(_parse_job(item, i) for i, item in enumerate(raw_jobs))
    return Workload(name, jobs)
