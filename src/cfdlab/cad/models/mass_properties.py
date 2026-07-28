from dataclasses import dataclass

@dataclass(frozen=True)
class MassProperties:
    volume: float
    surface_area: float