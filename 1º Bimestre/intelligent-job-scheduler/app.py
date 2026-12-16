"""Dashboard interativo de simulação de escalonamento de jobs."""

from pathlib import Path

import streamlit as st

from intelligent_scheduler.metrics import (
    Goal,
    PolicyResult,
    compare_policies,
    recommend,
)
from intelligent_scheduler.models import (
    MAX_BYTES,
    WorkloadError,
    parse_workload,
)
from intelligent_scheduler.report import (
    comparison_csv,
    schedule_csv,
    summary_json,
)
from intelligent_scheduler.visualization import (
    comparison_figure,
    timeline_figure,
)

DATA = Path(__file__).resolve().parent / "data"
GOALS = {
    "Minimizar espera média": Goal.WAITING,
    "Cumprir prazos (SLA)": Goal.SLA,
    "Minimizar duração total": Goal.MAKESPAN,
    "Reduzir pior espera": Goal.FAIRNESS,
}
POLICY_NAMES = {
    "FCFS": "FCFS — Primeiro a chegar",
    "SPT": "SPT — Menor processamento",
    "PRIORITY": "PRIORITY — Prioridade",
    "EDD": "EDD — Prazo mais próximo",
    "LPT": "LPT — Maior processamento",
}


def _comparison_rows(results: tuple[PolicyResult, ...]) -> list[dict]:
    """Prepare indicadores arredondados exclusivamente para exibição."""
    return [
        {
            "Política": result.policy.value,
            "Espera média (min)": round(result.metrics.mean_wait_minutes, 2),
            "Espera máxima (min)": result.metrics.max_wait_minutes,
            "Duração total (min)": result.metrics.makespan_minutes,
            "Utilização (%)": round(result.metrics.utilization_pct, 2),
            "SLA (%)": (
                round(result.metrics.sla_pct, 2)
                if result.metrics.sla_pct is not None
                else None
            ),
            "Prazos perdidos": result.metrics.missed_deadlines,
            "Throughput (jobs/h)": round(
                result.metrics.throughput_per_hour, 2
            ),
        }
        for result in results
    ]


def main() -> None:
    """Renderize o simulador e as alternativas de escalonamento."""
    st.set_page_config(
        page_title="Intelligent Job Scheduler",
        page_icon="⏱️",
        layout="wide",
    )
    st.title("Intelligent Job Scheduler")
    st.caption("Engenharia de Dados · Simulação de eventos discretos")
    st.sidebar.header("Configuração")
    source = st.sidebar.radio(
        "Carga de trabalho",
        ("Janela comercial", "Lote simultâneo", "Importar JSON"),
    )
    if source == "Importar JSON":
        uploaded = st.sidebar.file_uploader("Arquivo JSON", type=["json"])
        if uploaded is None:
            st.info("Importe uma carga de trabalho no formato de exemplo.")
            st.download_button(
                "Baixar JSON de exemplo",
                (DATA / "sample_jobs.json").read_bytes(),
                "sample_jobs.json",
                "application/json",
            )
            return
        payload = uploaded.read(MAX_BYTES + 1)
    elif source == "Lote simultâneo":
        payload = (DATA / "batch_jobs.json").read_bytes()
    else:
        payload = (DATA / "sample_jobs.json").read_bytes()

    try:
        workload = parse_workload(payload)
    except WorkloadError as exc:
        st.error(str(exc))
        return

    workers = st.sidebar.slider("Workers simultâneos", 1, 16, 2)
    goal_label = st.sidebar.selectbox("Objetivo operacional", list(GOALS))
    goal = GOALS[goal_label]
    results = compare_policies(workload, workers)
    recommendation = recommend(results, goal)
    st.subheader(workload.name)

    selected = st.sidebar.selectbox(
        "Política para detalhar",
        [result.policy.value for result in results],
        index=[result.policy for result in results].index(
            recommendation.policy
        ),
        format_func=POLICY_NAMES.__getitem__,
        key=f"policy_{source}_{workers}_{goal.value}",
    )
    result = next(item for item in results if item.policy.value == selected)
    metrics = result.metrics

    st.success(
        f"Melhor política observada: {recommendation.policy.value}. "
        f"{recommendation.explanation}"
    )
    st.markdown(f"**Agenda detalhada: {POLICY_NAMES[selected]}**")
    columns = st.columns(4)
    columns[0].metric("Tarefas", metrics.job_count)
    columns[1].metric("Espera média", f"{metrics.mean_wait_minutes:.2f} min")
    columns[2].metric("Janela total", f"{metrics.makespan_minutes} min")
    columns[3].metric(
        "Cumprimento de prazos",
        f"{metrics.sla_pct:.1f}%" if metrics.sla_pct is not None else "N/A",
    )
    tab_timeline, tab_compare, tab_details = st.tabs(
        ["Agenda por worker", "Comparação de políticas", "Dados e exportação"]
    )

    with tab_timeline:
        st.plotly_chart(
            timeline_figure(result),
            width="stretch",
            theme=None,
            config={"displaylogo": False},
        )
        detail_columns = st.columns(3)
        detail_columns[0].metric(
            "Utilização", f"{metrics.utilization_pct:.1f}%"
        )
        detail_columns[1].metric(
            "Pior espera", f"{metrics.max_wait_minutes} min"
        )
        detail_columns[2].metric(
            "Prazos perdidos",
            f"{metrics.missed_deadlines} / {metrics.jobs_with_deadline}"
            if metrics.jobs_with_deadline
            else "N/A",
        )
        st.caption(
            "Execuções não preemptivas; as tarefas só começam após sua "
            "chegada. As durações e os horários são simulados."
        )

    with tab_compare:
        st.plotly_chart(
            comparison_figure(results), width="stretch", theme=None
        )
        st.dataframe(
            _comparison_rows(results), hide_index=True, width="stretch"
        )
        st.caption(
            "Todas as políticas utilizam a mesma carga e capacidade. "
            "A recomendação não prova otimalidade global."
        )

    with tab_details:
        rows = [
            {
                "Job": item.job.job_id,
                "Tarefa": item.job.name,
                "Worker": item.worker,
                "Chegada": item.job.arrival_minute,
                "Início": item.start_minute,
                "Término": item.end_minute,
                "Espera": item.waiting_minutes,
                "Prazo": item.job.deadline_minute,
                "Atraso": item.tardiness_minutes,
            }
            for item in result.schedule
        ]
        st.dataframe(rows, hide_index=True, width="stretch")
        first, second, third = st.columns(3)
        first.download_button(
            "Comparação CSV",
            comparison_csv(results),
            "comparison.csv",
            "text/csv",
        )
        second.download_button(
            "Agenda CSV",
            schedule_csv(result),
            f"schedule_{selected.lower()}.csv",
            "text/csv",
        )
        third.download_button(
            "Resumo JSON",
            summary_json(workload, results, recommendation),
            "summary.json",
            "application/json",
        )

    st.caption(
        "Simulador local e educacional. Não conecta ou executa jobs reais."
    )


if __name__ == "__main__":
    main()
