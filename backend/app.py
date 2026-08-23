import time
from datetime import timedelta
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

from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required,
    get_jwt_identity,
    get_jwt,
    set_refresh_cookies,
    unset_jwt_cookies,
)


app=Flask(__name__)

# Expiration Configurations
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(minutes=1)
app.config["JWT_REFRESH_TOKEN_EXPIRES"] = timedelta(days=1)

init_extensions(app)
register_error_handlers(app)

with app.app_context():
    db.create_all()

# Instantiate Schema
signup_schema = SignupSchema()
login_schema = LoginSchema()

def admin_required(f):
    @wraps(f)
    @jwt_required()
    def decorated_function(*args,**kwargs):
        claims = get_jwt()
        if claims.get("role") != "admin":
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

    # Encode identity (user.id) and custom role claim into tokens
    additional_claims = {"role": user.role}
    access_token = create_access_token(identity=str(user.id), additional_claims=additional_claims)
    refresh_token = create_refresh_token(identity=str(user.id), additional_claims=additional_claims)

    response = jsonify({
        'status': 'success',
        'msg': 'login successful',
        'access_token': access_token,
        'user': {
            'id': user.id,
            'email': user.email,
            'role': user.role
        }
    })

    # Store refresh token in HttpOnly cookie
    set_refresh_cookies(response, refresh_token)
    return response, 200

# Protected Admin Endpoint using RBAC
@app.route("/api/admin/dashboard", methods=["GET"])
@admin_required
def admin_dashboard():
    users = User.query.all()
    user_list = [{"id": u.id, "email": u.email, "role": u.role} for u in users]
    return jsonify({"total_users": len(users), "users": user_list}), 200

@app.route("/api/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    """Silent token renewal endpoint."""
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user:
        raise UnauthorizedError("User session no longer valid")

    additional_claims = {"role": user.role}
    new_access_token = create_access_token(identity=str(user.id), additional_claims=additional_claims)
    return jsonify({"access_token": new_access_token}), 200

@app.route("/api/logout", methods=["POST"])
def logout():
    """Clears the HttpOnly refresh cookie."""
    response = jsonify({"message": "Logged out successfully"})
    unset_jwt_cookies(response)
    return response, 200

if __name__ == "__main__":
    app.run(debug=True, port=5000)

