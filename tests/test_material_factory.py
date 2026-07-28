"""Tests for material factory."""

from cfdlab.material.factory import MaterialFactory
from cfdlab.material.model import MaterialModel
from uuid import UUID


def test_create_material_returns_material_model() -> None:
    """Factory should create a MaterialModel."""

    material = MaterialFactory.create()

    assert isinstance(material, MaterialModel)


def test_material_model_has_unique_id() -> None:
    """MaterialModel should have a unique UUID."""

    from cfdlab.material.model import MaterialModel

    material = MaterialModel()

    assert isinstance(UUID(material.id), UUID)