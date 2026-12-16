"""Testes dos algoritmos de grafo e simulação de impacto."""

from pathlib import Path

import networkx as nx
import pytest

from pipeline_analyzer.analysis import (
    CycleError,
    analyze_impact,
    build_graph,
    critical_path,
    execution_batches,
    find_cycle,
)
from pipeline_analyzer.models import parse_pipeline

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


@pytest.fixture
def graph() -> nx.DiGraph:
    """Carregue o mesmo exemplo usado pelo aplicativo."""
    return build_graph(
        parse_pipeline((DATA_DIR / "sample_pipeline.json").read_bytes())
    )


def test_graph_direction_and_counts(graph: nx.DiGraph) -> None:
    assert graph.number_of_nodes() == 12
    assert graph.has_edge("dim_customers", "fact_orders")
    assert not graph.has_edge("fact_orders", "dim_customers")
    assert find_cycle(graph) == ()


def test_downstream_and_upstream(graph: nx.DiGraph) -> None:
    result = analyze_impact(graph, "dim_customers")
    assert set(result.upstream) == {"extract_customers", "validate_customers"}
    assert set(result.downstream) == {
        "fact_orders",
        "sales_metrics",
        "customer_features",
        "dashboard",
        "publish_ml_dataset",
    }
    assert set(result.direct_successors) == {
        "fact_orders",
        "customer_features",
    }
    assert "archive_logs" in result.unaffected
    assert set(result.external_prerequisites) == {
        "validate_customers",
        "validate_orders",
    }


def test_recovery_batches(graph: nx.DiGraph) -> None:
    result = analyze_impact(graph, "dim_customers")
    assert result.recovery_batches == (
        ("dim_customers",),
        ("fact_orders",),
        ("customer_features", "sales_metrics"),
        ("dashboard", "publish_ml_dataset"),
    )


def test_leaf_and_unknown_tasks(graph: nx.DiGraph) -> None:
    result = analyze_impact(graph, "archive_logs")
    assert result.upstream == result.downstream == ()
    assert result.recovery_batches == (("archive_logs",),)
    with pytest.raises(KeyError):
        analyze_impact(graph, "unavailable")


def test_topological_batches_obey_all_dependencies(graph: nx.DiGraph) -> None:
    levels = {
        task: index
        for index, batch in enumerate(execution_batches(graph))
        for task in batch
    }
    assert set(levels) == set(graph)
    assert all(levels[start] < levels[end] for start, end in graph.edges)


def test_node_weighted_critical_path(graph: nx.DiGraph) -> None:
    result = critical_path(graph)
    assert result.tasks == (
        "extract_customers",
        "validate_customers",
        "dim_customers",
        "fact_orders",
        "customer_features",
        "publish_ml_dataset",
    )
    assert result.duration_minutes == 87


def test_disconnected_critical_path() -> None:
    graph = nx.DiGraph()
    graph.add_node("one", duration_minutes=60)
    graph.add_node("a", duration_minutes=10)
    graph.add_node("b", duration_minutes=20)
    graph.add_edge("a", "b")
    result = critical_path(graph)
    assert result.tasks == ("one",)
    assert result.duration_minutes == 60


def test_cyclic_graph_blocks_planning() -> None:
    graph = build_graph(
        parse_pipeline((DATA_DIR / "cyclic_pipeline.json").read_bytes())
    )
    cycle = find_cycle(graph)
    assert cycle[0] == cycle[-1]
    assert set(cycle) == {"task_a", "task_b"}
    with pytest.raises(CycleError):
        analyze_impact(graph, "task_a")
    with pytest.raises(CycleError):
        critical_path(graph)
    with pytest.raises(CycleError):
        execution_batches(graph)


def test_self_loop() -> None:
    graph = nx.DiGraph([("a", "a")])
    assert find_cycle(graph) == ("a", "a")


def test_zero_duration_path_ends_at_sink() -> None:
    graph = nx.DiGraph()
    graph.add_node("a", duration_minutes=0)
    graph.add_node("b", duration_minutes=0)
    graph.add_edge("a", "b")
    result = critical_path(graph)
    assert result.tasks == ("a", "b")
    assert result.duration_minutes == 0
