"""Error types for TouchDesigner bridge communication."""


class TDConnectionError(Exception):
    """Raised when the CLI cannot connect to TouchDesigner."""

    def __init__(self, message="Cannot connect to TouchDesigner"):
        super().__init__(message)


class TDCommandError(Exception):
    """Raised when a command fails inside TouchDesigner."""

    def __init__(self, code, message, data=None):
        self.code = code
        self.data = data
        super().__init__(f"[{code}] {message}")


class TDTimeoutError(TDConnectionError):
    """Raised when a command times out waiting for TD response."""

    def __init__(self, timeout):
        super().__init__(f"TouchDesigner did not respond within {timeout}s")
