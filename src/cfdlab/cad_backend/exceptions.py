# src/cfdlab/cad_backend/exceptions.py


class CADBackendError(Exception):
    """Base CAD backend exception."""


class CADConnectionError(CADBackendError):
    """Connection failed."""


class CADInvocationError(CADBackendError):
    """Invocation failed."""