"""Workflow factory."""

from __future__ import annotations

from cfdlab.workflow.model import CFDWorkflow


class WorkflowFactory:
    """Factory for CFD workflows."""

    @staticmethod
    def create(name: str) -> CFDWorkflow:
        """Create a default CFD workflow."""

        workflow = CFDWorkflow(name=name)

        workflow.add_step("geometry")
        workflow.add_step("mesh")
        workflow.add_step("solve")
        workflow.add_step("results")

        return workflow