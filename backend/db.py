import os
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask import jsonify

db = SQLAlchemy()
jwt = JWTManager()

db_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'db', 'app.db'))
DB_URI = f'sqlite:///{db_path}'

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20),nullable=False,default='user')

def init_extensions(app):
    """Helper to initialize extensions cleanly in one block"""
    CORS(app,supports_credentials=True,origins=["http://localhost:5173", "http://127.0.0.1:5173"])
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    app.config['SQLALCHEMY_DATABASE_URI'] = DB_URI
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    app.config['JWT_SECRET_KEY'] = 'super-secret-key-change-this-in-production'
    app.config['JWT_TOKEN_LOCATION'] = ['headers', 'cookies']
    app.config['JWT_COOKIE_SECURE'] = False  # Set to True in production with HTTPS
    app.config['JWT_REFRESH_COOKIE_PATH'] = '/api/refresh'
    app.config['JWT_COOKIE_CSRF_PROTECT'] = False  # Set to True for full CSRF protection
    app.config["JWT_COOKIE_SAMESITE"] = "Lax"
    
    db.init_app(app)
    jwt.init_app(app)

    @jwt.unauthorized_loader
    def custom_unauthorized_response(err_msg):
        return (
            jsonify({"error": "Missing authorization token", "code": "UNAUTHORIZED"}),
            401,
        )

    # JWT Callback: Invalid/Expired Token -> Return standard 401 JSON error shape
    @jwt.invalid_token_loader
    def custom_invalid_token_response(err_msg):
        return (
            jsonify({"error": "Invalid authorization token", "code": "UNAUTHORIZED"}),
            401,
        )

    @jwt.expired_token_loader
    def custom_expired_token_response(jwt_header, jwt_payload):
        return (
            jsonify({"error": "Token has expired", "code": "UNAUTHORIZED"}),
            401,
        )
