from cfdlab.airfoil.normalize import (
    normalize_airfoil_name,
)

# ==========================================================
# Sprint 1 - Normalize Airfoil Name
# ==========================================================


def test_normalize_lowercase():
    assert (
        normalize_airfoil_name(
            "naca2412.dat"
        )
        ==
        "naca2412"
    )


def test_normalize_uppercase():
    assert (
        normalize_airfoil_name(
            "NACA2412.dat"
        )
        ==
        "naca2412"
    )


def test_normalize_uppercase_extension():
    assert (
        normalize_airfoil_name(
            "NACA2412.DAT"
        )
        ==
        "naca2412"
    )


def test_normalize_mixed_case():
    assert (
        normalize_airfoil_name(
            "nAcA2412.dAt"
        )
        ==
        "naca2412"
    )


def test_normalize_no_extension():
    assert (
        normalize_airfoil_name(
            "NACA2412"
        )
        ==
        "naca2412"
    )


def test_normalize_repeatability():
    assert (
        normalize_airfoil_name(
            "NACA2412.DAT"
        )
        ==
        normalize_airfoil_name(
            "NACA2412.DAT"
        )
    )


def test_normalize_returns_str():
    assert isinstance(
        normalize_airfoil_name(
            "NACA2412.dat"
        ),
        str,
    )


def test_normalize_identity():
    value = normalize_airfoil_name(
        "NACA2412.dat"
    )

    assert value == "naca2412"


def test_normalize_empty():
    assert (
        normalize_airfoil_name("")
        ==
        ""
    )


def test_normalize_path():
    assert (
        normalize_airfoil_name(
            "/tmp/NACA2412.dat"
        )
        ==
        "naca2412"
    )

# ==========================================================
# Sprint 2 - Canonical Names
# ==========================================================


def test_normalize_dash():
    assert (
        normalize_airfoil_name(
            "NACA-2412.dat"
        )
        ==
        "naca2412"
    )


def test_normalize_underscore():
    assert (
        normalize_airfoil_name(
            "NACA_2412.dat"
        )
        ==
        "naca2412"
    )


def test_normalize_space():
    assert (
        normalize_airfoil_name(
            "NACA 2412.dat"
        )
        ==
        "naca2412"
    )


def test_normalize_dash_uppercase():
    assert (
        normalize_airfoil_name(
            "NACA-2412.DAT"
        )
        ==
        "naca2412"
    )


def test_normalize_mixed():
    assert (
        normalize_airfoil_name(
            "NaCa_24-12.dAt"
        )
        ==
        "naca2412"
    )


def test_normalize_repeatability_pipeline():
    value = normalize_airfoil_name(
        "NaCa_24-12.DAT"
    )

    assert value == "naca2412"


def test_normalize_no_separators():
    assert (
        normalize_airfoil_name(
            "naca2412"
        )
        ==
        "naca2412"
    )


def test_normalize_multiple_spaces():
    assert (
        normalize_airfoil_name(
            "NACA   2412.dat"
        )
        ==
        "naca2412"
    )


def test_normalize_multiple_separators():
    assert (
        normalize_airfoil_name(
            "NACA-_ 2412.dat"
        )
        ==
        "naca2412"
    )


def test_normalize_returns_canonical():
    value = normalize_airfoil_name(
        "NACA-_ 2412.DAT"
    )

    assert value == "naca2412"