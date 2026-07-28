class BackendError(Exception):
    """Base backend exception."""


class BackendAlreadyRegistered(BackendError):
    """Backend already exists."""


class BackendNotFound(BackendError):
    """Backend not found."""