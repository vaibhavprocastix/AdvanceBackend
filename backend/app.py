from flask import jsonify,Flask,request
from db import db,DB_URI,User
from werkzeug.security import generate_password_hash,check_password_hash
from flask_cors import CORS
import os


app=Flask(__name__)
CORS(app)

raw_db_path = DB_URI.replace('sqlite:///','')
abs_db_path = os.path.abspath(os.path.join(os.path.dirname(__file__),raw_db_path))
os.makedirs(os.path.dirname(abs_db_path),exist_ok=True)

app.config['SQLALCHEMY_DATABASE_URI']=f'sqlite:///{abs_db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS']=False

db.init_app(app)

with app.app_context():
    db.create_all()


@app.route('/api/signup',methods=['POST'])
def signup():
    data = request.get_json() or {}
    email = data.get('email','').strip()
    password = data.get('password','').strip()
    
    if not email.strip() or not password.strip():
        return jsonify({'status':'error','msg':'Missing fields'}),400

    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return jsonify({"error":"Email already registered"}),409

    hashed_password = generate_password_hash(password)
    new_user = User(email=email,password=hashed_password)

    try:
        db.session.add(new_user)
        db.session.commit()
        return jsonify({'status':'success','msg':'signup successful'}),201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error":"DB error,please try again"}),500

@app.route('/api/login',methods=['POST'])
def login():
    data = request.get_json() or {}
    email = data.get('email','').strip()
    password = data.get('password','').strip()

    if not email or not password:
        return jsonify({'error':'Missing fields'}),400
    
    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({'error':'User doesnt exist'}), 401

    if not check_password_hash(user.password,password):
        return jsonify({'error':'Invalid credentials'}),400

    return jsonify({'status':'success','msg':'login successful',
                    'user':{
                        'id':user.id,
                        'email':user.email
                    }}),200

if __name__ == "__main__":
    app.run(debug=True,port=5000)


