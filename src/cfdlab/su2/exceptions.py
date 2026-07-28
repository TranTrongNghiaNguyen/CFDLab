"""
Exceptions used by the SU2 module.
"""


class SU2Error(Exception):
    """
    Base exception for SU2.
    """

    pass


class SU2NotFoundError(SU2Error):
    """
    Raised when SU2 executable cannot be found.
    """

    pass


class SU2RunError(SU2Error):
    """
    Raised when an SU2 simulation fails.
    """

    pass
