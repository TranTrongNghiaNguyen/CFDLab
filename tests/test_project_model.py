import pytest

from cfdlab.project.model import CFDProject


def test_project_has_uuid():
    project = CFDProject(name="Wing")

    assert isinstance(project.id, str)
    assert project.id


def test_project_default_references():
    project = CFDProject(name="Wing")

    assert project.geometry_id is None
    assert project.mesh_id is None
    assert project.physics_id is None

    assert project.material_ids == []
    assert project.boundary_ids == []
    assert project.field_ids == []


def test_set_geometry():
    project = CFDProject(name="Wing")

    project.set_geometry("geo-1")

    assert project.geometry_id == "geo-1"


def test_set_mesh():
    project = CFDProject(name="Wing")

    project.set_mesh("mesh-1")

    assert project.mesh_id == "mesh-1"


def test_set_physics():
    project = CFDProject(name="Wing")

    project.set_physics("physics-1")

    assert project.physics_id == "physics-1"


def test_add_material():
    project = CFDProject(name="Wing")

    project.add_material("mat-1")

    assert project.material_ids == ["mat-1"]


def test_add_material_is_idempotent():
    project = CFDProject(name="Wing")

    project.add_material("mat-1")
    project.add_material("mat-1")

    assert project.material_ids == ["mat-1"]


def test_remove_material():
    project = CFDProject(name="Wing")

    project.add_material("mat-1")

    project.remove_material("mat-1")

    assert project.material_ids == []


def test_remove_missing_material():
    project = CFDProject(name="Wing")

    project.remove_material("mat-1")

    assert project.material_ids == []


def test_add_boundary():
    project = CFDProject(name="Wing")

    project.add_boundary("wall")

    assert project.boundary_ids == ["wall"]


def test_remove_boundary():
    project = CFDProject(name="Wing")

    project.add_boundary("wall")

    project.remove_boundary("wall")

    assert project.boundary_ids == []


def test_add_field():
    project = CFDProject(name="Wing")

    project.add_field("pressure")

    assert project.field_ids == ["pressure"]


def test_remove_field():
    project = CFDProject(name="Wing")

    project.add_field("pressure")

    project.remove_field("pressure")

    assert project.field_ids == []


from cfdlab.project.model import CFDProject


def test_cannot_assign_mesh_before_geometry():
    project = CFDProject(name="Demo")

    with pytest.raises(ValueError):
        project.generate_mesh("mesh")


def test_cannot_assign_physics_before_mesh():
    project = CFDProject(name="Demo")
    project.import_geometry("geometry")

    with pytest.raises(ValueError):
        project.configure_physics("physics")


def test_cannot_assign_solver_before_physics():
    project = CFDProject(name="Demo")
    project.import_geometry("geometry")
    project.generate_mesh("mesh")

    with pytest.raises(ValueError):
        project.configure_solver("solver")


def test_project_workflow():
    project = CFDProject(name="Demo")

    project.import_geometry("geometry")
    project.generate_mesh("mesh")
    project.configure_physics("physics")
    project.configure_solver("solver")
    project.collect_results("results")

    assert project.geometry_id == "geometry"
    assert project.mesh_id == "mesh"
    assert project.physics_id == "physics"
    assert project.solver_id == "solver"
    assert project.results_id == "results"