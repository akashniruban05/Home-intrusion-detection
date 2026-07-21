from twilio.rest import Client
import os
from dotenv import load_dotenv

load_dotenv()

def send_whatsapp_alert():
    try:
        account_sid = os.getenv('TWILIO_SID')
        auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        from_number = os.getenv('TWILIO_WHATSAPP_NUMBER')
        to_number = os.getenv('RECIPIENT_WHATSAPP_NUMBER')

        client = Client(account_sid, auth_token)
        message = client.messages.create(
            from_=from_number,
            body='🚨 Intruder Alert! Unknown person detected!',
            to=to_number
        )
        print("✅ WhatsApp alert sent! SID:", message.sid)
    except Exception as e:
        print(f"❌ Failed to send WhatsApp alert: {e}")
