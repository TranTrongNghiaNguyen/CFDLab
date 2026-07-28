# src/cfdlab/application/execution/task.py

from __future__ import annotations

from abc import ABC
from abc import abstractmethod


class ExecutionTask(ABC):
    """
    Immutable description of one execution unit.

    A task contains only execution data.
    It never performs execution itself.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Human readable task name.
        """

    @abstractmethod
    def validate(self) -> None:
        """
        Validate task configuration.
        """