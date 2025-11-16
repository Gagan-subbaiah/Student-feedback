from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_teacher = db.Column(db.Boolean, default=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    feedbacks_given = db.relationship(
        'Feedback',
        foreign_keys='Feedback.user_id',
        back_populates='student',
        lazy=True,
    )

    feedbacks_received = db.relationship(
        'Feedback',
        foreign_keys='Feedback.teacher_id',
        back_populates='teacher',
        lazy=True,
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def generate_auth_token(self):
        return create_access_token(identity=self.id)


class Feedback(db.Model):
    __tablename__ = 'feedbacks'

    id = db.Column(db.Integer, primary_key=True)
    # Optional: if a student is logged in, we store their user_id; otherwise this can be NULL
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    comments = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    student = db.relationship(
        'User',
        foreign_keys=[user_id],
        back_populates='feedbacks_given',
    )

    teacher = db.relationship(
        'User',
        foreign_keys=[teacher_id],
        back_populates='feedbacks_received',
    )

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'teacher_id': self.teacher_id,
            'teacher_name': self.teacher.username if self.teacher else 'Unknown',
            'rating': self.rating,
            'comments': self.comments,
            'created_at': self.created_at.isoformat(),
        }
