"""Tests for client wire bounds on memory.set versus unbounded internal MemorySetInput."""

from __future__ import annotations

import pydantic
import pytest

from server.memory.api.models_crud import (
    MAX_MEMORY_KEY_CHARS,
    MemorySetInput,
    MemorySetRequest,
)
from server.memory.api.models_import import (
    MAX_IMPORT_TAG_CHARS,
    MAX_IMPORT_TAGS,
    MAX_IMPORT_TRACE_CHARS,
)
from server.memory.api.ops_crud import memory_set

_BASE = {"org": "o", "namespace": "ns", "agent": "a", "memory_key": "k", "value": "v"}


def test_memory_set_op_uses_bounded_request_model() -> None:
    assert memory_set.input_model is MemorySetRequest


def test_memory_set_request_accepts_values_at_bounds() -> None:
    req = MemorySetRequest(
        **_BASE
        | {
            "memory_key": "k" * MAX_MEMORY_KEY_CHARS,
            "tags": ["t" * MAX_IMPORT_TAG_CHARS] * MAX_IMPORT_TAGS,
            "entities": ["e" * MAX_IMPORT_TAG_CHARS] * MAX_IMPORT_TAGS,
            "source_trace": "s" * MAX_IMPORT_TRACE_CHARS,
        }
    )
    assert len(req.memory_key) == MAX_MEMORY_KEY_CHARS
    assert len(req.tags) == MAX_IMPORT_TAGS
    assert len(req.entities) == MAX_IMPORT_TAGS
    assert len(req.source_trace) == MAX_IMPORT_TRACE_CHARS


@pytest.mark.parametrize(
    "override",
    [
        {"memory_key": "k" * (MAX_MEMORY_KEY_CHARS + 1)},
        {"tags": ["t"] * (MAX_IMPORT_TAGS + 1)},
        {"tags": ["t" * (MAX_IMPORT_TAG_CHARS + 1)]},
        {"entities": ["e"] * (MAX_IMPORT_TAGS + 1)},
        {"entities": ["e" * (MAX_IMPORT_TAG_CHARS + 1)]},
        {"source_trace": "s" * (MAX_IMPORT_TRACE_CHARS + 1)},
    ],
)
def test_memory_set_request_rejects_oversized_fields(override: dict[str, object]) -> None:
    with pytest.raises(pydantic.ValidationError):
        MemorySetRequest(**(_BASE | override))


def test_internal_memory_set_input_remains_unbounded() -> None:
    inp = MemorySetInput(
        **_BASE
        | {
            "memory_key": "k" * (MAX_MEMORY_KEY_CHARS + 50),
            "tags": ["t" * (MAX_IMPORT_TAG_CHARS + 50)] * (MAX_IMPORT_TAGS + 10),
            "entities": ["e" * (MAX_IMPORT_TAG_CHARS + 50)] * (MAX_IMPORT_TAGS + 10),
            "source_trace": "s" * (MAX_IMPORT_TRACE_CHARS + 50),
        }
    )
    assert len(inp.tags) == MAX_IMPORT_TAGS + 10
