class PlatformError(Exception):
    code = "platform_error"
    status_code = 400

    def __init__(self, message: str, *, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}

class AuthorizationDenied(PlatformError):
    code = "authorization_denied"
    status_code = 403

class PolicyDenied(PlatformError):
    code = "policy_denied"
    status_code = 403

class NotFound(PlatformError):
    code = "not_found"
    status_code = 404

class Conflict(PlatformError):
    code = "conflict"
    status_code = 409
