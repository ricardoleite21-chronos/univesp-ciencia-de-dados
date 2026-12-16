"""Gere gráficos de desempenho a partir do CSV do benchmark."""

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt


def plot_results(source: Path, destination: Path) -> None:
    """Exporte gráficos de tempo e memória por cenário."""
    plt.switch_backend("Agg")
    with source.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))

    destination.mkdir(parents=True, exist_ok=True)

    for category, scenario, title in (
        ("search", "last", "Busca — alvo na última posição"),
        ("search", "absent", "Busca — alvo ausente"),
        ("sorting", "random", "Ordenação — entrada aleatória"),
        ("sorting", "sorted", "Ordenação — entrada já ordenada"),
        ("sorting", "reverse", "Ordenação — ordem inversa"),
        ("sorting", "duplicates", "Ordenação — valores repetidos"),
    ):
        selected = [
            row for row in rows
            if row["category"] == category and row["scenario"] == scenario
        ]
        if not selected:
            continue

        figure, axes = plt.subplots(1, 2, figsize=(11, 4.5))
        algorithms = sorted({row["algorithm"] for row in selected})

        for algorithm in algorithms:
            samples = sorted(
                (row for row in selected if row["algorithm"] == algorithm),
                key=lambda row: int(row["size"]),
            )
            sizes = [int(row["size"]) for row in samples]
            label = algorithm.replace("_", " ").title()
            axes[0].plot(
                sizes,
                [float(row["median_us"]) for row in samples],
                marker="o",
                label=label,
            )
            axes[1].plot(
                sizes,
                [float(row["peak_kib"]) for row in samples],
                marker="o",
                label=label,
            )

        for axis, ylabel in zip(
            axes,
            ("Tempo mediano (µs/chamada)", "Pico alocado (KiB)"),
        ):
            axis.set_xlabel("Número de elementos")
            axis.set_ylabel(ylabel)
            axis.set_xscale("log")
            axis.grid(True, alpha=0.25)
            axis.legend(fontsize=8)

        # Tempos são positivos; memória pode ser zero, então use symlog.
        axes[0].set_yscale("log")
        axes[1].set_yscale("symlog", linthresh=0.1)
        figure.suptitle(title, fontweight="bold")
        figure.tight_layout()
        figure.savefig(
            destination / f"{category}_{scenario}.png",
            dpi=160,
            bbox_inches="tight",
        )
        plt.close(figure)


def main() -> None:
    """Leia caminhos de entrada e saída pela linha de comando."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input", type=Path, default=Path("results/benchmark.csv")
    )
    parser.add_argument("--output", type=Path, default=Path("results/charts"))
    args = parser.parse_args()
    plot_results(args.input, args.output)


if __name__ == "__main__":
    main()
