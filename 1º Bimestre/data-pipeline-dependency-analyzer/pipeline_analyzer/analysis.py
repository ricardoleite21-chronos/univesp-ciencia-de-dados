"""Operações de análise de grafos dirigidos e de caminhos críticos."""

from dataclasses import dataclass

import networkx as nx

from .models import Pipeline


class CycleError(ValueError):
    """Indique que uma operação exige um DAG sem ciclos."""


@dataclass(frozen=True)
class ImpactAnalysis:
    """Resultados da simulação de falha de uma tarefa."""

    selected: str
    direct_predecessors: tuple[str, ...]
    direct_successors: tuple[str, ...]
    upstream: tuple[str, ...]
    downstream: tuple[str, ...]
    unaffected: tuple[str, ...]
    recovery_batches: tuple[tuple[str, ...], ...]
    external_prerequisites: tuple[str, ...]


@dataclass(frozen=True)
class CriticalPath:
    """Um caminho de duração máxima e sua duração acumulada."""

    tasks: tuple[str, ...]
    duration_minutes: float


def build_graph(pipeline: Pipeline) -> nx.DiGraph:
    """Construa um grafo com arestas do predecessor ao dependente."""
    graph = nx.DiGraph(name=pipeline.name)

    for task in pipeline.tasks:
        graph.add_node(
            task.task_id,
            name=task.name,
            owner=task.owner,
            duration_minutes=task.duration_minutes,
        )

    for task in pipeline.tasks:
        for dependency in task.dependencies:
            graph.add_edge(dependency, task.task_id)

    return graph


def find_cycle(graph: nx.DiGraph) -> tuple[str, ...]:
    """Retorne um ciclo testemunha fechado, ou uma tupla vazia."""
    try:
        edges = nx.find_cycle(graph)
    except nx.NetworkXNoCycle:
        return ()
    return tuple([edges[0][0], *(edge[1] for edge in edges)])


def require_dag(graph: nx.DiGraph) -> None:
    """Impeça planejamento topológico sobre um grafo cíclico."""
    if not nx.is_directed_acyclic_graph(graph):
        raise CycleError(
            "Remova as dependências circulares antes de planejar."
        )


def execution_batches(graph: nx.DiGraph) -> tuple[tuple[str, ...], ...]:
    """Organize tarefas em níveis topológicos determinísticos.

    As tarefas do mesmo nível não dependem umas das outras. Níveis não
    representam necessariamente um escalonamento temporal ótimo.
    """
    require_dag(graph)
    return tuple(
        tuple(sorted(generation))
        for generation in nx.topological_generations(graph)
    )


def analyze_impact(graph: nx.DiGraph, selected: str) -> ImpactAnalysis:
    """Simule a falha e identifique dependências transitivas e recuperação."""
    require_dag(graph)
    if selected not in graph:
        raise KeyError(f"Tarefa desconhecida: {selected}.")

    upstream = nx.ancestors(graph, selected)
    downstream = nx.descendants(graph, selected)
    recovery_nodes = downstream | {selected}

    # Predecessores externos à recuperação devem estar válidos antes
    # de executar qualquer tarefa que dependa deles.
    external = {
        predecessor
        for node in recovery_nodes
        for predecessor in graph.predecessors(node)
        if predecessor not in recovery_nodes
    }

    return ImpactAnalysis(
        selected=selected,
        direct_predecessors=tuple(sorted(graph.predecessors(selected))),
        direct_successors=tuple(sorted(graph.successors(selected))),
        upstream=tuple(sorted(upstream)),
        downstream=tuple(sorted(downstream)),
        unaffected=tuple(sorted(set(graph.nodes) - recovery_nodes)),
        recovery_batches=execution_batches(graph.subgraph(recovery_nodes)),
        external_prerequisites=tuple(sorted(external)),
    )


def critical_path(graph: nx.DiGraph) -> CriticalPath:
    """Calcule um caminho crítico ponderado por duração dos nós.

    A programação dinâmica usa o maior término de um predecessor
    para calcular o término de cada tarefa. O maior término global é
    a duração mínima teórica com paralelismo ilimitado.
    """
    require_dag(graph)
    if not graph:
        return CriticalPath((), 0.0)

    finish: dict[str, float] = {}
    parent: dict[str, str | None] = {}

    for node in nx.lexicographical_topological_sort(graph):
        predecessors = sorted(graph.predecessors(node))

        # Em caso de empate, a ordenação garante uma escolha reproduzível.
        previous = (
            max(predecessors, key=finish.__getitem__) if predecessors else None
        )
        start = finish[previous] if previous is not None else 0.0
        finish[node] = start + graph.nodes[node]["duration_minutes"]
        parent[node] = previous

    sinks = sorted(node for node in graph if graph.out_degree(node) == 0)
    last = max(sinks, key=finish.__getitem__)
    path = []
    current: str | None = last
    while current is not None:
        path.append(current)
        current = parent[current]

    return CriticalPath(tuple(reversed(path)), finish[last])
