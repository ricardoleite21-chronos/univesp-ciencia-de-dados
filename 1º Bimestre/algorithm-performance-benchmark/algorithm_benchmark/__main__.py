"""Interface de linha de comando para executar o benchmark."""

import argparse
import json
import platform
from pathlib import Path

from .benchmark import run_benchmark, write_csv


def positive_integer(value: str) -> int:
    """Converta um parâmetro para inteiro estritamente positivo."""
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Informe um inteiro.") from exc
    if number < 1:
        raise argparse.ArgumentTypeError("Informe um inteiro positivo.")
    return number


def main() -> None:
    """Leia os argumentos, execute os experimentos e salve os arquivos."""
    parser = argparse.ArgumentParser(
        description="Compare algoritmos de busca e ordenação.",
    )
    parser.add_argument(
        "--sizes",
        nargs="+",
        type=positive_integer,
        default=[100, 500, 1000],
        help="Tamanhos das listas (padrão: 100 500 1000).",
    )
    parser.add_argument("--repetitions", type=positive_integer, default=7)
    parser.add_argument("--search-calls", type=positive_integer, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("results"),
        help="Diretório de saída.",
    )
    args = parser.parse_args()

    results = run_benchmark(
        args.sizes,
        repetitions=args.repetitions,
        search_calls=args.search_calls,
        seed=args.seed,
    )

    csv_path = args.output / "benchmark.csv"
    write_csv(results, csv_path)
    metadata = {
        "python": platform.python_version(),
        "implementation": platform.python_implementation(),
        "platform": platform.platform(),
        "processor": platform.processor() or "Não informado",
        "sizes": args.sizes,
        "repetitions": args.repetitions,
        "search_calls": args.search_calls,
        "seed": args.seed,
        "timing_unit": "microseconds_per_call",
        "memory_unit": "kibibytes",
    }
    metadata_path = args.output / "metadata.json"
    metadata_path.write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(f"{len(results)} medições salvas em {csv_path}")
    print(f"Metadados salvos em {metadata_path}")


if __name__ == "__main__":
    main()
