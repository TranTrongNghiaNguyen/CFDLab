# src/cfdlab/cad_backend/build123d_backend.py

"""
Backward compatibility for the legacy Build123d backend import.

Deprecated:
    from cfdlab.cad_backend.build123d_backend import Build123dBackend

Preferred:
    from cfdlab.cad_backend.build123d.backend import Build123dBackend
"""

from cfdlab.cad_backend.build123d.backend import Build123dBackend

__all__ = [
    "Build123dBackend",
]