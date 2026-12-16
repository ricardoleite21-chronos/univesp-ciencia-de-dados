"""Modelos e validação dos metadados de entrada."""

import json
import math
import re
from dataclasses import dataclass

MAX_TASKS = 150
MAX_EDGES = 1000
MAX_BYTES = 1_000_000
TASK_ID_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,47}")


class MetadataError(ValueError):
    """Indique metadados ausentes, inválidos ou inconsistentes."""


@dataclass(frozen=True)
class Task:
    """Represente uma tarefa e os seus predecessores imediatos."""

    task_id: str
    name: str
    duration_minutes: float
    dependencies: tuple[str, ...]
    owner: str


@dataclass(frozen=True)
class Pipeline:
    """Represente um pipeline identificado e suas tarefas."""

    name: str
    tasks: tuple[Task, ...]


def _text(value: object, field: str, max_length: int = 120) -> str:
    """Valide um campo textual obrigatório e devolva seu valor limpo."""
    if not isinstance(value, str) or not value.strip():
        raise MetadataError(f"{field}: informe um texto não vazio.")
    if len(value.strip()) > max_length:
        raise MetadataError(f"{field}: limite de {max_length} caracteres.")
    if any(ord(character) < 32 for character in value):
        raise MetadataError(f"{field}: caracteres de controle inválidos.")
    return value.strip()


def _parse_task(raw: object, index: int) -> Task:
    """Valide tipos, identificador, duração e dependências da tarefa."""
    prefix = f"tasks[{index}]"
    if not isinstance(raw, dict):
        raise MetadataError(f"{prefix}: esperado um objeto JSON.")

    task_id = raw.get("id")
    if not isinstance(task_id, str) or not TASK_ID_PATTERN.fullmatch(task_id):
        raise MetadataError(f"{prefix}.id: use 1 a 48 caracteres válidos.")

    duration = raw.get("duration_minutes")
    if (
        isinstance(duration, bool)
        or not isinstance(duration, (int, float))
        or duration < 0
        or duration > 10_080
        or not math.isfinite(duration)
    ):
        raise MetadataError(
            f"{task_id}: duração deve estar entre 0 e 10080 minutos."
        )

    dependencies = raw.get("dependencies")
    if not isinstance(dependencies, list):
        raise MetadataError(f"{task_id}: dependencies deve ser uma lista.")
    if any(
        not isinstance(value, str) or not TASK_ID_PATTERN.fullmatch(value)
        for value in dependencies
    ):
        raise MetadataError(
            f"{task_id}: identificador de dependência inválido."
        )
    if len(dependencies) != len(set(dependencies)):
        raise MetadataError(f"{task_id}: dependências duplicadas.")

    return Task(
        task_id=task_id,
        name=_text(raw.get("name"), f"{task_id}.name"),
        duration_minutes=float(duration),
        dependencies=tuple(dependencies),
        owner=_text(raw.get("owner", "Não informado"), f"{task_id}.owner"),
    )


def parse_pipeline(payload: bytes) -> Pipeline:
    """Converta JSON UTF-8 em metadados validados.

    Ciclos são preservados para diagnóstico. Referências inexistentes
    e identificadores duplicados impedem a construção válida do grafo.
    """
    if len(payload) > MAX_BYTES:
        raise MetadataError("Arquivo excede o limite de 1 MB.")

    try:
        raw = json.loads(payload.decode("utf-8-sig"))
    except (ValueError, RecursionError) as exc:
        raise MetadataError("JSON inválido ou codificação incorreta.") from exc

    if not isinstance(raw, dict):
        raise MetadataError("O JSON deve conter um objeto na raiz.")

    name = _text(raw.get("pipeline"), "pipeline")
    raw_tasks = raw.get("tasks")
    if not isinstance(raw_tasks, list) or not 1 <= len(raw_tasks) <= MAX_TASKS:
        raise MetadataError(f"Informe entre 1 e {MAX_TASKS} tarefas.")

    tasks = tuple(
        _parse_task(raw_task, index)
        for index, raw_task in enumerate(raw_tasks)
    )
    ids = {task.task_id for task in tasks}

    if len(ids) != len(tasks):
        raise MetadataError("Identificadores de tarefas duplicados.")
    if sum(len(task.dependencies) for task in tasks) > MAX_EDGES:
        raise MetadataError(f"Limite de {MAX_EDGES} dependências excedido.")

    for task in tasks:
        missing = set(task.dependencies) - ids
        if missing:
            raise MetadataError(
                f"{task.task_id}: dependências inexistentes: "
                f"{', '.join(sorted(missing))}."
            )

    return Pipeline(name=name, tasks=tasks)
