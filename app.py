from flask import Flask, render_template, request, redirect, url_for, flash, make_response, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_socketio import SocketIO
from models import db, User, Student, PendingRequest
from forms import LoginForm, StudentRegisterForm, TeacherRegisterForm
from config import Config
from utils import load_and_train_model, predict_score, generate_plots, init_mail, send_reset_email, generate_reset_token, verify_reset_token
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

socketio = SocketIO(app, cors_allowed_origins="*")
init_mail(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

model = None
df_global = None
plot1 = plot2 = plot3 = None

# ====================== JSON FILTER FOR TEMPLATES ======================
@app.template_filter('from_json')
def from_json_filter(value):
    """Convert JSON string to Python dict for use in templates"""
    try:
        if value:
            return json.loads(value)
        return {}
    except Exception as e:
        print(f"[JSON Filter Error] {e}")
        return {}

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
    socketio.emit('new_request', {'message': message})

# ====================== COOKIE HELPERS ======================
def get_user_theme():
    return request.cookies.get('theme', 'dark')

def get_user_language():
    return request.cookies.get('language', 'en')

def save_last_page():
    if current_user.is_authenticated:
        return request.cookies.get('last_page', '/')
    return '/'

def track_last_page(response):
    if current_user.is_authenticated and request.endpoint not in ['login', 'logout', 'static']:
        response.set_cookie('last_page', request.path, max_age=60*60*24*7,
                            httponly=False, secure=False, samesite='Lax')
    return response

def track_visit(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        resp = make_response(f(*args, **kwargs))
        return track_last_page(resp)
    return decorated_function

# ====================== PREFERENCE ROUTES ======================
@app.route('/set-theme/<theme>')
def set_theme(theme):
    resp = make_response(redirect(request.referrer or '/'))
    resp.set_cookie('theme', theme, max_age=60*60*24*365,
                    httponly=False, secure=False, samesite='Lax')
    flash(f'Theme changed to {theme.capitalize()}!', 'success')
    return resp

@app.route('/set-language/<lang>')
def set_language(lang):
    resp = make_response(redirect(request.referrer or '/'))
    resp.set_cookie('language', lang, max_age=60*60*24*365,
                    httponly=False, secure=False, samesite='Lax')
    lang_name = "English" if lang == "en" else "اردو"
    flash(f'Language changed to {lang_name}!', 'success')
    return resp

# ====================== AUTO-LOGIN ======================
@app.before_request
def auto_login_from_cookie():
    if request.endpoint in ['login', 'register_student', 'register_teacher', 'static']:
        return
    
    if not current_user.is_authenticated:
        user_id = request.cookies.get('remember_user_id')
        user_token = request.cookies.get('remember_token')
        
        if user_id and user_token:
            user = User.query.get(int(user_id))
            if user and user_token == f"secure_token_{user.id}_{user.username}":
                login_user(user, remember=True)
                print(f"[Auto-login] User {user.username} authenticated")

@app.context_processor
def inject_preferences():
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
                    student = Student(
                        user_id=user.id,
                        student_id=row['Student_ID'],
                        email=None,
                        gender=row['Gender'],
                        study_hours=row['Study_Hours_per_Week'],
                        attendance=row['Attendance_Rate'],
                        past_scores=row['Past_Exam_Scores'],
                        parental_edu=row['Parental_Education_Level'],
                        internet=row['Internet_Access_at_Home'],
                        extracurricular=row['Extracurricular_Activities'],
                        final_score=row['Final_Exam_Score'],
                        pass_fail=row['Pass_Fail']
                    )
                    db.session.add(student)
            db.session.commit()
            print(f"Loaded {len(df)} students!")

# ====================== MAIN ROUTES ======================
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
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            if user.role == 'admin' or user.is_approved:
                login_user(user, remember=True)
                resp = make_response(redirect('/'))
                
                if form.remember_me.data:
                    print(f"[Cookie] Remember Me enabled for {user.username}")
                    resp.set_cookie('remember_user_id', str(user.id),
                                    max_age=60*60*24*30, httponly=True,
                                    secure=False, samesite='Strict')
                    resp.set_cookie('remember_token',
                                    f"secure_token_{user.id}_{user.username}",
                                    max_age=60*60*24*30, httponly=True,
                                    secure=False, samesite='Strict')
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
    logout_user()
    resp = make_response(redirect('/login'))
    resp.set_cookie('remember_user_id', '', max_age=0)
    resp.set_cookie('remember_token', '', max_age=0)
    print("[Cookie Deletion] Authentication cookies cleared")
    flash('Logged out successfully!', 'success')
    return resp

# ====================== PASSWORD RESET ======================
@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        
        if not email:
            flash('❌ Please enter your email address!', 'danger')
            return render_template("forgot_password.html")
        
        student = Student.query.filter_by(email=email).first()
        
        if student:
            user = User.query.get(student.user_id)
            if user:
                token = generate_reset_token(email)
                reset_url = url_for('reset_password', token=token, _external=True)
                
                print(f"[SMTP] Sending reset link to {email}")
                print(f"[URL] {reset_url}")
                
                if send_reset_email(email, reset_url):
                    flash('✅ Password reset link sent! Check your inbox.', 'success')
                    print(f"[SMTP] ✓ Email sent to {email}")
                else:
                    flash('❌ Failed to send email. Try again later.', 'danger')
                    print(f"[SMTP] ✗ Email delivery failed")
                    
                return render_template("forgot_password.html")
        
        flash('✅ If your email exists, you will receive a reset link.', 'info')
        print(f"[Security] Email not found: {email}")
        
        return render_template("forgot_password.html")
    
    return render_template("forgot_password.html")


@app.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    email = verify_reset_token(token, max_age=3600)
    
    if not email:
        flash('❌ Invalid or expired link! Request a new one.', 'danger')
        return redirect('/forgot-password')
    
    if request.method == 'POST':
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if not password or not confirm_password:
            flash('❌ Fill all fields!', 'danger')
            return render_template("reset_password.html", token=token)
        
        if password != confirm_password:
            flash('❌ Passwords do not match!', 'danger')
            return render_template("reset_password.html", token=token)
        
        if len(password) < 6:
            flash('❌ Password must be at least 6 characters!', 'danger')
            return render_template("reset_password.html", token=token)
        
        student = Student.query.filter_by(email=email).first()
        if student:
            user = User.query.get(student.user_id)
            if user:
                user.set_password(password)
                db.session.commit()
                
                print(f"[Security] Password updated for {email}")
                
                resp = make_response(redirect('/login'))
                resp.set_cookie('remember_user_id', '', max_age=0)
                resp.set_cookie('remember_token', '', max_age=0)
                
                flash('✅ Password reset successful! Login now.', 'success')
                return resp
        
        flash('❌ User not found!', 'danger')
        return redirect('/login')
    
    return render_template("reset_password.html", token=token)

# ====================== REGISTRATION ======================
@app.route('/register/student', methods=['GET', 'POST'])
def register_student():
    form = StudentRegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(username=form.student_id.data).first():
            flash('Student ID already exists!', 'danger')
            return render_template('register_student.html', form=form)
        
        if Student.query.filter_by(email=form.email.data.lower()).first():
            flash('Email already registered!', 'danger')
            return render_template('register_student.html', form=form)
        
        if form.password.data != form.confirm_password.data:
            flash('Passwords do not match!', 'danger')
            return render_template('register_student.html', form=form)
        
        user = User(username=form.student_id.data, role='student', is_approved=False)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.flush()
        
        details = {k: v for k, v in form.data.items() 
                  if k not in ['password', 'confirm_password', 'csrf_token', 'submit']}
        
        req = PendingRequest(
            user_id=user.id, 
            request_type='student',
            student_details=json.dumps(details)
        )
        db.session.add(req)
        db.session.commit()
        
        send_notification(f"New student: {form.student_id.data} ({form.email.data})")
        flash('✅ Registration sent! Wait for admin approval.', 'success')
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
            send_notification(f"New teacher: {form.username.data}")
            flash('✅ Teacher registration sent!', 'success')
            return redirect('/login')
    return render_template('register_teacher.html', form=form)

# ====================== ADMIN ROUTES ======================
@app.route('/admin/dashboard')
@login_required
@track_visit
def admin_dashboard():
    if current_user.role != 'admin': return redirect('/')
    load_ml_resources()
    total = Student.query.count()
    passed = Student.query.filter_by(pass_fail='Pass').count()
    pending = PendingRequest.query.count()
    return render_template('admin/dashboard.html', total=total, passed=passed,
                          failed=total-passed, pending=pending,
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
    if current_user.role != 'admin': 
        return redirect('/')
    
    requests = PendingRequest.query.order_by(PendingRequest.requested_at.desc()).all()
    
    # ✅ Parse JSON in Python (safer than template filter)
    for req in requests:
        if req.student_details:
            try:
                req.parsed_details = json.loads(req.student_details)
            except:
                req.parsed_details = {}
        else:
            req.parsed_details = {}
    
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
            email=details.get('email', '').lower(),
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
    flash('✅ Request approved!', 'success')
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
    flash('❌ Request rejected!', 'danger')
    return redirect('/admin/pending')

# ====================== TEACHER/STUDENT ROUTES ======================
@app.route('/teacher/dashboard')
@login_required
@track_visit
def teacher_dashboard():
    if current_user.role != 'teacher' or not current_user.is_approved: 
        return redirect('/')
    low_att = Student.query.filter(Student.attendance < 75).all()
    at_risk = Student.query.filter(Student.final_score < 60).all()
    return render_template('teacher/dashboard.html', low_att=low_att, at_risk=at_risk)

@app.route('/student/dashboard', methods=['GET', 'POST'])
@login_required
@track_visit
def student_dashboard():
    if current_user.role != 'student' or not current_user.is_approved: 
        return redirect('/')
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
    print("=" * 70)
    print("🚀 SSMS Starting on http://127.0.0.1:5000")
    print("=" * 70)
    print("✓ Email-based password reset enabled")
    print("✓ Gmail SMTP with clickable links")
    print("=" * 70)
    socketio.run(app, host='127.0.0.1', port=5000, debug=True)