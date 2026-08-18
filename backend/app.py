from flask import jsonify,Flask,request
from db import db,DB_URI,User,init_extensions
from werkzeug.security import generate_password_hash,check_password_hash
from flask_cors import CORS
from functools import wraps
from marshmallow import ValidationError
from schemas import SignupSchema, LoginSchema
from errors import (
    register_error_handlers,
    UnauthorizedError,
    ForbiddenError,
    ConflictError,
    InternalServerError
)

import time

app=Flask(__name__)
init_extensions(app)
register_error_handlers(app)

with app.app_context():
    db.create_all()

# Instantiate Schema
signup_schema = SignupSchema()
login_schema = LoginSchema()

def admin_required(f):
    @wraps(f)
    def decorated_function(*args,**kwargs):
        auth=request.authorization
        if not auth or not auth.username:
            raise UnauthorizedError("Authentication required. Please provide your email.")

        user=User.query.filter_by(email=auth.username).first()
        if not user:
            raise UnauthorizedError("Authenticated user account not found")

        if user.role != "admin":
            raise ForbiddenError("Forbidden: Requires 'admin' privileges")

        return f(*args, **kwargs)
    return decorated_function


@app.route('/api/signup', methods=['POST'])
def signup():
    json_data = request.get_json() or {}

    data = signup_schema.load(json_data)
    
    email = data['email']
    password = data['password']
    role = data.get("role","user")

    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        raise ConflictError("Email already registered")

    hashed_password = generate_password_hash(password)
    new_user = User(email=email, password=hashed_password,role=role)

    try:
        db.session.add(new_user)
        db.session.commit()
        return jsonify({'status': 'success', 'message': 'signup successful'}), 201
    except Exception as e:
        db.session.rollback()
        raise InternalServerError("Failed to save user to database")

@app.route('/api/login', methods=['POST'])
def login():
    json_data = request.get_json() or {}

    data = login_schema.load(json_data)
    
    email = data['email']
    password = data['password']

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password,password):
        raise UnauthorizedError("Invalid email or password")

    return jsonify({
        'status': 'success',
        'msg': 'login successful',
        'user': {
            'id': user.id,
            'email': user.email,
            'role': user.role
        }
    }), 200

# Protected Admin Endpoint using RBAC
@app.route("/api/admin/dashboard", methods=["GET"])
@admin_required
def admin_dashboard():
    users = User.query.all()
    user_list = [{"id": u.id, "email": u.email, "role": u.role} for u in users]
    return jsonify({"total_users": len(users), "users": user_list}), 200

if __name__ == "__main__":
    app.run(debug=True, port=5000)

