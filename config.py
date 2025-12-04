import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

class Config:
    # Database
    SECRET_KEY = '12345'
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{BASE_DIR}/ssms.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # =====================================================
    # Computer Networks: SMTP (Simple Mail Transfer Protocol)
    # =====================================================
    # SMTP is an application-layer protocol for email transmission
    # Port 587: TLS (Transport Layer Security) - Encrypted connection
    
    # Gmail SMTP Server Configuration
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587  # TLS Port
    MAIL_USE_TLS = True  # Enable encryption
    MAIL_USE_SSL = False
    
    # ⚠️ YOUR EMAIL CREDENTIALS
    # IMPORTANT: Use Gmail App Password (16 characters, no spaces)
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME') or 'faizaameen001@gmail.com'
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD') or 'sslhtpuftmkrbrzo'
    
    # Sender Info - FIXED FORMAT
    MAIL_DEFAULT_SENDER = ('SSMS System', 'faizaameen001@gmail.com')
    
    # Security Token Configuration
    # CN: HMAC-based token with time expiry for secure URL generation
    SECURITY_PASSWORD_SALT = 'ssms-password-reset-salt-2025'
    PASSWORD_RESET_TOKEN_MAX_AGE = 3600  # 1 hour expiry

    # =====================================================
    # HOW TO GET GMAIL APP PASSWORD:
    # =====================================================
    # 1. Go to: https://myaccount.google.com/security
    # 2. Enable "2-Step Verification"
    # 3. Go to "App passwords" section
    # 4. Generate password for "Mail" app
    # 5. Copy the 16-character password
    # 6. Use it as MAIL_PASSWORD above
    # =====================================================