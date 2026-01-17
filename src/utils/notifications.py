import smtplib
import ssl
import threading
from email.message import EmailMessage

# --- CONFIGURATION (Replace with your details later) ---
SENDER_EMAIL = "your_email@gmail.com"
SENDER_PASSWORD = "your_app_password"  # Google App Password (Not regular password)
ADMIN_EMAIL = "admin_email@gmail.com"

def send_email_thread(subject, body):
    """
    Sends email in the background to avoid freezing the app.
    """
    try:
        msg = EmailMessage()
        msg.set_content(body)
        msg['Subject'] = f"🚨 FaceGuard Alert: {subject}"
        msg['From'] = SENDER_EMAIL
        msg['To'] = ADMIN_EMAIL

        # Connect to Gmail SMTP Server
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL('smtp.gmail.com', 465, context=context) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
        
        print(" [📧] Alert Email Sent Successfully!")
    except Exception as e:
        print(f" [❌] Failed to send email: {e}")

def trigger_alert(location="Main Entrance"):
    """
    Call this function from app.py to start the email thread.
    """
    subject = "Intruder Detected!"
    body = f"Warning: An unauthorized person was detected at {location}.\nPlease check the Security Dashboard logs immediately."
    
    # Run in separate thread
    t = threading.Thread(target=send_email_thread, args=(subject, body))
    t.start()