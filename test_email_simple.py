"""
Simple Email Test - No Flask needed
Tests if your Gmail credentials work
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Your credentials (from config.py)
MAIL_USERNAME = 'faizaameen001@gmail.com'
MAIL_PASSWORD = 'sslhtpuftmkrbrzo'

print("=" * 70)
print("🧪 Testing Gmail SMTP Connection")
print("=" * 70)
print(f"\nEmail: {MAIL_USERNAME}")
print(f"Password: {'*' * len(MAIL_PASSWORD)} ({len(MAIL_PASSWORD)} chars)")

try:
    print("\n[Step 1/5] Connecting to smtp.gmail.com:587...")
    server = smtplib.SMTP('smtp.gmail.com', 587, timeout=10)
    print("           ✓ Connected!")
    
    print("\n[Step 2/5] Starting TLS encryption...")
    server.starttls()
    print("           ✓ TLS enabled!")
    
    print("\n[Step 3/5] Authenticating with Gmail...")
    server.login(MAIL_USERNAME, MAIL_PASSWORD)
    print("           ✓ Login successful!")
    
    print("\n[Step 4/5] Preparing test email...")
    msg = MIMEMultipart('alternative')
    msg['Subject'] = "✅ SSMS Email Test - Success!"
    msg['From'] = MAIL_USERNAME
    msg['To'] = MAIL_USERNAME  # Send to yourself
    
    html = f"""
    <html>
        <body style="font-family: Arial; padding: 20px; background: #f4f4f4;">
            <div style="background: white; padding: 30px; border-radius: 10px; max-width: 600px; margin: 0 auto; box-shadow: 0 4px 20px rgba(0,0,0,0.1);">
                <h1 style="color: #7269E3; text-align: center;">✅ Email Test Successful!</h1>
                <p style="font-size: 16px; color: #333;">Your SSMS email configuration is working perfectly!</p>
                <div style="background: #e8f5e9; padding: 15px; border-radius: 8px; margin: 20px 0;">
                    <strong>✓ SMTP Server:</strong> smtp.gmail.com:587<br>
                    <strong>✓ TLS Encryption:</strong> Enabled<br>
                    <strong>✓ From:</strong> {MAIL_USERNAME}<br>
                    <strong>✓ Authentication:</strong> Success
                </div>
                <p style="color: #666; font-size: 14px;">Now you can use password reset feature in SSMS!</p>
                <hr style="border: none; border-top: 1px solid #eee; margin: 20px 0;">
                <p style="color: #999; font-size: 12px; text-align: center;">
                    This is an automated test email from SSMS<br>
                    Computer Networks: SMTP Protocol (Port 587 TLS)
                </p>
            </div>
        </body>
    </html>
    """
    
    msg.attach(MIMEText(html, 'html'))
    print("           ✓ Email prepared!")
    
    print(f"\n[Step 5/5] Sending email to {MAIL_USERNAME}...")
    server.send_message(msg)
    print("           ✓ Email sent!")
    
    server.quit()
    
    print("\n" + "=" * 70)
    print("🎉 SUCCESS! Email system is working perfectly!")
    print("=" * 70)
    print(f"\n📬 Check your inbox: {MAIL_USERNAME}")
    print("📁 Also check spam/junk folder if not in inbox")
    print("\n✅ Your credentials are correct!")
    print("✅ Password reset feature will work in SSMS!")
    print("\n🚀 Next step: Run your Flask app")
    print("   python app.py")
    
except smtplib.SMTPAuthenticationError as e:
    print("\n" + "=" * 70)
    print("❌ AUTHENTICATION FAILED!")
    print("=" * 70)
    print("\n🔍 Your Gmail credentials are not working")
    print(f"\nError details: {str(e)}")
    print("\n✅ Solutions:")
    print("   1. Check if 2-Step Verification is enabled:")
    print("      → https://myaccount.google.com/security")
    print("   2. Generate new App Password:")
    print("      → https://myaccount.google.com/apppasswords")
    print("   3. Make sure password has NO SPACES")
    print("   4. Update config.py with new credentials")
    
except smtplib.SMTPConnectError:
    print("\n" + "=" * 70)
    print("❌ CONNECTION FAILED!")
    print("=" * 70)
    print("\n🔍 Can't connect to Gmail server")
    print("\n✅ Solutions:")
    print("   1. Check your internet connection")
    print("   2. Check if firewall blocking port 587")
    print("   3. Try different network (WiFi/mobile data)")
    
except Exception as e:
    print("\n" + "=" * 70)
    print("❌ ERROR!")
    print("=" * 70)
    print(f"\n🔍 Error: {str(e)}")
    print("\n✅ Solutions:")
    print("   1. Check internet connection")
    print("   2. Verify email and password are correct")
    print("   3. Try again in a few minutes")

print("\n" + "=" * 70)