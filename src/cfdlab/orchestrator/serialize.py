"""Minimal TOML writer for saving live parameters back to a project file.

The standard library ships ``tomllib`` for reading but no writer. This module
serializes the small subset of TOML that CFDLab project files use: nested
tables of strings, numbers, booleans, and arrays of those scalars.
"""

from __future__ import annotations

from typing import Any


class TomlSerializationError(ValueError):
    pass


def _scalar(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int) or isinstance(value, float):
        return repr(value)
    if isinstance(value, str):
        escaped = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    raise TomlSerializationError(f"Cannot serialize value of type {type(value).__name__}.")


def _array(values: list[Any]) -> str:
    return "[" + ", ".join(_scalar(item) for item in values) + "]"


def _value(value: Any) -> str:
    if isinstance(value, list):
        return _array(value)
    return _scalar(value)


def _emit(table: dict[str, Any], header: str, lines: list[str]) -> None:
    scalars = {key: item for key, item in table.items() if not isinstance(item, dict)}
    tables = {key: item for key, item in table.items() if isinstance(item, dict)}
    if header and (scalars or not tables):
        lines.append(f"[{header}]")
    for key, item in scalars.items():
        lines.append(f"{key} = {_value(item)}")
    if header and (scalars or not tables):
        lines.append("")
    for key, item in tables.items():
        _emit(item, f"{header}.{key}" if header else key, lines)


def dumps(document: dict[str, Any]) -> str:
    lines: list[str] = []
    _emit(document, "", lines)
    text = "\n".join(lines).rstrip("\n")
    return text + "\n" if text else ""
