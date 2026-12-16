"""Motor de escalonamento não preemptivo por eventos discretos."""

import heapq
import math
from collections.abc import Generator
from enum import StrEnum

import simpy

from .models import MAX_WORKERS, Job, ScheduledJob, Workload, WorkloadError


class Policy(StrEnum):
    """Heurísticas de ordenação da fila de tarefas disponíveis."""

    FCFS = "FCFS"
    SPT = "SPT"
    PRIORITY = "PRIORITY"
    EDD = "EDD"
    LPT = "LPT"


def _rank(job: Job, policy: Policy) -> tuple[float, int, str]:
    """Priorize a tarefa; desempate por chegada e identificador."""
    arrival = job.arrival_minute
    if policy == Policy.SPT:
        primary = job.duration_minutes
    elif policy == Policy.PRIORITY:
        primary = job.priority
    elif policy == Policy.EDD:
        primary = (
            job.deadline_minute
            if job.deadline_minute is not None
            else math.inf
        )
    elif policy == Policy.LPT:
        primary = -job.duration_minutes
    else:
        primary = arrival

    return primary, arrival, job.job_id


def _dispatch(
    env: simpy.Environment,
    workload: Workload,
    workers: int,
    policy: Policy,
    results: list[ScheduledJob],
) -> Generator[simpy.events.Timeout, None, None]:
    """Avance o relógio entre chegadas e conclusões de tarefas.

    A cada instante, primeiro libere workers e admita todas as novas
    chegadas; depois distribua tarefas da fila pela política escolhida.
    """
    arrivals = sorted(
        workload.jobs, key=lambda job: (job.arrival_minute, job.job_id)
    )
    next_arrival = 0
    ready: list[tuple[tuple[float, int, str], Job]] = []
    running: list[tuple[int, int]] = []
    available = list(range(1, workers + 1))
    heapq.heapify(available)

    while next_arrival < len(arrivals) or ready or running:
        now = int(env.now)

        # Conclusões simultâneas liberam todos os workers correspondentes.
        while running and running[0][0] <= now:
            _, worker = heapq.heappop(running)
            heapq.heappush(available, worker)

        # Todas as tarefas que chegam neste instante competem entre si.
        while (
            next_arrival < len(arrivals)
            and arrivals[next_arrival].arrival_minute <= now
        ):
            job = arrivals[next_arrival]
            heapq.heappush(ready, (_rank(job, policy), job))
            next_arrival += 1

        while available and ready:
            worker = heapq.heappop(available)
            _, job = heapq.heappop(ready)
            end = now + job.duration_minutes
            results.append(ScheduledJob(job, worker, now, end))
            heapq.heappush(running, (end, worker))

        # Não avance minuto a minuto; salte para o próximo evento real.
        events = []
        if next_arrival < len(arrivals):
            events.append(arrivals[next_arrival].arrival_minute)
        if running:
            events.append(running[0][0])

        if not events:
            break
        yield env.timeout(min(events) - now)


def simulate(
    workload: Workload,
    workers: int,
    policy: Policy,
) -> tuple[ScheduledJob, ...]:
    """Execute uma política em workers homogêneos e retorne a agenda.

    Tarefas não são interrompidas e não podem iniciar antes da chegada.
    Durações, chegadas e prioridades são conhecidas no modelo.
    """
    if type(workers) is not int or not 1 <= workers <= MAX_WORKERS:
        raise WorkloadError(f"Informe de 1 a {MAX_WORKERS} workers.")
    if not isinstance(policy, Policy):
        raise WorkloadError("Política de escalonamento inválida.")
    if not isinstance(workload, Workload):
        raise WorkloadError("Informe uma carga de trabalho validada.")

    results: list[ScheduledJob] = []
    env = simpy.Environment()
    env.process(_dispatch(env, workload, workers, policy, results))
    env.run()
    return tuple(results)
