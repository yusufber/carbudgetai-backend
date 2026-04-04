from flask import Flask, request, jsonify
from flask_cors import CORS
from models import db, User, CarBudget
import jwt
import datetime
import os
from functools import wraps
from dotenv import load_dotenv
from i18n import get_message
from ai_service import get_car_recommendation, get_car_valuation_from_image

load_dotenv()

app = Flask(__name__)
# Enable CORS so the Flutter app can talk to it
CORS(app)

# Database configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///' + os.path.join(basedir, 'database.db'))
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-here')

db.init_app(app)

# Create database tables
with app.app_context():
    db.create_all()

def get_lang():
    return request.headers.get('Accept-Language', 'tr')

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': get_message('error_auth_required', get_lang())}), 401
        
        try:
            if token.startswith('Bearer '):
                token = token.split(" ")[1]
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = User.query.get(data['sub'])
            if not current_user:
                return jsonify({'error': get_message('error_user_not_found', get_lang())}), 401
        except Exception as e:
            return jsonify({'error': get_message('error_invalid_token', get_lang())}), 401
        
        return f(current_user, *args, **kwargs)
    return decorated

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

@app.route('/register', methods=['GET', 'POST'])
def register():
    lang = get_lang()
    data = request.get_json(silent=True) or request.args
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': get_message('error_email_required', lang)}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': get_message('error_email_registered', lang)}), 400
    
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

@app.route('/login', methods=['GET', 'POST'])
def login():
    lang = get_lang()
    data = request.get_json(silent=True) or request.args
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': get_message('error_email_required', lang)}), 400
    
    user = User.query.filter_by(email=data['email']).first()
    if user and user.check_password(data['password']):
        token = generate_token(user.id)
        return jsonify({
            'token': token,
            'user': user.to_dict()
        }), 200
    
    return jsonify({'error': get_message('error_invalid_credentials', lang)}), 401

@app.route('/sync', methods=['POST'])
@token_required
def sync_data(current_user):
    lang = get_lang()
    data = request.form
    if not data or not data.get('id'):
        return jsonify({'error': get_message('error_sync_id_required', lang)}), 400
    
    if int(data['id']) != current_user.id:
        return jsonify({'error': get_message('error_invalid_token', lang)}), 403
        
    return jsonify({'status': 'success', 'message': get_message('success_sync', lang)}), 200

@app.route('/budgets', methods=['GET', 'POST'])
@token_required
def manage_budgets(current_user):
    lang = get_lang()
    if request.method == 'POST':
        data = request.json
        budget = CarBudget(
            user_id=current_user.id,
            car_name=data['car_name'],
            budget_amount=data['budget_amount'],
            currency=data.get('currency', 'TRY')
        )
        db.session.add(budget)
        db.session.commit()
        return jsonify(budget.to_dict()), 201
    
    budgets = CarBudget.query.filter_by(user_id=current_user.id).all()
    return jsonify([b.to_dict() for b in budgets]), 200

@app.route('/ai/recommend', methods=['POST'])
@token_required
def ai_recommend(current_user):
    lang = get_lang()
    data = request.json
    budget = data.get('budget')
    currency = data.get('currency', 'TRY')
    
    if not budget:
        return jsonify({'error': 'Budget is required'}), 400
    
    recommendation = get_car_recommendation(budget, currency, lang)
    if not recommendation:
        return jsonify({'error': 'AI could not generate recommendation'}), 500
        
    return jsonify({'recommendation': recommendation}), 200

@app.route('/ai/valuation', methods=['POST'])
@token_required
def ai_valuation(current_user):
    lang = get_lang()
    
    if 'image' not in request.files:
        return jsonify({'error': get_message('error_no_file', lang)}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': get_message('error_no_file', lang)}), 400
    
    if not file.content_type.startswith('image/'):
        return jsonify({'error': get_message('error_invalid_file', lang)}), 400
    
    image_bytes = file.read()
    mime_type = file.content_type
    
    valuation = get_car_valuation_from_image(image_bytes, mime_type, lang)
    if not valuation:
        return jsonify({'error': 'AI could not analyze image'}), 500
        
    return jsonify({'valuation': valuation}), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
