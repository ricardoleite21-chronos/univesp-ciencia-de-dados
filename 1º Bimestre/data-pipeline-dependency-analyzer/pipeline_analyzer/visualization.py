"""Visualização de grafos com Plotly, preservando a direção das arestas."""

from html import escape
from itertools import pairwise

import networkx as nx
import plotly.graph_objects as go

from .analysis import CriticalPath, ImpactAnalysis, execution_batches

COLORS = {
    "selected": "#DC2626",
    "downstream": "#D97706",
    "upstream": "#2563EB",
    "unrelated": "#64748B",
}


def _positions(graph: nx.DiGraph) -> dict:
    """Posicione DAGs em camadas; use layout de força para ciclos."""
    if not nx.is_directed_acyclic_graph(graph):
        return nx.spring_layout(graph, seed=42)

    positions = {}
    for level, batch in enumerate(execution_batches(graph)):
        center = (len(batch) - 1) / 2
        for index, task in enumerate(batch):
            positions[task] = (level * 2.2, center - index)
    return positions


def graph_figure(
    graph: nx.DiGraph,
    impact: ImpactAnalysis | None = None,
    critical: CriticalPath | None = None,
) -> go.Figure:
    """Gere um grafo interativo com cores por relação e setas dirigidas."""
    positions = _positions(graph)
    figure = go.Figure()
    critical_edges = set(pairwise(critical.tasks)) if critical else set()

    for source, target in graph.edges:
        x0, y0 = positions[source]
        x1, y1 = positions[target]
        is_critical = (source, target) in critical_edges
        edge_color = "#0D9488" if is_critical else "#94A3B8"
        if source == target:
            # Um autoenlace tem origem e destino idênticos.
            figure.add_shape(
                type="circle",
                x0=x0 - 0.15,
                x1=x0 + 0.15,
                y0=y0,
                y1=y0 + 0.35,
                line={"color": "#DC2626", "width": 2},
            )
        else:
            figure.add_annotation(
                x=x1,
                y=y1,
                ax=x0,
                ay=y0,
                xref="x",
                yref="y",
                axref="x",
                ayref="y",
                showarrow=True,
                arrowhead=2,
                arrowsize=1.2,
                arrowwidth=2.5 if is_critical else 1.2,
                arrowcolor=edge_color,
                standoff=12,
                startstandoff=12,
                text="",
            )

    groups: dict[str, list[str]] = {key: [] for key in COLORS}
    for task in graph:
        if impact is None:
            group = "unrelated"
        elif task == impact.selected:
            group = "selected"
        elif task in impact.downstream:
            group = "downstream"
        elif task in impact.upstream:
            group = "upstream"
        else:
            group = "unrelated"
        groups[group].append(task)

    labels = {
        "selected": "Falha simulada",
        "downstream": "Impactadas",
        "upstream": "Predecessoras",
        "unrelated": "Demais tarefas",
    }
    for group, tasks in groups.items():
        if not tasks:
            continue

        hover = [
            [
                escape(graph.nodes[task]["name"]),
                escape(graph.nodes[task]["owner"]),
                graph.nodes[task]["duration_minutes"],
            ]
            for task in tasks
        ]
        figure.add_trace(
            go.Scatter(
                x=[positions[task][0] for task in tasks],
                y=[positions[task][1] for task in tasks],
                mode="markers+text",
                name=labels[group],
                text=tasks,
                textposition="bottom center",
                textfont={"size": 10},
                customdata=hover,
                marker={
                    "size": 22,
                    "color": COLORS[group],
                    "line": {"width": 1.5, "color": "#FFFFFF"},
                },
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "ID: %{text}<br>"
                    "Equipe: %{customdata[1]}<br>"
                    "Duração: %{customdata[2]} min<extra></extra>"
                ),
            )
        )

    figure.update_layout(
        height=470,
        margin={"l": 35, "r": 35, "t": 25, "b": 35},
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font={"color": "#334155"},
        hovermode="closest",
        legend={"orientation": "h", "x": 0, "y": 1.06, "font": {"size": 11}},
        xaxis={
            "visible": False,
            "showgrid": False,
            "zeroline": False,
        },
        yaxis={
            "visible": False,
            "showgrid": False,
            "zeroline": False,
        },
    )
    if positions:
        x_values = [position[0] for position in positions.values()]
        y_values = [position[1] for position in positions.values()]
        figure.update_xaxes(range=[min(x_values) - 1, max(x_values) + 1])
        figure.update_yaxes(range=[min(y_values) - 0.65, max(y_values) + 0.8])
    return figure
