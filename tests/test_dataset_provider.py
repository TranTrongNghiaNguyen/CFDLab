"""
Tests for DatasetProvider.
"""

from abc import ABC

from cfdlab.airfoil.providers.provider import (
    DatasetProvider,
)

# ==========================================================
# Sprint 1 - DatasetProvider Tests
# ==========================================================


def test_provider_is_abc():
    assert issubclass(
        DatasetProvider,
        ABC,
    )


def test_provider_type():
    assert isinstance(
        DatasetProvider,
        type,
    )


def test_provider_name():
    assert (
        DatasetProvider.__name__
        == "DatasetProvider"
    )


def test_provider_module():
    assert (
        DatasetProvider.__module__
        == "cfdlab.airfoil.providers.provider"
    )


def test_provider_docstring():
    assert (
        DatasetProvider.__doc__
        is not None
    )


def test_provider_repeatability():
    DatasetProvider

    DatasetProvider


def test_provider_identity():
    provider = DatasetProvider

    assert provider is DatasetProvider


def test_provider_subclass():
    class DummyProvider(
        DatasetProvider,
    ):
        pass

    assert issubclass(
        DummyProvider,
        DatasetProvider,
    )


def test_provider_mro():
    assert (
        DatasetProvider.__mro__[1]
        is ABC
    )


def test_provider_not_none():
    assert DatasetProvider is not None