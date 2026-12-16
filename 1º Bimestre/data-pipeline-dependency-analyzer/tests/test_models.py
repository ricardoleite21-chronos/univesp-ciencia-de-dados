"""Testes de validação dos metadados."""

import json

import pytest

from pipeline_analyzer.models import MAX_BYTES, MetadataError, parse_pipeline


def task(task_id: str, dependencies: list[str] | None = None) -> dict:
    """Crie uma tarefa mínima para os testes."""
    return {
        "id": task_id,
        "name": task_id,
        "duration_minutes": 5,
        "dependencies": dependencies or [],
    }


def encode(tasks: list[dict]) -> bytes:
    """Serializar um pipeline de teste."""
    return json.dumps({"pipeline": "Teste", "tasks": tasks}).encode()


def test_valid_pipeline() -> None:
    pipeline = parse_pipeline(encode([task("a"), task("b", ["a"])]))
    assert pipeline.tasks[1].dependencies == ("a",)
    assert pipeline.tasks[0].owner == "Não informado"


@pytest.mark.parametrize(
    "payload",
    [b"{}", b"invalid", b"[]", b"\xff", b" " * (MAX_BYTES + 1)],
)
def test_invalid_payload(payload: bytes) -> None:
    with pytest.raises(MetadataError):
        parse_pipeline(payload)


@pytest.mark.parametrize(
    "tasks",
    [
        [],
        [task("a"), task("a")],
        [task("b", ["missing"])],
        [task("a"), task("b", ["a", "a"])],
        [task("-invalid")],
        [task("a") | {"duration_minutes": -1}],
        [task("a") | {"duration_minutes": float("nan")}],
        [task("a") | {"duration_minutes": True}],
        [task("a") | {"dependencies": "a"}],
        [task("a") | {"name": ""}],
    ],
)
def test_invalid_task_metadata(tasks: list[dict]) -> None:
    with pytest.raises(MetadataError):
        parse_pipeline(encode(tasks))


def test_cycles_are_preserved_for_diagnosis() -> None:
    pipeline = parse_pipeline(encode([task("a", ["a"])]))
    assert pipeline.tasks[0].dependencies == ("a",)
