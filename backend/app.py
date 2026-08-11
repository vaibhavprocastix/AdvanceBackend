from flask import jsonify,Flask,request
from db import db,DB_URI,User,init_extensions
from werkzeug.security import generate_password_hash,check_password_hash
from flask_cors import CORS
from functools import wraps
from marshmallow import ValidationError
from schemas import SignupSchema, LoginSchema

app=Flask(__name__)
init_extensions(app)

with app.app_context():
    db.create_all()

# Instantiate Schema
signup_schema = SignupSchema
login_schema = LoginSchema

def admin_required(f):
    @wraps(f)
    def decorated_function(*args,**kwargs):
        auth=request.authorization
        if not auth or not auth.username:
            return jsonify({"error":"Authentication required.Please provide your email."}), 401

        user=User.query.filter_by(email=auth.username).first()
        if not user:
            return jsonify({"error": "Authenticated user account not found"}), 401

        if user.role != "admin":
            return jsonify({"error": "Forbidden: Requires 'admin' privileges"}), 403

        return f(*args, **kwargs)
    return decorated_function


@app.route('/api/signup', methods=['POST'])
def signup():
    json_data = request.get_json() or {}

    try:
        data = signup_schema.load(json_data)
    except ValidationError as err:
        return jsonify({"error":err.messages}),400
    
    email = data['email']
    password = data['password']
    role = data['role']

    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return jsonify({"error": "Email already registered"}), 409

    hashed_password = generate_password_hash(password)
    new_user = User(email=email, password=hashed_password,role=role)

    try:
        db.session.add(new_user)
        db.session.commit()
        return jsonify({'status': 'success', 'message': 'signup successful'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "DB error, please try again"}), 500

@app.route('/api/login', methods=['POST'])
def login():
    json_data = request.get_json() or {}

    try:
        data = login_schema.load(json_data)
    except ValidationError as err:
        return jsonify({"errors":err.messages}),400
    
    email = data['email']
    password = data['password']

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password,password):
        return jsonify({'error': 'Invalid credentials'}), 401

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

