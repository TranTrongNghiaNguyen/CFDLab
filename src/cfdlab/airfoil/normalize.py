from pathlib import Path


def normalize_airfoil_name(
    name: str,
) -> str:
    """
    Normalize an airfoil name into its canonical form.
    """

    normalized = Path(name).stem.lower()

    normalized = normalized.replace(
        "-",
        "",
    )

    normalized = normalized.replace(
        "_",
        "",
    )

    normalized = normalized.replace(
        " ",
        "",
    )

    return normalized

from pathlib import Path


def _remove_extension(
    name: str,
) -> str:
    return Path(name).stem


def _lowercase(
    name: str,
) -> str:
    return name.lower()


def _remove_separators(
    name: str,
) -> str:
    return (
        name
        .replace("-", "")
        .replace("_", "")
        .replace(" ", "")
    )


def normalize_airfoil_name(
    name: str,
) -> str:
    """
    Normalize an airfoil name into its canonical form.
    """

    name = _remove_extension(name)
    name = _lowercase(name)
    name = _remove_separators(name)

    return name