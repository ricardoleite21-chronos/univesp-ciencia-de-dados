"""Testes de integração do benchmark e da exportação CSV."""

import csv
import tempfile
import unittest
from pathlib import Path

from algorithm_benchmark.benchmark import (
    run_benchmark,
    sorting_scenarios,
    write_csv,
)


class BenchmarkTests(unittest.TestCase):
    """Verifique reprodutibilidade, métricas e persistência."""

    def test_same_seed_generates_same_data(self) -> None:
        self.assertEqual(sorting_scenarios(20, 42), sorting_scenarios(20, 42))

    def test_invalid_size(self) -> None:
        for sizes in ([], [0], [-1]):
            with self.subTest(sizes=sizes):
                with self.assertRaises(ValueError):
                    run_benchmark(sizes)

    def test_invalid_measurement_parameters(self) -> None:
        with self.assertRaises(ValueError):
            run_benchmark([2], repetitions=0)
        with self.assertRaises(ValueError):
            run_benchmark([2], search_calls=0)

    def test_benchmark_csv(self) -> None:
        results = run_benchmark([4], repetitions=2, search_calls=3)

        # 2 buscas x 4 cenários + 3 ordenações x 4 cenários = 20.
        self.assertEqual(len(results), 20)

        for result in results:
            self.assertGreaterEqual(result.median_us, 0)
            self.assertLessEqual(result.minimum_us, result.median_us)
            self.assertLessEqual(result.median_us, result.maximum_us)
            self.assertGreaterEqual(result.peak_kib, 0)

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nested" / "benchmark.csv"
            write_csv(results, path)
            with path.open(encoding="utf-8", newline="") as file:
                rows = list(csv.DictReader(file))

            self.assertEqual(len(rows), 20)
            self.assertIn("median_us", rows[0])
            self.assertIn("peak_kib", rows[0])


if __name__ == "__main__":
    unittest.main()
