# src/cfdlab/cad_backend/command.py

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class ResultRef:
    """
    Tham chiếu tới kết quả của một CADCommand trước đó.

    Ví dụ:

        workflow.commands[0] -> ResultRef(0)
        workflow.commands[5] -> ResultRef(5)
    """

    index: int


@dataclass(frozen=True, slots=True)
class CADCommand:
    """
    Một lời gọi API CAD.

    ``target`` là đường dẫn thuộc tính tính từ ``session.root``,
    ví dụ ``"Features.CreateBlockBuilder"`` hoặc ``"Box"``.

    Nếu parent=None:
        lời gọi bắt đầu từ session.root

    Nếu parent=ResultRef(...):
        lời gọi bắt đầu từ object của command trước.
    """

    target: str

    args: tuple[Any, ...] = ()

    kwargs: dict[str, Any] = field(default_factory=dict)

    parent: ResultRef | None = None
