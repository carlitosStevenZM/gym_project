class EmailAlreadyRegisteredError(Exception):
    """Raised when an account already exists for the email address."""


class InvalidCredentialsError(Exception):
    """Raised when login credentials are invalid"""
