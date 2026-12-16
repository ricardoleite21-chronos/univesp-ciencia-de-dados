"""Execute a comparação de políticas pela linha de comando."""

import argparse
from pathlib import Path

from .metrics import Goal, compare_policies, recommend
from .models import MAX_BYTES, WorkloadError, parse_workload
from .report import comparison_csv, schedule_csv, summary_json


def main() -> int:
    """Leia os parâmetros e exporte métricas e agendas em arquivos."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workload", type=Path, help="Carga JSON.")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--goal", choices=list(Goal), default=Goal.WAITING)
    parser.add_argument("--output", type=Path, default=Path("reports"))
    args = parser.parse_args()

    try:
        with args.workload.open("rb") as file:
            workload = parse_workload(file.read(MAX_BYTES + 1))
        results = compare_policies(workload, args.workers)
        recommendation = recommend(results, Goal(args.goal))
        args.output.mkdir(parents=True, exist_ok=True)

        (args.output / "summary.json").write_text(
            summary_json(workload, results, recommendation),
            encoding="utf-8",
        )
        (args.output / "comparison.csv").write_text(
            comparison_csv(results), encoding="utf-8"
        )
        for result in results:
            path = args.output / f"schedule_{result.policy.lower()}.csv"
            path.write_text(schedule_csv(result), encoding="utf-8")
    except (OSError, WorkloadError) as exc:
        parser.exit(1, f"Erro: {exc}\n")

    print(f"Política recomendada: {recommendation.policy}")
    print(f"Relatórios salvos em {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
