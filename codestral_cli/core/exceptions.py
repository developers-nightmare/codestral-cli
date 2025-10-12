"""
Custom exceptions for Codestral CLI
"""


class CodestralError(Exception):
    """Base exception for Codestral CLI"""

    pass


class APIError(CodestralError):
    """API-related errors"""

    def __init__(self, message, status_code=None, response_text=None):
        super().__init__(message)
        self.status_code = status_code
        self.response_text = response_text


class ConfigError(CodestralError):
    """Configuration-related errors"""

    pass


class ValidationError(CodestralError):
    """Input validation errors"""

    pass


class NetworkError(CodestralError):
    """Network-related errors"""

    pass
