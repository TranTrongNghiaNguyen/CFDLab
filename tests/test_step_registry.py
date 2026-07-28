"""Tests for step registry."""

import pytest

from cfdlab.application import NoOpStepHandler
from cfdlab.application import StepRegistry


def test_register_and_get_handler():

    registry = StepRegistry()

    handler = NoOpStepHandler()

    registry.register("mesh", handler)

    assert registry.has("mesh")
    assert registry.get("mesh") is handler


def test_registry_unknown_step():

    registry = StepRegistry()

    with pytest.raises(ValueError):
        registry.get("solve")