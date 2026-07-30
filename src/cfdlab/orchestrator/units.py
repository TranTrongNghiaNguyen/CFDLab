"""Units and bounds for project parameters.

A parameter in a project file is a bare number, and the external program has no
way to know what the engineer meant by it. Gmsh reads a characteristic length in
whatever unit the geometry uses; SU2 reads ``AOA`` in degrees; a pressure typed
in bar reaches the solver as pascals. Nothing in either program objects, so a
unit mistake does not fail, it silently produces a wrong answer that looks
plausible.

Declaring the unit of a parameter turns that class of mistake into a message
before any program is launched:

.. code-block:: toml

    [units]
    "geometry.chord" = { unit = "m", min = 0.0 }
    "solve.aoa" = { unit = "deg", min = -20.0, max = 20.0 }
    "solve.pressure" = { unit = "Pa", min = 0.0 }

With the declaration in place a value can also be entered in any unit of the
same dimension (``set geometry.chord 250 mm``) and is converted to the project's
unit, while a value from the wrong dimension (``set geometry.chord 250 deg``) is
refused. This module performs no engineering; it only checks and converts
numbers before they are handed to an external program.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from math import pi
from typing import Any


class UnitError(ValueError):
    """Raised when a unit is unknown, mismatched, or a value is out of bounds."""


# unit -> (dimension, factor to the dimension's base unit, offset)
# The affine form is needed for temperature: 20 degC is 293.15 K, not 20 K.
_UNITS: dict[str, tuple[str, float, float]] = {
    "m": ("length", 1.0, 0.0),
    "cm": ("length", 1e-2, 0.0),
    "mm": ("length", 1e-3, 0.0),
    "in": ("length", 0.0254, 0.0),
    "ft": ("length", 0.3048, 0.0),
    "rad": ("angle", 1.0, 0.0),
    "deg": ("angle", pi / 180.0, 0.0),
    "Pa": ("pressure", 1.0, 0.0),
    "kPa": ("pressure", 1e3, 0.0),
    "MPa": ("pressure", 1e6, 0.0),
    "bar": ("pressure", 1e5, 0.0),
    "atm": ("pressure", 101325.0, 0.0),
    "K": ("temperature", 1.0, 0.0),
    "degC": ("temperature", 1.0, 273.15),
    "m/s": ("velocity", 1.0, 0.0),
    "km/h": ("velocity", 1.0 / 3.6, 0.0),
    "kn": ("velocity", 0.514444, 0.0),
    "kg/m^3": ("density", 1.0, 0.0),
    "Pa*s": ("viscosity", 1.0, 0.0),
    "s": ("time", 1.0, 0.0),
    "-": ("dimensionless", 1.0, 0.0),
}


def is_unit(token: str) -> bool:
    """Whether a token is one of the units this module understands."""

    return token in _UNITS


def dimension_of(unit: str) -> str:

    """The physical dimension a unit belongs to."""

    try:
        return _UNITS[unit][0]
    except KeyError:
        raise UnitError(f"Unknown unit '{unit}'. Known units: {', '.join(sorted(_UNITS))}.") from None


def convert(value: float, source: str, target: str) -> float:
    """Convert a number between two units of the same dimension."""

    source_dimension = dimension_of(source)
    target_dimension = dimension_of(target)
    if source_dimension != target_dimension:
        raise UnitError(f"Cannot convert {source} ({source_dimension}) to {target} ({target_dimension}).")
    if source == target:
        return float(value)
    _, source_factor, source_offset = _UNITS[source]
    _, target_factor, target_offset = _UNITS[target]
    base = float(value) * source_factor + source_offset
    return (base - target_offset) / target_factor


@dataclass(frozen=True, slots=True)
class ParameterSpec:
    """The declared unit and admissible range of one parameter."""

    path: str
    unit: str
    minimum: float | None = None
    maximum: float | None = None

    def __post_init__(self) -> None:
        dimension_of(self.unit)
        if self.minimum is not None and self.maximum is not None and self.minimum > self.maximum:
            raise UnitError(f"Parameter '{self.path}' has min above max.")

    def issue(self, value: Any) -> str | None:
        """Why this value is not acceptable, or None when it is."""

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return f"{self.path} must be a number in {self.unit}, got {value!r}."
        if self.minimum is not None and value < self.minimum:
            return f"{self.path} = {value} {self.unit} is below the declared minimum {self.minimum} {self.unit}."
        if self.maximum is not None and value > self.maximum:
            return f"{self.path} = {value} {self.unit} is above the declared maximum {self.maximum} {self.unit}."
        return None


def _spec(path: str, entry: Any) -> ParameterSpec:
    if isinstance(entry, str):
        return ParameterSpec(path, entry)
    if not isinstance(entry, Mapping):
        raise UnitError(f"Parameter '{path}' units entry must be a unit string or a table.")
    unit = entry.get("unit")
    if not isinstance(unit, str):
        raise UnitError(f"Parameter '{path}' units entry needs a 'unit' string.")
    bounds: list[float | None] = []
    for key in ("min", "max"):
        bound = entry.get(key)
        if bound is not None and (isinstance(bound, bool) or not isinstance(bound, (int, float))):
            raise UnitError(f"Parameter '{path}' '{key}' must be a number.")
        bounds.append(None if bound is None else float(bound))
    return ParameterSpec(path, unit, bounds[0], bounds[1])


def _lookup(parameters: Mapping[str, Any], path: str) -> Any:
    value: Any = parameters
    for part in path.split("."):
        if not isinstance(value, Mapping) or part not in value:
            return None
        value = value[part]
    return value


@dataclass(frozen=True, slots=True)
class ParameterUnits:
    """The project's ``[units]`` declarations, or an empty set of them.

    Declaring units is optional: a project that omits the section keeps working
    exactly as before, and only the parameters that are declared get checked.
    """

    specs: Mapping[str, ParameterSpec]

    @property
    def declared(self) -> tuple[str, ...]:
        return tuple(sorted(self.specs))

    def spec(self, path: str) -> ParameterSpec | None:
        return self.specs.get(path)

    def issues(self, parameters: Mapping[str, Any]) -> list[str]:
        """Every out-of-range or non-numeric declared parameter.

        A declared parameter that is absent from the project is reported too: it
        means the command template will fail to render, or worse, that the
        declaration refers to a path that was renamed and is no longer checked.
        """

        found: list[str] = []
        for path in self.declared:
            value = _lookup(parameters, path)
            if value is None:
                found.append(f"{path} is declared in [units] but not set in [parameters].")
                continue
            issue = self.specs[path].issue(value)
            if issue is not None:
                found.append(issue)
        return found

    def coerce(self, path: str, value: Any, unit: str | None) -> Any:
        """Return the value expressed in the parameter's declared unit.

        Without a declaration a unit cannot be honoured, so supplying one is an
        error rather than something to ignore silently.
        """

        spec = self.specs.get(path)
        if unit is None:
            return value
        if spec is None:
            raise UnitError(f"Parameter '{path}' has no [units] declaration, so '{unit}' cannot be interpreted.")
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise UnitError(f"Parameter '{path}' needs a number to convert from {unit}.")
        return convert(float(value), unit, spec.unit)


def build_units(document: Mapping[str, Any]) -> ParameterUnits:
    """Parse the optional ``[units]`` table of a project document."""

    section = document.get("units", {})
    if not isinstance(section, Mapping):
        raise UnitError("'units' must be a TOML table of parameter paths.")
    return ParameterUnits({str(path): _spec(str(path), entry) for path, entry in section.items()})
