from cfdlab.cad.model import GeometryModel


# ==========================================================
# Sprint G1 - GeometryModel
# ==========================================================


def test_creation():
    model = GeometryModel()

    assert model is not None


def test_name_default():
    model = GeometryModel()

    assert model.name == ""


def test_source_default():
    model = GeometryModel()

    assert model.source == ""


def test_metadata_default():
    model = GeometryModel()

    assert model.metadata == {}


def test_geometry_default():
    model = GeometryModel()

    assert model.geometry is None


def test_name_assignment():
    model = GeometryModel(
        name="wing",
    )

    assert model.name == "wing"


def test_source_assignment():
    model = GeometryModel(
        source="STEP",
    )

    assert model.source == "STEP"


def test_metadata_assignment():
    metadata = {
        "author": "Nghia",
    }

    model = GeometryModel(
        metadata=metadata,
    )

    assert model.metadata is metadata


def test_geometry_assignment():
    geometry = object()

    model = GeometryModel(
        geometry=geometry,
    )

    assert model.geometry is geometry


def test_multiple_instances():
    a = GeometryModel()
    b = GeometryModel()

    assert a is not b


# ==========================================================
# Sprint G1.2
# ==========================================================

def test_name_can_be_updated():
    model = GeometryModel()

    model.name = "Wing"

    assert model.name == "Wing"


def test_source_can_be_updated():
    model = GeometryModel()

    model.source = "STEP"

    assert model.source == "STEP"


def test_metadata_can_be_updated():
    model = GeometryModel()

    model.metadata["author"] = "Nghia"

    assert model.metadata["author"] == "Nghia"


def test_metadata_is_independent():
    a = GeometryModel()
    b = GeometryModel()

    a.metadata["x"] = 1

    assert "x" not in b.metadata


def test_geometry_can_be_replaced():
    model = GeometryModel()

    g1 = object()
    g2 = object()

    model.geometry = g1
    model.geometry = g2

    assert model.geometry is g2


def test_empty_name_allowed():
    model = GeometryModel(name="")

    assert model.name == ""


def test_empty_source_allowed():
    model = GeometryModel(source="")

    assert model.source == ""


def test_metadata_accepts_multiple_entries():
    model = GeometryModel()

    model.metadata["author"] = "Nghia"
    model.metadata["version"] = "1.0"

    assert len(model.metadata) == 2


def test_geometry_default_is_none():
    model = GeometryModel()

    assert model.geometry is None


def test_model_instances_are_independent():
    a = GeometryModel(name="Wing")
    b = GeometryModel(name="Fuselage")

    assert a.name != b.name


# ==========================================================
# Sprint G1.3 - Serialization
# ==========================================================

def test_to_dict_returns_dictionary():
    model = GeometryModel()

    data = model.to_dict()

    assert isinstance(data, dict)


def test_to_dict_contains_name():
    model = GeometryModel(name="Wing")

    data = model.to_dict()

    assert data["name"] == "Wing"


def test_to_dict_contains_source():
    model = GeometryModel(source="STEP")

    data = model.to_dict()

    assert data["source"] == "STEP"


def test_to_dict_contains_metadata():
    metadata = {"author": "Nghia"}

    model = GeometryModel(metadata=metadata)

    data = model.to_dict()

    assert data["metadata"] == metadata


def test_to_dict_does_not_include_geometry():
    model = GeometryModel(
        geometry=object(),
    )

    data = model.to_dict()

    assert "geometry" not in data


def test_from_dict_name():
    model = GeometryModel.from_dict(
        {
            "name": "Wing",
        }
    )

    assert model.name == "Wing"


def test_from_dict_source():
    model = GeometryModel.from_dict(
        {
            "source": "STEP",
        }
    )

    assert model.source == "STEP"


def test_from_dict_metadata():
    metadata = {"author": "Nghia"}

    model = GeometryModel.from_dict(
        {
            "metadata": metadata,
        }
    )

    assert model.metadata == metadata


def test_round_trip():
    original = GeometryModel(
        name="Wing",
        source="STEP",
        metadata={"version": 1},
    )

    restored = GeometryModel.from_dict(
        original.to_dict()
    )

    assert restored.name == original.name
    assert restored.source == original.source
    assert restored.metadata == original.metadata


def test_from_dict_defaults():
    model = GeometryModel.from_dict({})

    assert model.name == ""
    assert model.source == ""
    assert model.metadata == {}
    assert model.geometry is None