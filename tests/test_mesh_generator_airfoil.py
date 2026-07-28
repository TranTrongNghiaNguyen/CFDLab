from cfdlab.geometry import Airfoil
from cfdlab.mesh import MeshGenerator


def test_generate_mesh_from_airfoil():

    airfoil = Airfoil.naca("2412")

    generator = MeshGenerator()

    mesh = generator.generate(airfoil)

    assert mesh.name == "gmsh_mesh"

    assert mesh.nodes.ndim == 2
    assert mesh.nodes.shape[1] == 3

    assert mesh.elements.ndim == 2

    # Với một airfoil hợp lệ phải sinh được ít nhất một node
    assert mesh.nodes.shape[0] > 0