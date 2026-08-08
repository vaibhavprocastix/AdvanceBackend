from flask import jsonify,Flask,request
from db import db,DB_URI,User,init_extensions
from werkzeug.security import generate_password_hash,check_password_hash
from flask_cors import CORS


app=Flask(__name__)
init_extensions(app)

with app.app_context():
    db.create_all()


@app.route('/api/signup', methods=['POST'])
def signup():
    data = request.get_json() or {}
    email = data.get('email', '').strip()
    password = data.get('password', '').strip()
    
    if not email or not password:
        return jsonify({'status': 'error', 'message': 'Missing fields'}), 400

    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return jsonify({"error": "Email already registered"}), 409

    hashed_password = generate_password_hash(password)
    new_user = User(email=email, password=hashed_password)

    try:
        db.session.add(new_user)
        db.session.commit()
        # Using 'message' here to match what your React Signup.jsx is expecting
        return jsonify({'status': 'success', 'message': 'signup successful'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "DB error, please try again"}), 500

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    email = data.get('email', '').strip()
    password = data.get('password', '').strip()

    if not email or not password:
        return jsonify({'error': 'Missing fields'}), 400
    
    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({'error': 'Invalid credentials'}), 401

    if not check_password_hash(user.password, password):
        return jsonify({'error': 'Invalid credentials'}), 401

    return jsonify({
        'status': 'success',
        'msg': 'login successful',
        'user': {
            'id': user.id,
            'email': user.email
        }
    }), 200

if __name__ == "__main__":
    app.run(debug=True, port=5000)

