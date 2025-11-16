from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import timedelta
import os

from models import db, User, Feedback
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
CORS(
    app,
    resources={r"/api/*": {"origins": "http://localhost:3000"}},
)
jwt = JWTManager(app)

db.init_app(app)


def create_tables():
    with app.app_context():
        db.create_all()

# Routes
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'Email already registered'}), 400
        
    user = User(
        username=data['username'],
        email=data['email'],
        is_teacher=data.get('is_teacher', False)
    )
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'message': 'User registered successfully'}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data['email']).first()
    
    if not user or not user.check_password(data['password']):
        return jsonify({'message': 'Invalid email or password'}), 401
        
    access_token = create_access_token(identity=str(user.id), expires_delta=timedelta(days=1))

    user_payload = {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'is_teacher': user.is_teacher,
        'is_admin': getattr(user, 'is_admin', False),
    }

    return jsonify({
        'access_token': access_token,
        'user': user_payload,
    }), 200

@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    """Allow anyone to submit feedback.

    If a JWT is provided, we'll try to attach the current user's id; otherwise
    the feedback is stored as anonymous (user_id = NULL).
    """
    data = request.get_json() or {}

    teacher_id = data.get('teacher_id')
    rating = data.get('rating')
    comments = data.get('comments', '')

    if not teacher_id or not rating:
        return jsonify({'message': 'teacher_id and rating are required'}), 400

    
    current_user_id = None
    try:
        current_user_id = get_jwt_identity()
    except Exception:
        current_user_id = None

    feedback = Feedback(
        user_id=current_user_id,
        teacher_id=teacher_id,
        rating=rating,
        comments=comments,
    )

    db.session.add(feedback)
    db.session.commit()

    return jsonify({'message': 'Feedback submitted successfully'}), 201

@app.route('/api/feedback', methods=['GET'])
@jwt_required()
def get_feedbacks():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if user.is_teacher:
        feedbacks = Feedback.query.filter_by(teacher_id=current_user_id).all()
    else:
        feedbacks = Feedback.query.filter_by(user_id=current_user_id).all()
    
    return jsonify([f.to_dict() for f in feedbacks])

@app.route('/api/teachers', methods=['GET'])
def get_teachers():
    teachers = User.query.filter_by(is_teacher=True).all()
    return jsonify([{
        'id': t.id,
        'username': t.username,
        'email': t.email
    } for t in teachers])


@app.route('/api/admin/users', methods=['GET'])
@jwt_required()
def admin_get_users():
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user or not getattr(current_user, 'is_admin', False):
        return jsonify({'message': 'Forbidden'}), 403

    users = User.query.order_by(User.created_at.desc()).all()
    return jsonify([
        {
            'id': u.id,
            'username': u.username,
            'email': u.email,
            'is_teacher': u.is_teacher,
            'is_admin': getattr(u, 'is_admin', False),
            'created_at': u.created_at.isoformat() if u.created_at else None,
        }
        for u in users
    ])


@app.route('/api/admin/faculty', methods=['POST'])
@jwt_required()
def admin_add_faculty():
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user or not getattr(current_user, 'is_admin', False):
        return jsonify({'message': 'Forbidden'}), 403

    data = request.get_json() or {}
    email = data.get('email')
    username = data.get('username')
    password = data.get('password')

    if not email or not username or not password:
        return jsonify({'message': 'username, email and password are required'}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({'message': 'Email already registered'}), 400

    faculty = User(
        username=username,
        email=email,
        is_teacher=True,
        is_admin=bool(data.get('is_admin', False)),
    )
    faculty.set_password(password)

    db.session.add(faculty)
    db.session.commit()

    return jsonify({'message': 'Faculty added successfully'}), 201


@app.route('/api/admin/feedback', methods=['GET'])
@jwt_required()
def admin_get_feedback():
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user or not getattr(current_user, 'is_admin', False):
        return jsonify({'message': 'Forbidden'}), 403

    feedbacks = Feedback.query.order_by(Feedback.created_at.desc()).all()
    payload = []
    for f in feedbacks:
        payload.append(
            {
                'id': f.id,
                'user_id': f.user_id,
                'user_name': f.student.username if getattr(f, 'student', None) else None,
                'teacher_id': f.teacher_id,
                'teacher_name': f.teacher.username if getattr(f, 'teacher', None) else None,
                'rating': f.rating,
                'comments': f.comments,
                'created_at': f.created_at.isoformat() if f.created_at else None,
            }
        )
    return jsonify(payload)


@app.route('/api/admin/feedback/<int:feedback_id>', methods=['DELETE'])
@jwt_required()
def admin_delete_feedback(feedback_id):
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user or not getattr(current_user, 'is_admin', False):
        return jsonify({'message': 'Forbidden'}), 403

    feedback = Feedback.query.get_or_404(feedback_id)
    db.session.delete(feedback)
    db.session.commit()

    return jsonify({'message': 'Feedback deleted successfully'}), 200

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
