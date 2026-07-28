from cfdlab.cad.model import GeometryModel
from cfdlab.cad.repository import GeometryRepository


# ==========================================================
# Sprint G2.1 - GeometryRepository
# ==========================================================

def test_repository_creation():
    repo = GeometryRepository()

    assert repo is not None


def test_empty_repository():
    repo = GeometryRepository()

    assert repo.count() == 0


def test_add_model():
    repo = GeometryRepository()

    model = GeometryModel(name="Wing")

    repo.add(model)

    assert repo.count() == 1


def test_exists():
    repo = GeometryRepository()

    model = GeometryModel(name="Wing")

    repo.add(model)

    assert repo.exists("Wing")


def test_not_exists():
    repo = GeometryRepository()

    assert not repo.exists("Wing")


def test_get_model():
    repo = GeometryRepository()

    model = GeometryModel(name="Wing")

    repo.add(model)

    assert repo.get("Wing") is model


def test_remove_model():
    repo = GeometryRepository()

    model = GeometryModel(name="Wing")

    repo.add(model)
    repo.remove("Wing")

    assert repo.count() == 0


def test_clear_repository():
    repo = GeometryRepository()

    repo.add(GeometryModel(name="Wing"))
    repo.add(GeometryModel(name="Tail"))

    repo.clear()

    assert repo.count() == 0


def test_list_models():
    repo = GeometryRepository()

    repo.add(GeometryModel(name="Wing"))
    repo.add(GeometryModel(name="Tail"))

    names = repo.list()

    assert "Wing" in names
    assert "Tail" in names


def test_duplicate_replaces_model():
    repo = GeometryRepository()

    a = GeometryModel(name="Wing")
    b = GeometryModel(name="Wing")

    repo.add(a)
    repo.add(b)

    assert repo.count() == 1
    assert repo.get("Wing") is b


def test_get_unknown_returns_none():
    repo = GeometryRepository()

    assert repo.get("Unknown") is None


def test_remove_unknown_is_safe():
    repo = GeometryRepository()

    repo.remove("Unknown")

    assert repo.count() == 0


# ==========================================================
# Sprint G2.2 - GeometryRepository Robustness
# ==========================================================

def test_repository_instances_are_independent():
    repo1 = GeometryRepository()
    repo2 = GeometryRepository()

    repo1.add(GeometryModel(name="Wing"))

    assert repo1.count() == 1
    assert repo2.count() == 0


def test_clear_does_not_affect_other_repository():
    repo1 = GeometryRepository()
    repo2 = GeometryRepository()

    repo1.add(GeometryModel(name="Wing"))
    repo2.add(GeometryModel(name="Tail"))

    repo1.clear()

    assert repo1.count() == 0
    assert repo2.count() == 1


def test_get_returns_same_object():
    repo = GeometryRepository()

    model = GeometryModel(name="Wing")

    repo.add(model)

    assert repo.get("Wing") is model


def test_list_empty_repository():
    repo = GeometryRepository()

    assert repo.list() == []


def test_remove_one_of_many():
    repo = GeometryRepository()

    repo.add(GeometryModel(name="Wing"))
    repo.add(GeometryModel(name="Tail"))
    repo.add(GeometryModel(name="Body"))

    repo.remove("Tail")

    assert repo.count() == 2
    assert not repo.exists("Tail")


def test_count_after_multiple_operations():
    repo = GeometryRepository()

    repo.add(GeometryModel(name="A"))
    repo.add(GeometryModel(name="B"))
    repo.remove("A")
    repo.add(GeometryModel(name="C"))

    assert repo.count() == 2


def test_add_after_remove():
    repo = GeometryRepository()

    repo.add(GeometryModel(name="Wing"))
    repo.remove("Wing")
    repo.add(GeometryModel(name="Wing"))

    assert repo.count() == 1


def test_unicode_name():
    repo = GeometryRepository()

    model = GeometryModel(name="Cánh")

    repo.add(model)

    assert repo.exists("Cánh")


def test_name_with_spaces():
    repo = GeometryRepository()

    model = GeometryModel(name="Main Wing")

    repo.add(model)

    assert repo.exists("Main Wing")


def test_large_metadata():
    repo = GeometryRepository()

    metadata = {f"k{i}": i for i in range(100)}

    model = GeometryModel(
        name="Wing",
        metadata=metadata,
    )

    repo.add(model)

    assert repo.get("Wing").metadata == metadata


def test_list_after_clear():
    repo = GeometryRepository()

    repo.add(GeometryModel(name="Wing"))
    repo.clear()

    assert repo.list() == []


def test_replace_preserves_count():
    repo = GeometryRepository()

    repo.add(GeometryModel(name="Wing"))
    repo.add(GeometryModel(name="Wing"))

    assert repo.count() == 1