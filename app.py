from flask import Flask, request, jsonify
from flask_cors import CORS
from models import db, User, CarBudget
import jwt
import datetime
import os

app = Flask(__name__)
# Enable CORS so the Flutter app can talk to it
CORS(app)

# Database configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'database.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-secret-key-here' # Change this in production

db.init_app(app)

# Create database tables
with app.app_context():
    db.create_all()

def generate_token(user_id):
    payload = {
        'exp': datetime.datetime.utcnow() + datetime.timedelta(days=1),
        'iat': datetime.datetime.utcnow(),
        'sub': user_id
    }
    return jwt.encode(payload, app.config['SECRET_KEY'], algorithm='HS256')

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'}), 200

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password are required'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already registered'}), 400
    
    user = User(
        email=data['email'],
        username=data.get('username') or data['email'].split('@')[0],
        display_name=data.get('display_name'),
        photo_url=data.get('photo_url')
    )
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    token = generate_token(user.id)
    return jsonify({
        'token': token,
        'user': user.to_dict()
    }), 201

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password are required'}), 400
    
    user = User.query.filter_by(email=data['email']).first()
    if user and user.check_password(data['password']):
        token = generate_token(user.id)
        return jsonify({
            'token': token,
            'user': user.to_dict()
        }), 200
    
    return jsonify({'error': 'Invalid email or password'}), 401

@app.route('/sync', methods=['POST'])
def sync_data():
    # Simple sync for now: receiving user data from Flutter app
    # In a real app, we would verify the JWT token first
    data = request.form
    if not data or not data.get('id'):
        return jsonify({'error': 'User ID required'}), 400
    
    user = User.query.get(data['id'])
    if not user:
        # If user doesn't exist, we could create them or return error
        # Since the Flutter app used to sync with a simple PHP script, 
        # let's be flexible here for the first migration.
        return jsonify({'message': 'Logged sync session'}), 200
        
    return jsonify({'status': 'success'}), 200

@app.route('/budgets', methods=['GET', 'POST'])
def manage_budgets():
    # Get user_id from query or header (mocking auth for simplicity in early stage)
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'error': 'Authentication required'}), 401

    if request.method == 'POST':
        data = request.json
        budget = CarBudget(
            user_id=user_id,
            car_name=data['car_name'],
            budget_amount=data['budget_amount'],
            currency=data.get('currency', 'TRY')
        )
        db.session.add(budget)
        db.session.commit()
        return jsonify(budget.to_dict()), 201
    
    budgets = CarBudget.query.filter_by(user_id=user_id).all()
    return jsonify([b.to_dict() for b in budgets]), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
