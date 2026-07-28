"""
NACA airfoil generators.

References
----------
1. Jacobs, Ward, Pinkerton.
   NACA Report No. 460 (1933).

2. Abbott, I. H., and von Doenhoff, A. E.
   Theory of Wing Sections.
"""

from __future__ import annotations

import numpy as np


def cosine_spacing(
    n_points: int,
) -> np.ndarray:
    """
    Generate cosine-spaced x coordinates.
    """

    if n_points < 2:
        raise ValueError("n_points must be at least 2.")

    beta = np.linspace(
        0.0,
        np.pi,
        n_points,
    )

    return 0.5 * (1.0 - np.cos(beta))


def thickness_distribution(
    x: np.ndarray,
    t: float,
) -> np.ndarray:
    """
    Compute the NACA thickness distribution.
    """

    if not (0.0 <= t <= 0.40):
        raise ValueError("Thickness must be between 0.0 and 0.40.")

    A0 = 0.2969
    A1 = -0.1260
    A2 = -0.3516
    A3 = 0.2843
    A4 = -0.1015

    return 5.0 * t * (A0 * np.sqrt(x) + A1 * x + A2 * x**2 + A3 * x**3 + A4 * x**4)


def camber_line(
    x: np.ndarray,
    m: float,
    p: float,
) -> np.ndarray:
    """
    Compute the NACA mean camber line.
    """

    if not (0.0 <= m <= 0.09):
        raise ValueError("Maximum camber must be between 0.0 and 0.09.")

    if not (0.0 <= p <= 0.9):
        raise ValueError("Camber position must be between 0.0 and 0.9.")

    yc = np.zeros_like(x)

    if m == 0.0:
        return yc

    left = x < p
    right = ~left

    yc[left] = m / p**2 * (2.0 * p * x[left] - x[left] ** 2)

    yc[right] = (
        m / (1.0 - p) ** 2 * ((1.0 - 2.0 * p) + 2.0 * p * x[right] - x[right] ** 2)
    )

    return yc


def camber_slope(
    x: np.ndarray,
    m: float,
    p: float,
) -> np.ndarray:
    """
    Compute the slope of the NACA mean camber line.
    """

    dyc_dx = np.zeros_like(x)

    if m == 0.0:
        return dyc_dx

    left = x < p
    right = ~left

    dyc_dx[left] = 2.0 * m / p**2 * (p - x[left])

    dyc_dx[right] = 2.0 * m / (1.0 - p) ** 2 * (p - x[right])

    return dyc_dx


def surface_coordinates(
    x: np.ndarray,
    yc: np.ndarray,
    yt: np.ndarray,
    theta: np.ndarray,
) -> tuple[
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
]:
    """
    Compute upper and lower surface coordinates.
    """

    xu = x - yt * np.sin(theta)
    yu = yc + yt * np.cos(theta)

    xl = x + yt * np.sin(theta)
    yl = yc - yt * np.cos(theta)

    return (
        xu,
        yu,
        xl,
        yl,
    )


def generate_naca4(
    code: str,
    n_points: int = 200,
) -> tuple[
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
]:
    """
    Generate a NACA 4-digit airfoil.

    Returns
    -------
    tuple
        Upper and lower surface coordinates.

        (xu, yu, xl, yl)
    """

    if len(code) != 4 or not code.isdigit():
        raise ValueError("NACA code must contain four digits.")

    m = int(code[0]) / 100.0
    p = int(code[1]) / 10.0
    t = int(code[2:]) / 100.0

    # Geometry Kernel
    x = cosine_spacing(n_points)

    yt = thickness_distribution(
        x,
        t,
    )

    yc = camber_line(
        x,
        m,
        p,
    )

    dyc_dx = camber_slope(
        x,
        m,
        p,
    )

    theta = np.arctan(dyc_dx)

    xu, yu, xl, yl = surface_coordinates(
        x,
        yc,
        yt,
        theta,
    )

    return (
        xu,
        yu,
        xl,
        yl,
    )
