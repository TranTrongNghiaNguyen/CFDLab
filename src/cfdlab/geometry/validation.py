"""
Geometry validation utilities.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .analyzer import GeometryAnalyzer


@dataclass(slots=True)
class ValidationReport:
    """
    Geometry validation report.
    """

    valid: bool = True

    duplicate_points: bool = False

    correct_orientation: bool = True

    trailing_edge_ok: bool = True

    messages: list[str] = field(default_factory=list)

    def __repr__(
        self,
    ) -> str:

        status = "PASS" if self.valid else "FAIL"

        return (
            f"ValidationReport("
            f"status='{status}', "
            f"messages={len(self.messages)}"
            f")"
        )


class GeometryValidation:
    """
    Geometry validation algorithms.
    """

    @staticmethod
    def check_duplicate_points(
        coords,
    ) -> bool:
        """
        Check whether duplicated points exist.

        Parameters
        ----------
        coords : numpy.ndarray

        Returns
        -------
        bool
        """

        duplicates = GeometryAnalyzer.detect_duplicate_points(coords)

        return len(duplicates) == 0

    @staticmethod
    def check_orientation(
        coords,
        expected: str = "te-le-te",
    ) -> bool:
        """
        Check geometry orientation.

        Parameters
        ----------
        coords : numpy.ndarray

        expected : str

        Returns
        -------
        bool
        """

        orientation = GeometryAnalyzer.detect_orientation(coords)

        return orientation == expected

    @staticmethod
    def check_trailing_edge(
        coords,
        expected: str | None = None,
        atol: float = 1.0e-12,
    ) -> bool:
        """
        Check trailing-edge state.

        Parameters
        ----------
        coords : numpy.ndarray

        expected : {"open", "closed", None}

            None means accept both
            open and closed trailing
            edges.

        atol : float

        Returns
        -------
        bool
        """

        if expected is None:
            return True

        if expected == "closed":

            return GeometryAnalyzer.is_closed_trailing_edge(
                coords,
                atol=atol,
            )

        if expected == "open":

            return GeometryAnalyzer.is_open_trailing_edge(
                coords,
                atol=atol,
            )

        raise ValueError("expected must be " "'open', 'closed', or None.")

    @staticmethod
    def is_valid(
        coords,
    ) -> bool:
        """
        Validate geometry.

        Parameters
        ----------
        coords : numpy.ndarray

        Returns
        -------
        bool
        """

        report = GeometryValidation.validation_report(coords)

        return report.valid

    @staticmethod
    def validation_report(
        coords,
        trailing_edge: str | None = None,
    ) -> ValidationReport:
        """
        Build a validation report.

        Parameters
        ----------
        coords : numpy.ndarray

        trailing_edge : {"open", "closed", None}

            Expected trailing-edge
            configuration.

        Returns
        -------
        ValidationReport
        """

        report = ValidationReport()

        if not GeometryValidation.check_duplicate_points(
            coords,
        ):

            report.valid = False

            report.duplicate_points = True

            report.messages.append("Duplicated points detected.")

        if not GeometryValidation.check_orientation(
            coords,
        ):

            report.valid = False

            report.correct_orientation = False

            report.messages.append("Invalid geometry orientation.")

        if not GeometryValidation.check_trailing_edge(
            coords,
            expected=trailing_edge,
        ):

            report.valid = False

            report.trailing_edge_ok = False

            report.messages.append("Unexpected trailing-edge configuration.")

        if report.valid:

            report.messages.append("Geometry validation passed.")

        return report
