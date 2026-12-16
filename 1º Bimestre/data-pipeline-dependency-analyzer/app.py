"""Dashboard local de análise de dependências de pipelines com Streamlit."""

from pathlib import Path

import networkx as nx
import streamlit as st

from pipeline_analyzer.analysis import (
    analyze_impact,
    build_graph,
    critical_path,
    execution_batches,
    find_cycle,
)
from pipeline_analyzer.models import MAX_BYTES, MetadataError, parse_pipeline
from pipeline_analyzer.report import build_report, impact_csv, report_json
from pipeline_analyzer.visualization import graph_figure

DATA_DIR = Path(__file__).resolve().parent / "data"


def render_inventory(graph: nx.DiGraph) -> None:
    """Apresente metadados de todas as tarefas."""
    rows = [
        {
            "ID": task,
            "Tarefa": attributes["name"],
            "Equipe": attributes["owner"],
            "Duração (min)": attributes["duration_minutes"],
            "Dependências": ", ".join(sorted(graph.predecessors(task))),
        }
        for task, attributes in sorted(graph.nodes(data=True))
    ]
    st.dataframe(rows, hide_index=True, width="stretch")


def main() -> None:
    """Carregue metadados e apresente a simulação de impacto."""
    st.set_page_config(
        page_title="Data Pipeline Dependency Analyzer",
        page_icon="🔗",
        layout="wide",
    )

    st.sidebar.header("Configuração")
    source = st.sidebar.radio(
        "Fonte de metadados",
        ("Pipeline de exemplo", "Exemplo com ciclo", "Importar JSON"),
    )

    if source == "Importar JSON":
        uploaded = st.sidebar.file_uploader("Arquivo JSON", type=["json"])
        if uploaded is None:
            st.title("Data Pipeline Dependency Analyzer")
            st.info("Importe um JSON no formato do arquivo de exemplo.")
            st.download_button(
                "Baixar JSON de exemplo",
                (DATA_DIR / "sample_pipeline.json").read_bytes(),
                file_name="sample_pipeline.json",
                mime="application/json",
            )
            return
        payload = uploaded.read(MAX_BYTES + 1)
    elif source == "Exemplo com ciclo":
        payload = (DATA_DIR / "cyclic_pipeline.json").read_bytes()
    else:
        payload = (DATA_DIR / "sample_pipeline.json").read_bytes()

    st.title("Data Pipeline Dependency Analyzer")
    st.caption("Data Engineering · DataOps · Análise de impacto")
    try:
        pipeline = parse_pipeline(payload)
    except MetadataError as exc:
        st.error(str(exc))
        return

    graph = build_graph(pipeline)
    st.subheader(pipeline.name)
    cycle = find_cycle(graph)

    if cycle:
        st.error("Dependência circular detectada. Planejamento bloqueado.")
        st.code(" → ".join(cycle), language="text")
        columns = st.columns(2)
        columns[0].metric("Tarefas", graph.number_of_nodes())
        columns[1].metric("Dependências", graph.number_of_edges())
        st.plotly_chart(
            graph_figure(graph),
            width="stretch",
            theme=None,
        )
        st.caption("Remova o ciclo antes de simular falhas.")
        with st.expander("Inventário de tarefas"):
            render_inventory(graph)
        return

    tasks = sorted(graph.nodes)
    default_index = (
        tasks.index("dim_customers") if "dim_customers" in tasks else 0
    )
    selected = st.sidebar.selectbox(
        "Tarefa com falha simulada",
        tasks,
        index=default_index,
        format_func=lambda task: f"{task} | {graph.nodes[task]['name']}",
        key=f"selected_{source}_{','.join(tasks)}",
    )
    highlight = st.sidebar.checkbox("Destacar caminho crítico", value=True)

    impact = analyze_impact(graph, selected)
    critical = critical_path(graph)
    report = build_report(graph, selected)

    columns = st.columns(4)
    columns[0].metric("Tarefas", graph.number_of_nodes())
    columns[1].metric("Dependências", graph.number_of_edges())
    columns[2].metric(
        "Impacto a jusante",
        f"{len(impact.downstream)} / {graph.number_of_nodes()}",
        f"{report['impact_percent']:.1f}% do pipeline",
        delta_color="off",
    )
    columns[3].metric("Caminho crítico", f"{critical.duration_minutes:g} min")

    st.subheader("Mapa de dependências")
    st.plotly_chart(
        graph_figure(graph, impact, critical if highlight else None),
        width="stretch",
        theme=None,
        config={"displaylogo": False},
    )
    st.caption(
        "Setas: predecessor → dependente. "
        "Arestas verdes: caminho crítico, quando destacado."
    )
    tab_impact, tab_recovery, tab_critical, tab_inventory = st.tabs(
        ["Impacto", "Recuperação", "Caminho crítico", "Inventário"]
    )

    with tab_impact:
        left, right = st.columns(2)
        with left:
            st.markdown("**Predecessoras transitivas**")
            st.write(", ".join(impact.upstream) or "Nenhuma.")
            st.markdown("**Predecessoras diretas**")
            st.write(", ".join(impact.direct_predecessors) or "Nenhuma.")
        with right:
            st.markdown("**Potencialmente impactadas**")
            st.write(", ".join(impact.downstream) or "Nenhuma.")
            st.markdown("**Dependentes diretas**")
            st.write(", ".join(impact.direct_successors) or "Nenhuma.")
        st.info(
            "A simulação considera dependências obrigatórias. "
            "Não confirma falhas reais nem consulta sistemas externos."
        )
        json_col, csv_col = st.columns(2)
        json_col.download_button(
            "Exportar análise JSON",
            report_json(report),
            "analysis.json",
            "application/json",
        )
        csv_col.download_button(
            "Exportar impacto CSV",
            impact_csv(graph, selected),
            "impact.csv",
            "text/csv",
        )

    with tab_recovery:
        st.markdown("**Sequência lógica sugerida de reprocessamento**")
        st.warning(
            "Corrija a causa da falha, valide os predecessores externos "
            "e confirme idempotência e autorização antes de reexecutar."
        )
        if impact.external_prerequisites:
            st.markdown("**Predecessores externos a validar**")
            st.write(", ".join(impact.external_prerequisites))
        for index, batch in enumerate(impact.recovery_batches, start=1):
            st.markdown(f"**Lote {index}**")
            st.code(" · ".join(batch), language="text")
        st.caption(
            "Tarefas do mesmo lote não dependem umas das outras. "
            "O plano não é executado automaticamente."
        )

    with tab_critical:
        st.metric(
            "Duração mínima teórica",
            f"{critical.duration_minutes:g} min",
        )
        st.code(" → ".join(critical.tasks), language="text")
        st.caption(
            "Estimativa com durações fixas, paralelismo ilimitado e "
            "sem filas, bloqueios ou restrições de recursos."
        )
        st.markdown("**Níveis topológicos do pipeline completo**")
        st.dataframe(
            [
                {"Nível": index, "Tarefas": ", ".join(batch)}
                for index, batch in enumerate(
                    execution_batches(graph), start=1
                )
            ],
            hide_index=True,
            width="stretch",
        )

    with tab_inventory:
        render_inventory(graph)


if __name__ == "__main__":
    main()
