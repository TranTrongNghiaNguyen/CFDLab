# src/cfdlab/cad_backend/workflow.py

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from typing import Any, TYPE_CHECKING

from .command import CADCommand

if TYPE_CHECKING:
    from .session import CADSession


@dataclass(slots=True)
class CADWorkflow:
    """
    Một workflow gồm các lời gọi API CAD.

    Workflow chỉ lưu thứ tự thực hiện.
    Không biết backend CAD nào sẽ chạy nó.
    """

    commands: list[CADCommand] = field(default_factory=list)

    def add(self, command: CADCommand) -> CADCommand:
        """
        Thêm một CADCommand vào workflow.

        Returns
        -------
        CADCommand
            Chính đối tượng vừa thêm để có thể chain nếu cần.
        """
        self.commands.append(command)
        return command

    def extend(self, commands: Iterable[CADCommand]) -> None:
        """
        Thêm nhiều CADCommand.
        """
        self.commands.extend(commands)

    def clear(self) -> None:
        """
        Xóa toàn bộ workflow.
        """
        self.commands.clear()

    def run(self, session: CADSession) -> list[Any]:
        """
        Thực thi tuần tự toàn bộ command trên một session.
        """

        return [
            session.execute(command)
            for command in self.commands
        ]

    def __len__(self) -> int:
        return len(self.commands)

    def __iter__(self) -> Iterator[CADCommand]:
        return iter(self.commands)

    def __getitem__(self, index: int) -> CADCommand:
        return self.commands[index]
