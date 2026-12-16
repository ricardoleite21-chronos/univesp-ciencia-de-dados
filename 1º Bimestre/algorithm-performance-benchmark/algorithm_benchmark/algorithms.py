"""Implementações didáticas dos algoritmos estudados em COM100.

As buscas não alteram a entrada. As ordenações devolvem uma nova lista.
"""

from collections.abc import Sequence


def linear_search(values: Sequence[int], target: int) -> int:
    """Retorne o primeiro índice do alvo ou -1 se ele não existir.

    Tempo: O(n) no pior caso. Espaço auxiliar: O(1).
    """
    for index, value in enumerate(values):
        if value == target:
            return index
    return -1


def binary_search(values: Sequence[int], target: int) -> int:
    """Retorne um índice do alvo ou -1, em uma sequência ordenada.

    A entrada deve estar em ordem crescente. Havendo duplicatas, qualquer
    índice correspondente pode ser retornado.

    Tempo: O(log n) no pior caso. Espaço auxiliar: O(1).
    """
    left = 0
    right = len(values) - 1

    while left <= right:
        middle = (left + right) // 2

        if values[middle] == target:
            return middle

        # Descarte a metade que não pode conter o alvo.
        if values[middle] < target:
            left = middle + 1
        else:
            right = middle - 1

    return -1


def selection_sort(values: Sequence[int]) -> list[int]:
    """Ordene uma cópia selecionando o menor elemento restante.

    Tempo: O(n²), inclusive no melhor caso.
    Espaço: O(n) para a cópia; O(1) adicional na ordenação.
    """
    result = list(values)

    for index in range(len(result) - 1):
        min_index = index

        for candidate in range(index + 1, len(result)):
            if result[candidate] < result[min_index]:
                min_index = candidate

        # Posicione o menor elemento na fronteira da região ordenada.
        result[index], result[min_index] = (
            result[min_index],
            result[index],
        )

    return result


def insertion_sort(values: Sequence[int]) -> list[int]:
    """Ordene uma cópia inserindo cada item na região já ordenada.

    Tempo: O(n) no melhor caso; O(n²) no caso médio e pior caso.
    Espaço: O(n) para a cópia; O(1) adicional na ordenação.
    """
    result = list(values)

    for index in range(1, len(result)):
        current = result[index]
        previous = index - 1

        # Desloque elementos maiores para abrir espaço ao item atual.
        while previous >= 0 and result[previous] > current:
            result[previous + 1] = result[previous]
            previous -= 1

        result[previous + 1] = current

    return result


def merge_sort(values: Sequence[int]) -> list[int]:
    """Ordene uma cópia por divisão recursiva e mesclagem.

    Tempo: O(n log n). Espaço auxiliar de pico: O(n),
    além de O(log n) quadros na pilha recursiva.
    """
    if len(values) <= 1:
        return list(values)

    middle = len(values) // 2
    left = merge_sort(values[:middle])
    right = merge_sort(values[middle:])

    return _merge(left, right)


def _merge(left: list[int], right: list[int]) -> list[int]:
    """Combine duas listas ordenadas preservando a ordem crescente."""
    result: list[int] = []
    left_index = 0
    right_index = 0

    while left_index < len(left) and right_index < len(right):
        # Em caso de empate, preserve a ordem relativa da metade esquerda.
        if left[left_index] <= right[right_index]:
            result.append(left[left_index])
            left_index += 1
        else:
            result.append(right[right_index])
            right_index += 1

    result.extend(left[left_index:])
    result.extend(right[right_index:])

    return result
