"""Indicadores de desempenho e comparação multicritério de políticas."""

from dataclasses import dataclass
from enum import StrEnum
from statistics import mean

from .engine import Policy, simulate
from .models import ScheduledJob, Workload


class Goal(StrEnum):
    """Objetivos operacionais avaliados sobre as políticas simuladas."""

    WAITING = "waiting"
    SLA = "sla"
    MAKESPAN = "makespan"
    FAIRNESS = "fairness"


@dataclass(frozen=True)
class Metrics:
    """Indicadores agregados, com unidades em minutos e percentuais."""

    job_count: int
    workers: int
    makespan_minutes: int
    mean_wait_minutes: float
    max_wait_minutes: int
    mean_turnaround_minutes: float
    utilization_pct: float
    throughput_per_hour: float
    jobs_with_deadline: int
    missed_deadlines: int
    sla_pct: float | None
    mean_tardiness_minutes: float | None


@dataclass(frozen=True)
class PolicyResult:
    """Agenda e indicadores de uma política simulada."""

    policy: Policy
    schedule: tuple[ScheduledJob, ...]
    metrics: Metrics


@dataclass(frozen=True)
class Recommendation:
    """Melhor política observada para um objetivo definido."""

    policy: Policy
    requested_goal: Goal
    effective_goal: Goal
    explanation: str


def calculate_metrics(
    schedule: tuple[ScheduledJob, ...], workers: int
) -> Metrics:
    """Calcule métricas sobre o intervalo entre primeira chegada e fim."""
    if not schedule or workers < 1:
        raise ValueError("Agenda e quantidade de workers inválidas.")

    first_arrival = min(item.job.arrival_minute for item in schedule)
    makespan = max(item.end_minute for item in schedule) - first_arrival
    busy_time = sum(item.job.duration_minutes for item in schedule)
    waiting = [item.waiting_minutes for item in schedule]
    tardiness = [
        value
        for item in schedule
        if (value := item.tardiness_minutes) is not None
    ]
    missed = sum(value > 0 for value in tardiness)

    return Metrics(
        job_count=len(schedule),
        workers=workers,
        makespan_minutes=makespan,
        mean_wait_minutes=mean(waiting),
        max_wait_minutes=max(waiting),
        mean_turnaround_minutes=mean(
            item.turnaround_minutes for item in schedule
        ),
        utilization_pct=100 * busy_time / (workers * makespan),
        throughput_per_hour=60 * len(schedule) / makespan,
        jobs_with_deadline=len(tardiness),
        missed_deadlines=missed,
        sla_pct=100 * (len(tardiness) - missed) / len(tardiness)
        if tardiness
        else None,
        mean_tardiness_minutes=mean(tardiness) if tardiness else None,
    )


def compare_policies(
    workload: Workload, workers: int
) -> tuple[PolicyResult, ...]:
    """Simule todas as políticas na mesma carga e capacidade."""
    results = []
    for policy in Policy:
        schedule = simulate(workload, workers, policy)
        results.append(
            PolicyResult(
                policy, schedule, calculate_metrics(schedule, workers)
            )
        )
    return tuple(results)


def recommend(results: tuple[PolicyResult, ...], goal: Goal) -> Recommendation:
    """Selecione a melhor política observada pelo critério solicitado.

    A escolha compara apenas as alternativas simuladas e não demonstra
    otimalidade global. Empates obedecem a critérios determinísticos.
    """
    if not results:
        raise ValueError("Informe resultados para comparar.")

    effective = goal
    if goal == Goal.SLA and results[0].metrics.jobs_with_deadline == 0:
        effective = Goal.WAITING

    def score(result: PolicyResult) -> tuple:
        """Devolva a tupla lexicográfica de critérios de comparação."""
        metrics = result.metrics
        if effective == Goal.SLA:
            return (
                metrics.missed_deadlines,
                metrics.mean_tardiness_minutes or 0,
                metrics.mean_wait_minutes,
                result.policy.value,
            )
        if effective == Goal.MAKESPAN:
            return (
                metrics.makespan_minutes,
                metrics.mean_wait_minutes,
                result.policy.value,
            )
        if effective == Goal.FAIRNESS:
            return (
                metrics.max_wait_minutes,
                metrics.mean_wait_minutes,
                result.policy.value,
            )
        return (
            metrics.mean_wait_minutes,
            metrics.max_wait_minutes,
            metrics.makespan_minutes,
            result.policy.value,
        )

    explanations = {
        Goal.WAITING: (
            "Menor espera média; desempate por espera máxima e duração."
        ),
        Goal.SLA: (
            "Menos prazos perdidos; desempate por atraso e espera médios."
        ),
        Goal.MAKESPAN: "Menor duração total; desempate por espera média.",
        Goal.FAIRNESS: "Menor espera máxima; desempate por espera média.",
    }
    explanation = explanations[effective]
    if effective != goal:
        explanation = "Sem prazos definidos; " + explanation.lower()

    best = min(results, key=score)
    return Recommendation(best.policy, goal, effective, explanation)
