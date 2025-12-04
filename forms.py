"""
forms.py - UPDATED WITH EMAIL VALIDATION
"""

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, FloatField, IntegerField, SelectField, SubmitField, BooleanField
from wtforms.validators import DataRequired, Length, EqualTo, NumberRange, Email

class LoginForm(FlaskForm):
    username = StringField('Username / Student ID', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me (30 days)', default=True)
    submit = SubmitField('Login')

class StudentRegisterForm(FlaskForm):
    student_id = StringField('Student ID (Your Login ID)', validators=[
        DataRequired(), 
        Length(min=3, max=20)
    ])
    
    # ✨ NEW: Email field for password reset
    email = StringField('Email Address (for password reset)', validators=[
        DataRequired(),
        Email(message="Please enter a valid email address"),
        Length(max=120)
    ])
    
    password = PasswordField('Password', validators=[
        DataRequired(), 
        Length(min=6, message="Password must be at least 6 characters")
    ])
    
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(), 
        EqualTo('password', message='Passwords must match')
    ])

    gender = SelectField('Gender', choices=[
        ('Male', 'Male'), 
        ('Female', 'Female')
    ], validators=[DataRequired()])
    
    study_hours = FloatField('Study Hours per Week', validators=[
        DataRequired(), 
        NumberRange(min=0, max=168, message="Must be between 0 and 168")
    ])
    
    attendance = FloatField('Attendance Rate (%)', validators=[
        DataRequired(), 
        NumberRange(min=0, max=100, message="Must be between 0 and 100")
    ])
    
    past_scores = IntegerField('Past Exam Score', validators=[
        DataRequired(), 
        NumberRange(min=0, max=100, message="Must be between 0 and 100")
    ])
    
    parental_edu = SelectField('Parental Education Level', choices=[
        ('High School', 'High School'),
        ('Bachelor', 'Bachelor'),
        ('Master', 'Master'),
        ('PhD', 'PhD')
    ], validators=[DataRequired()])
    
    internet = SelectField('Internet Access at Home', choices=[
        ('Yes', 'Yes'), 
        ('No', 'No')
    ], validators=[DataRequired()])
    
    extracurricular = SelectField('Extracurricular Activities', choices=[
        ('Yes', 'Yes'), 
        ('No', 'No')
    ], validators=[DataRequired()])

    submit = SubmitField('Register as Student')

class TeacherRegisterForm(FlaskForm):
    username = StringField('Username (Your Login ID)', validators=[
        DataRequired(), 
        Length(min=3, max=20)
    ])
    
    password = PasswordField('Password', validators=[
        DataRequired(), 
        Length(min=6)
    ])
    
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(), 
        EqualTo('password', message='Passwords must match')
    ])

    submit = SubmitField('Register as Teacher')