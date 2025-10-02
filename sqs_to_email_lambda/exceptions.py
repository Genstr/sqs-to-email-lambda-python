class InvalidMessageFormat(Exception):
    """Raised when the SQS message body does not match the expected schema."""

    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message)
        self.details = details or {}
