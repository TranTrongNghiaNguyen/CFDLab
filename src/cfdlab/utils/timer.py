"""
Timing utilities for CFDLab.
"""

from time import perf_counter


class Timer:
    """
    Context manager for timing code execution.

    Example
    -------
    >>> with Timer("Mesh Generation"):
    ...     generate_mesh()
    """

    def __init__(self, name: str = "Execution"):
        self.name = name

    def __enter__(self):
        self.start = perf_counter()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        end = perf_counter()
        elapsed = end - self.start

        print(f"[TIMER] {self.name}: {elapsed:.3f} s")
