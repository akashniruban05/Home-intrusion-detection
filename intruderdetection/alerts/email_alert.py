import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv
import datetime

load_dotenv()

def send_email_alert():
    sender_email = os.getenv('EMAIL_SENDER')
    receiver_email = os.getenv('EMAIL_RECEIVER')
    password = os.getenv('EMAIL_PASSWORD')

    if not sender_email or not receiver_email or not password:
        print("❌ Missing email credentials! Check your .env file.")
        return False

    try:
        message = MIMEMultipart()
        message['From'] = sender_email
        message['To'] = receiver_email
        message['Subject'] = "🚨 Intruder Alert"

        # Email body
        body = f"An intruder has been detected at {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}."
        message.attach(MIMEText(body, 'plain'))

        # Send Email
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, password)
        server.send_message(message)
        print("✅ Email alert sent successfully!")

        return True

    except Exception as e:
        print(f"❌ Failed to send email: {e}")
        return False

    finally:
        server.quit()
