from flask import jsonify
from marshmallow import ValidationError
from flask_jwt_extended.exceptions import JWTExtendedException

class APIError(Exception):
    """Base class for application-specific API exceptions."""
    def __init__(self, message, status_code=400, code="BAD_REQUEST", payload=None):
        super().__init__()
        self.message = message
        self.status_code = status_code
        self.code = code
        self.payload = payload

    def to_dict(self):
        rv = {
            "error": self.message,
            "code": self.code
        }
        if self.payload:
            rv["details"] = self.payload
        return rv

# Specific Exception Subclasses for Clean Throwing
class BadRequestError(APIError):
    def __init__(self, message="Bad request", payload=None):
        super().__init__(message, status_code=400, code="BAD_REQUEST", payload=payload)

class UnauthorizedError(APIError):
    def __init__(self, message="Invalid credentials"):
        super().__init__(message, status_code=401, code="UNAUTHORIZED")

class ForbiddenError(APIError):
    def __init__(self, message="Forbidden: insufficient permissions"):
        super().__init__(message, status_code=403, code="FORBIDDEN")

class ConflictError(APIError):
    def __init__(self, message="Resource already exists"):
        super().__init__(message, status_code=409, code="CONFLICT")

class InternalServerError(APIError):
    def __init__(self, message="An unexpected error occurred on the server"):
        super().__init__(message, status_code=500, code="INTERNAL_SERVER_ERROR")


def register_error_handlers(app):
    """Registers global error handlers on the Flask app instance."""

    # 1. Handle custom APIError exceptions
    @app.errorhandler(APIError)
    def handle_api_error(error):
        response = jsonify(error.to_dict())
        response.status_code = error.status_code
        return response

    # 2. Handle Marshmallow validation errors automatically
    @app.errorhandler(ValidationError)
    def handle_marshmallow_validation(error):
        response = jsonify({
            "error": "Validation failed",
            "code": "VALIDATION_ERROR",
            "details": error.messages
        })
        response.status_code = 400
        return response

    # 3. Catch-all for unhandled 500 exceptions
    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        response = jsonify({
            "error": "Internal server error",
            "code": "INTERNAL_SERVER_ERROR"
        })
        response.status_code = 500
        return response

    # Catch missing or invalid JWT tokens from flask-jwt-extended
    @app.errorhandler(JWTExtendedException)
    def handle_jwt_error(error):
        response = jsonify({
            "error": str(error),
            "code": "UNAUTHORIZED"
        })
        response.status_code = 401
        return response