"""Workflow validation."""

from __future__ import annotations

from abc import ABC, abstractmethod

from cfdlab.backends.descriptor import BackendDescriptor
from cfdlab.workflow.model import CFDWorkflow


class WorkflowValidator(ABC):
    """Validate workflow compatibility."""

    @abstractmethod
    def validate(
        self,
        workflow: CFDWorkflow,
        backend: BackendDescriptor,
    ) -> None:
        """Validate a workflow."""