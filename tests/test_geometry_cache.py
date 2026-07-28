import pytest

from cfdlab.cad.cache import GeometryCache


# ==========================================================
# Sprint G6.1 - GeometryCache Functional
# ==========================================================

def test_create_cache():
    cache = GeometryCache()

    assert cache is not None


def test_set_and_get_value():
    cache = GeometryCache()

    cache.set("Wing", "bbox", (0, 1, 2))

    assert cache.get("Wing", "bbox") == (0, 1, 2)


def test_exists():
    cache = GeometryCache()

    cache.set("Wing", "area", 12.5)

    assert cache.exists("Wing", "area")
    assert not cache.exists("Wing", "volume")


def test_remove_value():
    cache = GeometryCache()

    cache.set("Wing", "area", 12.5)

    cache.remove("Wing", "area")

    assert not cache.exists("Wing", "area")


def test_clear_model():
    cache = GeometryCache()

    cache.set("Wing", "area", 12.5)
    cache.set("Wing", "volume", 8.4)

    cache.clear_model("Wing")

    assert not cache.exists("Wing", "area")
    assert not cache.exists("Wing", "volume")


def test_clear_cache():
    cache = GeometryCache()

    cache.set("Wing", "area", 12.5)
    cache.set("Tail", "area", 3.5)

    cache.clear()

    assert not cache.exists("Wing", "area")
    assert not cache.exists("Tail", "area")


def test_multiple_models():
    cache = GeometryCache()

    cache.set("Wing", "area", 12.5)
    cache.set("Tail", "area", 3.5)

    assert cache.get("Wing", "area") == 12.5
    assert cache.get("Tail", "area") == 3.5


def test_multiple_properties():
    cache = GeometryCache()

    cache.set("Wing", "bbox", (0, 1, 2))
    cache.set("Wing", "area", 12.5)
    cache.set("Wing", "volume", 8.4)

    assert cache.get("Wing", "bbox") == (0, 1, 2)
    assert cache.get("Wing", "area") == 12.5
    assert cache.get("Wing", "volume") == 8.4

# ==========================================================
# Sprint G6.2 - GeometryCache Robustness
# ==========================================================

def test_get_from_empty_cache():
    cache = GeometryCache()

    assert cache.get("Wing", "area") is None


def test_exists_in_empty_cache():
    cache = GeometryCache()

    assert not cache.exists("Wing", "area")


def test_remove_from_empty_cache():
    cache = GeometryCache()

    cache.remove("Wing", "area")

    assert cache.get("Wing", "area") is None


def test_clear_empty_cache():
    cache = GeometryCache()

    cache.clear()

    assert cache.get("Wing", "area") is None


def test_clear_nonexistent_model():
    cache = GeometryCache()

    cache.clear_model("Wing")

    assert cache.get("Wing", "area") is None


def test_overwrite_existing_value():
    cache = GeometryCache()

    cache.set("Wing", "area", 10.0)
    cache.set("Wing", "area", 12.5)

    assert cache.get("Wing", "area") == 12.5


def test_remove_nonexistent_key():
    cache = GeometryCache()

    cache.set("Wing", "area", 12.5)

    cache.remove("Wing", "volume")

    assert cache.get("Wing", "area") == 12.5


def test_clear_model_does_not_affect_others():
    cache = GeometryCache()

    cache.set("Wing", "area", 12.5)
    cache.set("Tail", "area", 3.5)

    cache.clear_model("Wing")

    assert cache.get("Wing", "area") is None
    assert cache.get("Tail", "area") == 3.5