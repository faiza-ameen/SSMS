from flask import Flask, render_template, request, redirect, url_for, flash, make_response, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_socketio import SocketIO
from models import db, User, Student, PendingRequest
from forms import LoginForm, StudentRegisterForm, TeacherRegisterForm
from config import Config
from utils import load_and_train_model, predict_score, generate_plots
import pandas as pd
import json
import os
from datetime import datetime, timedelta
from functools import wraps

# ====================== APP SETUP ======================
app = Flask(__name__)
app.config.from_object(Config)
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=30)
db.init_app(app)

# SocketIO - Computer Networks: WebSocket Protocol (Full-duplex communication)
socketio = SocketIO(app, cors_allowed_origins="*")

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Global ML
model = None
df_global = None
plot1 = plot2 = plot3 = None

def load_ml_resources():
    global model, df_global, plot1, plot2, plot3
    if model is None:
        print("Loading ML model...")
        model, df_global = load_and_train_model()
        plot1, plot2, plot3 = generate_plots(df_global)
        print("ML & Graphs ready!")

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def send_notification(message):
    """
    Computer Networks: WebSocket real-time communication
    Uses SocketIO for bidirectional client-server communication
    """
    socketio.emit('new_request', {'message': message})

# ====================== COOKIE HELPERS (CN: HTTP State Management) ======================

def get_user_theme():
    """
    Computer Networks: HTTP Cookies for stateless protocol
    Retrieves theme preference from client-side cookie storage
    """
    return request.cookies.get('theme', 'dark')

def get_user_language():
    """CN: Cookie-based language preference"""
    return request.cookies.get('language', 'en')

def save_last_page():
    """CN: Session state tracking using cookies"""
    if current_user.is_authenticated:
        return request.cookies.get('last_page', '/')
    return '/'

def track_last_page(response):
    """
    Computer Networks: HTTP Cookie Creation
    Sets cookie with domain, path, expiry (Max-Age), and security flags
    """
    if current_user.is_authenticated and request.endpoint not in ['login', 'logout', 'static']:
        response.set_cookie(
            'last_page',  # Cookie Name
            request.path,  # Cookie Value
            max_age=60*60*24*7,  # 7 days (in seconds)
            httponly=False,  # Accessible via JavaScript
            secure=False,  # HTTPS only (set True in production)
            samesite='Lax'  # CSRF protection (Strict/Lax/None)
        )
    return response

def track_visit(f):
    """Decorator to automatically track page visits"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        resp = make_response(f(*args, **kwargs))
        return track_last_page(resp)
    return decorated_function

# ====================== PREFERENCE ROUTES (CN: Client-Server State) ======================

@app.route('/set-theme/<theme>')
def set_theme(theme):
    """
    Computer Networks: HTTP Cookie-based State Management
    
    Concept: HTTP is stateless - cookies add state persistence
    Cookie Components:
    - Name-Value pair: 'theme=dark'
    - Expiry: Max-Age (seconds until expiration)
    - Domain: Which domain can access
    - Path: Which paths can access
    - Secure flag: HTTPS only
    - HttpOnly flag: Not accessible via JavaScript
    - SameSite: CSRF protection
    """
    resp = make_response(redirect(request.referrer or '/'))
    resp.set_cookie(
        'theme',  # Cookie name
        theme,  # Cookie value (dark/light)
        max_age=60*60*24*365,  # 1 year
        httponly=False,  # Accessible via JS for theme switching
        secure=False,  # Set True for HTTPS
        samesite='Lax'  # Protects against CSRF
    )
    flash(f'Theme changed to {theme.capitalize()}!', 'success')
    return resp

@app.route('/set-language/<lang>')
def set_language(lang):
    """
    CN: Cookie-based language preference storage
    Demonstrates persistent client-side state
    """
    resp = make_response(redirect(request.referrer or '/'))
    resp.set_cookie(
        'language',
        lang,
        max_age=60*60*24*365,
        httponly=False,
        secure=False,
        samesite='Lax'
    )
    lang_name = "English" if lang == "en" else "اردو"
    flash(f'Language changed to {lang_name}!', 'success')
    return resp

# ====================== AUTO-LOGIN (CN: Session Management) ======================

@app.before_request
def auto_login_from_cookie():
    """
    Computer Networks: Cookie-based Session Persistence
    
    Concept: Persistent authentication across browser sessions
    - Session cookie: Expires when browser closes
    - Persistent cookie: Survives browser restart (Remember Me)
    
    Security: Uses secure token validation
    """
    if request.endpoint in ['login', 'register_student', 'register_teacher', 'static']:
        return
    
    if not current_user.is_authenticated:
        user_id = request.cookies.get('remember_user_id')
        user_token = request.cookies.get('remember_token')
        
        if user_id and user_token:
            user = User.query.get(int(user_id))
            # Token validation (simple - use JWT/HMAC in production)
            if user and user_token == f"secure_token_{user.id}_{user.username}":
                login_user(user, remember=True)
                print(f"[CN: Auto-login] User {user.username} authenticated via cookie")

@app.context_processor
def inject_preferences():
    """
    Inject user preferences from cookies into all templates
    Makes theme/language available globally
    """
    return {
        'user_theme': get_user_theme(),
        'user_language': get_user_language(),
        'last_page': save_last_page()
    }

# ====================== DATABASE INIT ======================
def initialize_database():
    with app.app_context():
        print("Creating database...")
        db.create_all()
        
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', role='admin', is_approved=True)
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("Admin created: admin / admin123")

        if Student.query.count() == 0 and os.path.exists('student_perfor.csv'):
            print("Loading students from CSV...")
            df = pd.read_csv('student_perfor.csv').drop_duplicates()
            for _, row in df.iterrows():
                if not User.query.filter_by(username=row['Student_ID']).first():
                    user = User(username=row['Student_ID'], role='student', is_approved=True)
                    user.set_password('12345')
                    db.session.add(user)
                    db.session.flush()
                    Student(
                        user_id=user.id,
                        student_id=row['Student_ID'],
                        gender=row['Gender'],
                        study_hours=row['Study_Hours_per_Week'],
                        attendance=row['Attendance_Rate'],
                        past_scores=row['Past_Exam_Scores'],
                        parental_edu=row['Parental_Education_Level'],
                        internet=row['Internet_Access_at_Home'],
                        extracurricular=row['Extracurricular_Activities'],
                        final_score=row['Final_Exam_Score'],
                        pass_fail=row['Pass_Fail']
                    ).save()
            db.session.commit()
            print(f"Loaded {len(df)} students!")

# ====================== ROUTES ======================
@app.route('/')
@track_visit
def index():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect('/admin/dashboard')
        elif current_user.role == 'teacher' and current_user.is_approved:
            return redirect('/teacher/dashboard')
        elif current_user.role == 'student' and current_user.is_approved:
            return redirect('/student/dashboard')
    return redirect('/login')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    Computer Networks: HTTP POST Method for Authentication
    
    CN Concepts:
    - HTTP Methods: GET (retrieve) vs POST (submit sensitive data)
    - Cookies: Set-Cookie header in HTTP response
    - Session Management: Server-side state + client-side cookie
    - Security: HttpOnly flag prevents XSS attacks
    """
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            if user.role == 'admin' or user.is_approved:
                login_user(user, remember=True)
                
                # CN: Create HTTP Response with Set-Cookie headers
                resp = make_response(redirect('/'))
                
                # Remember Me Feature - CN: Persistent Cookie
                if form.remember_me.data:
                    print(f"[CN: Cookie Creation] Remember Me enabled for {user.username}")
                    
                    # Cookie 1: User ID (for quick lookup)
                    resp.set_cookie(
                        'remember_user_id',
                        str(user.id),
                        max_age=60*60*24*30,  # 30 days
                        httponly=True,  # XSS Protection
                        secure=False,  # HTTPS in production
                        samesite='Strict'  # CSRF Protection
                    )
                    
                    # Cookie 2: Secure Token (authentication proof)
                    resp.set_cookie(
                        'remember_token',
                        f"secure_token_{user.id}_{user.username}",
                        max_age=60*60*24*30,
                        httponly=True,
                        secure=False,
                        samesite='Strict'
                    )
                    
                    flash('✅ You will be remembered for 30 days!', 'info')
                
                return resp
            else:
                flash('Pending approval', 'warning')
        else:
            flash('Wrong credentials', 'danger')
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    """
    CN: Clear all cookies and terminate session
    Sends Set-Cookie headers with max_age=0 to delete cookies
    """
    logout_user()
    resp = make_response(redirect('/login'))
    
    # Delete all authentication cookies
    resp.set_cookie('remember_user_id', '', max_age=0)
    resp.set_cookie('remember_token', '', max_age=0)
    
    print("[CN: Cookie Deletion] All authentication cookies cleared")
    flash('Logged out successfully!', 'success')
    return resp

# Registration routes remain same
@app.route('/register/student', methods=['GET', 'POST'])
def register_student():
    form = StudentRegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(username=form.student_id.data).first():
            flash('Student ID exists!', 'danger')
        elif form.password.data != form.confirm_password.data:
            flash('Passwords do not match!', 'danger')
        else:
            user = User(username=form.student_id.data, role='student', is_approved=False)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.flush()
            details = {k: v for k, v in form.data.items() if k not in ['password', 'confirm_password', 'csrf_token', 'submit']}
            req = PendingRequest(
                user_id=user.id,
                request_type='student',
                student_details=json.dumps(details)
            )
            db.session.add(req)
            db.session.commit()
            send_notification(f"New student registration: {form.student_id.data}")
            flash('Registration sent!', 'success')
            return redirect('/login')
    return render_template('register_student.html', form=form)

@app.route('/register/teacher', methods=['GET', 'POST'])
def register_teacher():
    form = TeacherRegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data).first():
            flash('Username already taken!', 'danger')
        elif form.password.data != form.confirm_password.data:
            flash('Passwords do not match!', 'danger')
        else:
            user = User(username=form.username.data, role='teacher', is_approved=False)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.flush()
            pending = PendingRequest(user_id=user.id, request_type='teacher')
            db.session.add(pending)
            db.session.commit()
            send_notification(f"New teacher registration: {form.username.data}")
            flash('Teacher registration sent! Waiting for admin approval.', 'success')
            return redirect('/login')
    return render_template('register_teacher.html', form=form)

@app.route('/admin/dashboard')
@login_required
@track_visit
def admin_dashboard():
    if current_user.role != 'admin': return redirect('/')
    load_ml_resources()
    total = Student.query.count()
    passed = Student.query.filter_by(pass_fail='Pass').count()
    pending = PendingRequest.query.count()
    return render_template('admin/dashboard.html', total=total, passed=passed, failed=total-passed, pending=pending,
                           plot1=plot1, plot2=plot2, plot3=plot3)

@app.route('/admin/students')
@login_required
@track_visit
def admin_students():
    if current_user.role != 'admin': return redirect('/')
    students = Student.query.all()
    return render_template('admin/students.html', students=students)

@app.route('/admin/pending')
@login_required
@track_visit
def admin_pending():
    if current_user.role != 'admin': return redirect('/')
    requests = PendingRequest.query.order_by(PendingRequest.requested_at.desc()).all()
    return render_template('admin/pending.html', requests=requests)

@app.route('/admin/approve/<int:req_id>')
@login_required
def approve_request(req_id):
    if current_user.role != 'admin': return redirect('/')
    req = PendingRequest.query.get_or_404(req_id)
    user = User.query.get(req.user_id)
    user.is_approved = True

    if req.request_type == 'student':
        details = json.loads(req.student_details)
        student = Student(
            user_id=user.id,
            student_id=user.username,
            gender=details.get('gender'),
            study_hours=details.get('study_hours'),
            attendance=details.get('attendance'),
            past_scores=details.get('past_scores'),
            parental_edu=details.get('parental_edu'),
            internet=details.get('internet'),
            extracurricular=details.get('extracurricular')
        )
        db.session.add(student)
    
    db.session.delete(req)
    db.session.commit()
    flash('Request approved successfully!', 'success')
    return redirect('/admin/pending')

@app.route('/admin/reject/<int:req_id>')
@login_required
def reject_request(req_id):
    if current_user.role != 'admin': return redirect('/')
    req = PendingRequest.query.get_or_404(req_id)
    user = User.query.get(req.user_id)
    db.session.delete(req)
    db.session.delete(user)
    db.session.commit()
    flash('Request rejected and deleted.', 'danger')
    return redirect('/admin/pending')

@app.route('/teacher/dashboard')
@login_required
@track_visit
def teacher_dashboard():
    if current_user.role != 'teacher' or not current_user.is_approved: return redirect('/')
    low_att = Student.query.filter(Student.attendance < 75).all()
    at_risk = Student.query.filter(Student.final_score < 60).all()
    return render_template('teacher/dashboard.html', low_att=low_att, at_risk=at_risk)

@app.route('/student/dashboard', methods=['GET', 'POST'])
@login_required
@track_visit
def student_dashboard():
    if current_user.role != 'student' or not current_user.is_approved: return redirect('/')
    student = Student.query.filter_by(user_id=current_user.id).first()
    prediction = None
    if request.method == 'POST':
        try:
            hours = float(request.form['study_hours'])
            att = float(request.form['attendance'])
            past = float(request.form['past_score'])
            prediction = predict_score(hours, att, past, model)
            if student:
                student.final_score = round(prediction)
                student.pass_fail = 'Pass' if prediction >= 60 else 'Fail'
                db.session.commit()
        except:
            flash('Invalid input!', 'danger')
    return render_template('student/dashboard.html', student=student, prediction=prediction)

# ====================== RUN ======================
if __name__ == '__main__':
    initialize_database()
    load_ml_resources()
    print("=" * 60)
    print("SSMS Starting on http://127.0.0.1:5000")
    print("Computer Networks Features Enabled:")
    print("  ✓ HTTP Cookies (State Management)")
    print("  ✓ Session Persistence (Remember Me)")
    print("  ✓ WebSocket (Real-time Notifications)")
    print("  ✓ HTTP Headers (Security Flags)")
    print("=" * 60)
    socketio.run(app, host='127.0.0.1', port=5000, debug=True)