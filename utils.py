"""
utils.py - FIXED VERSION
✓ Clickable email links in Gmail
✓ Support for real email addresses
✓ Better HTML rendering
"""

import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
import plotly.express as px
import plotly.graph_objects as go
from flask_mail import Mail, Message
from itsdangerous import URLSafeTimedSerializer
from flask import url_for, current_app
import smtplib

mail = Mail()

# =====================================================
# MACHINE LEARNING FUNCTIONS (Same as before)
# =====================================================

def load_and_train_model():
    """Load CSV data and train Linear Regression model"""
    df = pd.read_csv('student_perfor.csv').drop_duplicates()
    X = df[['Study_Hours_per_Week', 'Attendance_Rate', 'Past_Exam_Scores']]
    y = df['Final_Exam_Score']
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = LinearRegression()
    model.fit(X_train, y_train)
    return model, df

def predict_score(hours, attendance, past_score, model):
    """Predict final exam score using trained model"""
    try:
        import numpy as np
        pred = model.predict(np.array([[hours, attendance, past_score]]))
        return round(float(pred[0]), 1)
    except Exception as e:
        print("Prediction error:", e)
        return "Error"

def predict_score(hours, attendance, past_score, model):
    """Predict final exam score using trained model"""
    try:
        import numpy as np
        pred = model.predict(np.array([[hours, attendance, past_score]]))
        return round(float(pred[0]), 1)
    except Exception as e:
        print("Prediction error:", e)
        return "Error"

def generate_plots(df):
    """Generate beautiful, professional dark-themed plots"""
    
    # Color schemes
    pass_fail_colors = {'Pass': '#98DEA3', 'Fail': '#FF6B6B'}
    gender_colors = {'Male': '#17A2B8', 'Female': '#FF6B6B'}
    education_colors = {
        'High School': '#FF6B6B',
        'Bachelor': '#FDB022', 
        'Master': '#98DEA3',
        'PhD': '#7269E3'
    }
    
    # Plot 1: Study Hours vs Final Score
    fig1 = px.scatter(
        df, 
        x='Study_Hours_per_Week', 
        y='Final_Exam_Score',
        color='Pass_Fail',
        color_discrete_map=pass_fail_colors,
        size='Attendance_Rate',
        hover_data=['Attendance_Rate', 'Past_Exam_Scores', 'Gender'],
        labels={
            'Study_Hours_per_Week': 'Study Hours per Week',
            'Final_Exam_Score': 'Final Exam Score',
            'Pass_Fail': 'Result'
        },
        trendline="ols"
    )
    
    fig1.update_layout(
        title={
            'text': '<b>Study Hours vs Final Score</b>',
            'font': {'size': 16, 'color': 'white', 'family': 'Segoe UI'},
            'x': 0.5,
            'xanchor': 'center'
        },
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(45, 50, 80, 0.3)',
        font={'color': '#b8bcc8', 'size': 11, 'family': 'Segoe UI'},
        xaxis={
            'gridcolor': 'rgba(114, 105, 227, 0.15)',
            'showgrid': True,
            'zeroline': False,
            'title_font': {'size': 13, 'color': '#b8bcc8'}
        },
        yaxis={
            'gridcolor': 'rgba(114, 105, 227, 0.15)',
            'showgrid': True,
            'zeroline': False,
            'title_font': {'size': 13, 'color': '#b8bcc8'}
        },
        hovermode='closest',
        height=450,
        showlegend=True,
        legend={
            'title': {'text': 'Result', 'font': {'size': 12, 'color': 'white'}},
            'bgcolor': 'rgba(39, 44, 57, 0.9)',
            'bordercolor': '#7269E3',
            'borderwidth': 1,
            'font': {'size': 11, 'color': 'white'}
        },
        margin={'l': 60, 'r': 40, 't': 70, 'b': 60}
    )
    
    fig1.update_traces(
        marker={
            'size': 8,
            'line': {'width': 1, 'color': 'rgba(255, 255, 255, 0.2)'},
            'opacity': 0.85
        }
    )
    
    p1 = fig1.to_html(
        full_html=False, 
        include_plotlyjs='cdn',
        config={'displayModeBar': True, 'displaylogo': False}
    )
    
    # Plot 2: Score Distribution by Gender
    fig2 = px.histogram(
        df,
        x='Final_Exam_Score',
        color='Gender',
        color_discrete_map=gender_colors,
        nbins=25,
        labels={'Final_Exam_Score': 'Final Exam Score', 'count': 'Count'},
        barmode='overlay',
        opacity=0.75
    )
    
    fig2.update_layout(
        title={
            'text': '<b>Score Distribution by Gender</b>',
            'font': {'size': 16, 'color': 'white', 'family': 'Segoe UI'},
            'x': 0.5,
            'xanchor': 'center'
        },
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(45, 50, 80, 0.3)',
        font={'color': '#b8bcc8', 'size': 11, 'family': 'Segoe UI'},
        xaxis={
            'gridcolor': 'rgba(114, 105, 227, 0.15)',
            'showgrid': True,
            'title_font': {'size': 13, 'color': '#b8bcc8'}
        },
        yaxis={
            'gridcolor': 'rgba(114, 105, 227, 0.15)',
            'showgrid': True,
            'title': 'Count',
            'title_font': {'size': 13, 'color': '#b8bcc8'}
        },
        height=450,
        showlegend=True,
        legend={
            'title': {'text': 'Gender', 'font': {'size': 12, 'color': 'white'}},
            'bgcolor': 'rgba(39, 44, 57, 0.9)',
            'bordercolor': '#7269E3',
            'borderwidth': 1,
            'font': {'size': 11, 'color': 'white'}
        },
        margin={'l': 60, 'r': 40, 't': 70, 'b': 60}
    )
    
    fig2.update_traces(
        marker={
            'line': {'width': 1.5, 'color': 'rgba(255, 255, 255, 0.3)'}
        }
    )
    
    p2 = fig2.to_html(
        full_html=False, 
        include_plotlyjs='cdn',
        config={'displayModeBar': True, 'displaylogo': False}
    )
    
    # Plot 3: Parental Education Impact
    fig3 = go.Figure()
    
    education_levels = df['Parental_Education_Level'].unique()
    
    for edu_level in education_levels:
        edu_data = df[df['Parental_Education_Level'] == edu_level]['Final_Exam_Score']
        normalized = edu_level.strip().lower()
        color = (
            '#FF6B6B' if normalized == 'high school' else
            '#FDB022' if normalized == 'bachelors' else
            '#98DEA3' if normalized == 'masters' else
            '#7269E3'
        )
        
        fig3.add_trace(go.Box(
            y=edu_data,
            name=edu_level,
            marker_color=color,
            boxmean='sd',
            line={'width': 2},
            fillcolor=color,
            opacity=0.7,
            boxpoints='outliers'
        ))
    
    fig3.update_layout(
        title={
            'text': '<b>Parental Education Impact</b>',
            'font': {'size': 16, 'color': 'white', 'family': 'Segoe UI'},
            'x': 0.5,
            'xanchor': 'center'
        },
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(45, 50, 80, 0.3)',
        font={'color': '#b8bcc8', 'size': 11, 'family': 'Segoe UI'},
        xaxis={
            'title': 'Parental Education Level',
            'gridcolor': 'rgba(114, 105, 227, 0.15)',
            'title_font': {'size': 13, 'color': '#b8bcc8'}
        },
        yaxis={
            'title': 'Final Exam Score',
            'gridcolor': 'rgba(114, 105, 227, 0.15)',
            'showgrid': True,
            'title_font': {'size': 13, 'color': '#b8bcc8'}
        },
        showlegend=False,
        height=450,
        margin={'l': 60, 'r': 40, 't': 70, 'b': 60}
    )
    
    p3 = fig3.to_html(
        full_html=False, 
        include_plotlyjs='cdn',
        config={'displayModeBar': True, 'displaylogo': False}
    )
    
    return p1, p2, p3

# =====================================================
# EMAIL FUNCTIONS - FIXED VERSION
# =====================================================

def init_mail(app):
    """Initialize Flask-Mail"""
    mail.init_app(app)
    print("=" * 70)
    print("✓ SMTP Mail Service Initialized")
    print(f"  Server: {app.config['MAIL_SERVER']}:{app.config['MAIL_PORT']}")
    print("=" * 70)

def generate_reset_token(email):
    """Generate secure token with HMAC"""
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    return serializer.dumps(email, salt=current_app.config['SECURITY_PASSWORD_SALT'])

def verify_reset_token(token, max_age=3600):
    """Verify token and check expiry"""
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    try:
        email = serializer.loads(token, salt=current_app.config['SECURITY_PASSWORD_SALT'], max_age=max_age)
        return email
    except Exception as e:
        print(f"[Token Error] {str(e)}")
        return None

def send_reset_email(user_email, reset_url):
    """
    FIXED: Gmail-compatible HTML with clickable links
    Key fixes:
    1. Proper link formatting with full URL
    2. Button as table-based layout (more reliable)
    3. Plain link as fallback
    """
    try:
        msg = Message(
            subject="🔐 Password Reset - SSMS",
            recipients=[user_email],
            sender=current_app.config['MAIL_DEFAULT_SENDER']
        )
        
        # FIXED HTML - Gmail-compatible with clickable links
        msg.html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin: 0; padding: 20px; font-family: Arial, sans-serif; background-color: #f4f4f4;">
    <table width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width: 600px; margin: 0 auto; background: white; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 20px rgba(0,0,0,0.1);">
        <!-- Header -->
        <tr>
            <td style="background: linear-gradient(135deg, #7269E3, #8379e8); padding: 30px; text-align: center;">
                <h1 style="color: white; margin: 0; font-size: 28px;">🔐 Password Reset</h1>
            </td>
        </tr>
        
        <!-- Content -->
        <tr>
            <td style="padding: 40px 30px;">
                <p style="color: #333; font-size: 16px; line-height: 1.6; margin: 0 0 15px 0;">Assalam-o-Alaikum,</p>
                
                <p style="color: #333; font-size: 16px; line-height: 1.6; margin: 0 0 15px 0;">
                    You requested to reset your password for <strong>SSMS</strong> (Student Success Management System).
                </p>
                
                <p style="color: #333; font-size: 16px; line-height: 1.6; margin: 0 0 25px 0;">
                    Click the button below to create a new password:
                </p>
                
                <!-- Button (table-based for Gmail compatibility) -->
                <table width="100%" cellpadding="0" cellspacing="0" border="0">
                    <tr>
                        <td align="center" style="padding: 20px 0;">
                            <table cellpadding="0" cellspacing="0" border="0">
                                <tr>
                                    <td align="center" style="background-color: #7269E3; border-radius: 8px;">
                                        <a href="{reset_url}" target="_blank" style="display: inline-block; padding: 15px 40px; color: #ffffff; text-decoration: none; font-size: 16px; font-weight: 600; font-family: Arial, sans-serif;">
                                            Reset Password Now
                                        </a>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>
                </table>
                
                <!-- Warning Box -->
                <table width="100%" cellpadding="15" cellspacing="0" border="0" style="background: #fff3cd; border-left: 4px solid #ffc107; border-radius: 4px; margin: 20px 0;">
                    <tr>
                        <td>
                            <p style="margin: 0 0 10px 0; color: #333; font-size: 14px;"><strong>⚠️ Security Notice:</strong></p>
                            <ul style="margin: 0; padding-left: 20px; color: #666; font-size: 14px; line-height: 1.6;">
                                <li>This link expires in <strong>1 hour</strong></li>
                                <li>If you didn't request this, ignore this email</li>
                                <li>Never share this link with anyone</li>
                            </ul>
                        </td>
                    </tr>
                </table>
                
                <!-- Fallback Link -->
                <p style="color: #666; font-size: 14px; line-height: 1.6; margin: 20px 0 0 0;">
                    <strong>Or copy this link:</strong>
                </p>
                <p style="margin: 5px 0 0 0;">
                    <a href="{reset_url}" target="_blank" style="color: #7269E3; word-break: break-all; font-size: 13px;">{reset_url}</a>
                </p>
            </td>
        </tr>
        
        <!-- Footer -->
        <tr>
            <td style="background: #f9f9f9; padding: 20px; text-align: center;">
                <p style="margin: 0 0 10px 0; color: #333; font-size: 14px; font-weight: 600;">SSMS - Student Success Management System</p>
                <p style="margin: 0; color: #999; font-size: 12px;">
                    This is an automated email from SSMS<br>
                    Computer Networks: SMTP Protocol (Port 587 TLS)
                </p>
            </td>
        </tr>
    </table>
</body>
</html>
        """
        
        # Plain text version (important for compatibility)
        msg.body = f"""
Password Reset Request - SSMS

Assalam-o-Alaikum,

You requested to reset your password for SSMS.

Click this link to reset your password:
{reset_url}

⚠️ IMPORTANT:
• This link expires in 1 hour
• If you didn't request this, please ignore
• Never share this link

---
SSMS - Student Success Management System
        """
        
        print(f"[SMTP] Sending to: {user_email}")
        print(f"[SMTP] Reset URL: {reset_url}")
        
        mail.send(msg)
        
        print(f"[SMTP] ✓ Email sent successfully!")
        return True
        
    except smtplib.SMTPAuthenticationError:
        print("[SMTP ERROR] ❌ Authentication failed!")
        return False
    except Exception as e:
        print(f"[Email Error] ❌ {str(e)}")
        return False