from marshmallow import Schema, fields, validate

class SignupSchema(Schema):
    # Enforces valid email format and strips whitespace
    email = fields.Email(required=True, error_messages={"required": "Email is required"})
    # Enforces minimum password length (e.g., at least 8 characters)
    password = fields.Str(
        required=True, 
        validate=validate.Length(min=8, error="Password must be at least 8 characters long")
    )
    # Optional role field restricted only to allowed values ('user', 'admin')
    role = fields.Str(
        load_default="user",
        validate=validate.OneOf(["user", "admin"], error="Role must be 'user' or 'admin'")
    )

class LoginSchema(Schema):
    email = fields.Email(required=True, error_messages={"required": "Email is required"})
    password = fields.Str(required=True, error_messages={"required": "Password is required"})