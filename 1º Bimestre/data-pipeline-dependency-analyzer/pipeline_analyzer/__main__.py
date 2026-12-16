"""Interface CLI para gerar relatórios sem iniciar a aplicação web."""

import argparse
from pathlib import Path

from .analysis import build_graph
from .models import MAX_BYTES, MetadataError, parse_pipeline
from .report import build_report, impact_csv, report_json


def main() -> int:
    """Valide metadados, gere relatórios e retorne o código de saída."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "metadata", type=Path, help="Arquivo JSON do pipeline."
    )
    parser.add_argument("--task", required=True, help="ID da tarefa simulada.")
    parser.add_argument("--output", type=Path, default=Path("reports"))
    args = parser.parse_args()

    try:
        with args.metadata.open("rb") as file:
            # Leia apenas até o limite mais um byte para detectar excesso.
            pipeline = parse_pipeline(file.read(MAX_BYTES + 1))
        graph = build_graph(pipeline)
        if args.task not in graph:
            raise MetadataError(f"Tarefa desconhecida: {args.task}.")
        report = build_report(graph, args.task)

        args.output.mkdir(parents=True, exist_ok=True)
        if report["status"] != "valid_dag":
            diagnostic_path = args.output / "cycle_diagnostic.json"
            diagnostic_path.write_text(report_json(report), encoding="utf-8")
            print(f"Ciclo detectado: {diagnostic_path}")
            print("Planejamento bloqueado. Nenhum CSV novo gerado.")
            return 2

        report_path = args.output / "analysis.json"
        report_path.write_text(report_json(report), encoding="utf-8")
        print(f"Relatório JSON: {report_path}")
        csv_path = args.output / "impact.csv"
        csv_path.write_text(impact_csv(graph, args.task), encoding="utf-8")
        print(f"Relatório CSV: {csv_path}")
    except (OSError, MetadataError) as exc:
        parser.exit(1, f"Erro: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
