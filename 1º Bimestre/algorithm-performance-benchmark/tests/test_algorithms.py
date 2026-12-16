"""Testes de comportamento dos algoritmos."""

import random
import unittest

from algorithm_benchmark.algorithms import (
    binary_search,
    insertion_sort,
    linear_search,
    merge_sort,
    selection_sort,
)


class SearchTests(unittest.TestCase):
    """Verifique buscas com entradas representativas e casos-limite."""

    def test_empty(self) -> None:
        for algorithm in (linear_search, binary_search):
            with self.subTest(algorithm=algorithm.__name__):
                self.assertEqual(algorithm([], 1), -1)

    def test_first_middle_last_and_absent(self) -> None:
        values = [-5, 0, 10, 15, 30]
        for algorithm in (linear_search, binary_search):
            for target, expected in ((-5, 0), (10, 2), (30, 4), (11, -1)):
                with self.subTest(algorithm=algorithm.__name__, target=target):
                    self.assertEqual(algorithm(values, target), expected)

    def test_duplicates(self) -> None:
        values = [1, 2, 2, 2, 4]
        self.assertEqual(linear_search(values, 2), 1)
        result = binary_search(values, 2)
        self.assertIn(result, (1, 2, 3))
        self.assertEqual(values[result], 2)

    def test_linear_search_unsorted(self) -> None:
        self.assertEqual(linear_search([4, 1, 8], 1), 1)


class SortTests(unittest.TestCase):
    """Compare as ordenações com a referência sorted do Python."""

    def test_edge_cases_and_non_mutation(self) -> None:
        cases = (
            [],
            [1],
            [2, 1],
            [1, 2, 3],
            [3, 2, 1],
            [0, -3, 5, -3, 0],
            [7, 7, 7],
        )

        for algorithm in (selection_sort, insertion_sort, merge_sort):
            for values in cases:
                with self.subTest(algorithm=algorithm.__name__, values=values):
                    original = values.copy()
                    result = algorithm(values)
                    self.assertEqual(result, sorted(original))
                    self.assertEqual(values, original)
                    self.assertIsNot(result, values)

    def test_reproducible_random_inputs(self) -> None:
        rng = random.Random(42)
        for size in (3, 10, 50):
            values = [rng.randrange(-50, 51) for _ in range(size)]
            for algorithm in (selection_sort, insertion_sort, merge_sort):
                with self.subTest(algorithm=algorithm.__name__, size=size):
                    self.assertEqual(algorithm(values), sorted(values))


if __name__ == "__main__":
    unittest.main()
