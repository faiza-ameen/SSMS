"""
models.py - Database Models
Updated: Added email field for password reset functionality
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin, teacher, student
    is_approved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    # ✅ FIXED: Added relationship to PendingRequest
    pending_requests = db.relationship('PendingRequest', backref='user', lazy=True)


class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    student_id = db.Column(db.String(20), unique=True)
    
    # ✨ NEW: Email field for password reset
    email = db.Column(db.String(120), unique=True, nullable=True)
    
    # Personal Info
    gender = db.Column(db.String(10))
    
    # Academic Info
    study_hours = db.Column(db.Float)
    attendance = db.Column(db.Float)
    past_scores = db.Column(db.Integer)
    parental_edu = db.Column(db.String(20))
    internet = db.Column(db.String(5))
    extracurricular = db.Column(db.String(5))
    final_score = db.Column(db.Integer, nullable=True)
    pass_fail = db.Column(db.String(10), nullable=True)
    
    # ✅ FIXED: Added relationship to User (THIS WAS MISSING!)
    user = db.relationship('User', backref='student')


class PendingRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    request_type = db.Column(db.String(20))
    student_details = db.Column(db.Text, nullable=True)  # JSON string with registration details
    requested_at = db.Column(db.DateTime, default=datetime.utcnow)