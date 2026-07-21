from flask import Flask, render_template, request, redirect, url_for, session, flash, Response
from detection.yolo_detection import generate_live_feed
from database.dbutils import verify_user, fetch_intruders, user_exists, register_user
from alerts.email_alert import send_email_alert
from alerts.whatsapp_alert import send_whatsapp_alert
from utils.camera import CameraHandler
from utils.timestamp import get_timestamp
from dotenv import load_dotenv
import base64
from glob import glob
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'your_secret_key')  # Use .env secret fallback
camera_handler = CameraHandler()

# --------------------------- Login / Register Route --------------------------- #
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        action = request.form.get('action')  # 'login' or 'register'
        username = request.form['username']
        password = request.form['password']

        if action == 'register':
            # Register new user
            if user_exists(username):
                flash('❌ Username already exists!', 'danger')
            else:
                register_user(username, password)
                flash('✅ Registration successful! You can now log in.', 'success')
                return redirect(url_for('login'))

        elif action == 'login':
            # Login user
            user = verify_user(username, password)
            if user:
                session['user_id'] = user['id']
                session['username'] = user['username']
                flash('✅ Login Successful!', 'success')
                return redirect(url_for('home'))
            else:
                flash('❌ Invalid Credentials', 'danger')

    return render_template('index.html')  # Login/registration HTML


# --------------------------- Home Page (Dashboard) --------------------------- #
@app.route('/')
def home():
    if 'username' in session:
        return render_template('homepage.html')
    else:
        return redirect(url_for('login'))

# --------------------------- Live YOLO Video Feed --------------------------- #
@app.route('/video_feed')
def video_feed():
    return Response(generate_live_feed(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')
    

from flask import render_template
# ... your other imports and code ...

@app.route('/history')
def history_and_logs():
    intruders = fetch_intruders()
    print(f"/history route: Received {len(intruders)} intruders.")

    # If no intruders are found, handle gracefully
    if not intruders:
        print("/history route: No intruders found.")
        return render_template('historyandlogs.html', intruders=[])

    # Prepare intruders for display (NO NEED TO ENCODE AGAIN)
    formatted_intruders = []
    for intruder in intruders:
        try:
            # Assuming each intruder is a dictionary with 'image', 'confidence', 'timestamp', 'event_name'
            formatted_intruders.append({
                'image': intruder['image'],  # Use the already Base64 encoded string
                'timestamp': intruder['timestamp'],
                'event_name': intruder['event_name'],
                'confidence': intruder['confidence']
            })
        except Exception as e:
            print(f"Error processing intruder in route: {e}")

    return render_template('historyandlogs.html', intruders=formatted_intruders)

# --------------------------- Capture Frame --------------------------- #
@app.route('/capture_frame')
def capture_frame():
    frame = camera_handler.capture_frame()
    timestamp = get_timestamp()
    print("Timestamp:", timestamp)
    return f"Frame Captured with Timestamp: {timestamp}"

# --------------------------- Logout --------------------------- #
@app.route('/logout')
def logout():
    session.clear()
    flash('✅ Logged out successfully.', 'success')
    return redirect(url_for('login'))

# --------------------------- Run the App --------------------------- #
if __name__ == '__main__':
    app.run(debug=True, port=5000)
