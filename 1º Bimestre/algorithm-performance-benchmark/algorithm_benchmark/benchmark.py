"""Geração de cenários, medição e exportação dos resultados."""

import csv
import random
import statistics
import timeit
import tracemalloc
from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass, fields
from functools import partial
from pathlib import Path

from .algorithms import (
    binary_search,
    insertion_sort,
    linear_search,
    merge_sort,
    selection_sort,
)


@dataclass(frozen=True)
class BenchmarkResult:
    """Registre métricas de uma combinação de algoritmo e cenário."""

    category: str
    algorithm: str
    scenario: str
    size: int
    repetitions: int
    calls_per_repetition: int
    seed: int
    median_us: float
    minimum_us: float
    maximum_us: float
    peak_kib: float


def measure(
    operation: Callable[[], object],
    *,
    category: str,
    algorithm: str,
    scenario: str,
    size: int,
    repetitions: int,
    calls: int,
    seed: int,
) -> BenchmarkResult:
    """Meça tempo por chamada e pico de alocações separadamente.

    A entrada já existe antes da medição. Uma chamada de aquecimento
    precede o cronômetro. O rastreamento de memória não afeta os tempos.
    """
    if repetitions < 1 or calls < 1:
        raise ValueError("Repetições e chamadas devem ser positivas.")

    operation()

    elapsed_seconds = timeit.Timer(operation).repeat(
        repeat=repetitions,
        number=calls,
    )
    samples_us = [
        seconds * 1_000_000 / calls for seconds in elapsed_seconds
    ]

    # A memória da entrada e a geração dos dados ficam fora da medição.
    tracemalloc.start()
    try:
        output = operation()
        _, peak_bytes = tracemalloc.get_traced_memory()
        del output
    finally:
        tracemalloc.stop()

    return BenchmarkResult(
        category=category,
        algorithm=algorithm,
        scenario=scenario,
        size=size,
        repetitions=repetitions,
        calls_per_repetition=calls,
        seed=seed,
        median_us=statistics.median(samples_us),
        minimum_us=min(samples_us),
        maximum_us=max(samples_us),
        peak_kib=peak_bytes / 1024,
    )


def sorting_scenarios(size: int, seed: int) -> dict[str, list[int]]:
    """Gere entradas reproduzíveis com quatro distribuições distintas."""
    rng = random.Random(seed + size)
    ordered = list(range(size))
    shuffled = ordered.copy()
    rng.shuffle(shuffled)

    return {
        "random": shuffled,
        "sorted": ordered,
        "reverse": ordered[::-1],
        "duplicates": [
            rng.randrange(max(1, size // 10)) for _ in range(size)
        ],
    }


def run_benchmark(
    sizes: Iterable[int],
    *,
    repetitions: int = 7,
    search_calls: int = 1000,
    seed: int = 42,
) -> list[BenchmarkResult]:
    """Execute as buscas e ordenações sobre entradas equivalentes."""
    sizes = list(sizes)
    if not sizes or any(size < 1 for size in sizes):
        raise ValueError("Informe um ou mais tamanhos positivos.")
    if repetitions < 1 or search_calls < 1:
        raise ValueError("Repetições e chamadas devem ser positivas.")

    results: list[BenchmarkResult] = []
    search_algorithms = (linear_search, binary_search)
    sort_algorithms = (selection_sort, insertion_sort, merge_sort)

    for size in sizes:
        # A busca binária exige ordenação prévia. Ambas as buscas recebem
        # a mesma entrada ordenada; preparar essa entrada não é medido.
        values = list(range(size))
        targets = {
            "first": 0,
            "middle": size // 2,
            "last": size - 1,
            "absent": size,
        }

        for scenario, target in targets.items():
            for algorithm in search_algorithms:
                expected = target if target < size else -1
                if algorithm(values, target) != expected:
                    raise RuntimeError(f"Falha em {algorithm.__name__}.")

                # Fixe os argumentos sem incluí-los no tempo de preparo.
                operation = partial(algorithm, values, target)
                results.append(
                    measure(
                        operation,
                        category="search",
                        algorithm=algorithm.__name__,
                        scenario=scenario,
                        size=size,
                        repetitions=repetitions,
                        calls=search_calls,
                        seed=seed,
                    )
                )

        for scenario, values in sorting_scenarios(size, seed).items():
            expected = sorted(values)
            original = values.copy()

            for algorithm in sort_algorithms:
                # Verifique o resultado e o contrato de não mutação.
                if algorithm(values) != expected or values != original:
                    raise RuntimeError(f"Falha em {algorithm.__name__}.")

                # Toda ordenação inclui a alocação da sua própria saída.
                operation = partial(algorithm, values)
                results.append(
                    measure(
                        operation,
                        category="sorting",
                        algorithm=algorithm.__name__,
                        scenario=scenario,
                        size=size,
                        repetitions=repetitions,
                        calls=1,
                        seed=seed,
                    )
                )

    return results


def write_csv(
    results: Iterable[BenchmarkResult],
    destination: Path,
) -> None:
    """Exporte os resultados com cabeçalho e codificação UTF-8."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    field_names = [field.name for field in fields(BenchmarkResult)]

    with destination.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=field_names)
        writer.writeheader()
        writer.writerows(asdict(result) for result in results)
