"""Gráficos interativos de desempenho e agenda de execução."""

from html import escape

import plotly.graph_objects as go

from .metrics import PolicyResult

STATUS_COLORS = {
    "met": "#0D9488",
    "missed": "#DC2626",
    "no_deadline": "#64748B",
}


def timeline_figure(result: PolicyResult) -> go.Figure:
    """Construa o Gantt horizontal dos jobs com status de prazo."""
    figure = go.Figure()
    labels = {
        "met": "Prazo cumprido",
        "missed": "Prazo perdido",
        "no_deadline": "Sem prazo",
    }

    for status, color in STATUS_COLORS.items():
        items = []
        for item in result.schedule:
            tardiness = item.tardiness_minutes
            relation = (
                "no_deadline"
                if tardiness is None
                else "missed"
                if tardiness
                else "met"
            )
            if relation == status:
                items.append(item)

        if not items:
            continue

        figure.add_trace(
            go.Bar(
                name=labels[status],
                orientation="h",
                x=[item.job.duration_minutes for item in items],
                base=[item.start_minute for item in items],
                y=[f"Worker {item.worker}" for item in items],
                text=[item.job.job_id for item in items],
                textposition="inside",
                insidetextanchor="middle",
                marker_color=color,
                customdata=[
                    [
                        escape(item.job.name),
                        item.job.arrival_minute,
                        item.start_minute,
                        item.end_minute,
                        item.waiting_minutes,
                        item.job.deadline_minute
                        if item.job.deadline_minute is not None
                        else "—",
                    ]
                    for item in items
                ],
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "ID: %{text}<br>"
                    "Chegada: %{customdata[1]} min<br>"
                    "Início: %{customdata[2]} min<br>"
                    "Fim: %{customdata[3]} min<br>"
                    "Espera: %{customdata[4]} min<br>"
                    "Prazo: %{customdata[5]}<extra></extra>"
                ),
                width=0.58,
            )
        )

    workers = result.metrics.workers
    figure.update_layout(
        height=min(850, max(280, 110 + workers * 58)),
        barmode="overlay",
        margin={"l": 15, "r": 20, "t": 30, "b": 35},
        xaxis={"title": "Tempo simulado (min)", "rangemode": "tozero"},
        yaxis={
            "categoryorder": "array",
            "categoryarray": [
                f"Worker {index}" for index in range(workers, 0, -1)
            ],
            "title": "",
        },
        legend={"orientation": "h", "y": 1.12},
        plot_bgcolor="#F8FAFC",
        paper_bgcolor="#FFFFFF",
        font={"color": "#334155"},
    )
    return figure


def comparison_figure(results: tuple[PolicyResult, ...]) -> go.Figure:
    """Compare espera média e máxima das políticas nas mesmas unidades."""
    names = [result.policy.value for result in results]
    figure = go.Figure(
        [
            go.Bar(
                name="Espera média",
                x=names,
                y=[result.metrics.mean_wait_minutes for result in results],
                marker_color="#0D9488",
            ),
            go.Bar(
                name="Espera máxima",
                x=names,
                y=[result.metrics.max_wait_minutes for result in results],
                marker_color="#94A3B8",
            ),
        ]
    )
    figure.update_layout(
        height=320,
        barmode="group",
        margin={"l": 10, "r": 10, "t": 30, "b": 25},
        yaxis_title="Minutos",
        yaxis_rangemode="tozero",
        legend={"orientation": "h", "y": 1.12},
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#F8FAFC",
        font={"color": "#334155"},
    )
    return figure
