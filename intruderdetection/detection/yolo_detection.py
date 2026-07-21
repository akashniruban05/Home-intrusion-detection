import cv2
import datetime
import os
import time
from ultralytics import YOLO
from database.dbutils import insert_intruder
from alerts.email_alert import send_email_alert
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Suppress unnecessary console outputs (Only show essential logs)
logging.basicConfig(level=logging.INFO)  # Only show info and above
# Set up logger
logger = logging.getLogger(__name__)

model = YOLO('detection/weights/yolov8n.pt')

# Cooldown settings
last_save_time = 0
save_cooldown = 30  # seconds
SAVE_DIRECTORY = "detections"
os.makedirs(SAVE_DIRECTORY, exist_ok=True)

# Event tracking
last_detection_start_time = 0
detection_event_active = False
save_interval_within_event = 10  # Save every 10 seconds during an event


def save_detected_image(frame, confidence):
    global last_save_time
    current_time = time.time()

    if current_time - last_save_time >= save_cooldown:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"intruder_{timestamp}_conf_{confidence:.2f}.jpg"
        filepath = os.path.join(SAVE_DIRECTORY, filename)
        cv2.imwrite(filepath, frame)
        logger.info(f"📸 Intruder image saved to: {filepath}")
        last_save_time = current_time

        # Convert frame to blob and insert into DB
        _, buffer = cv2.imencode('.jpg', frame)
        image_blob = buffer.tobytes()
        current_time_db = datetime.datetime.now()

        try:
            insert_intruder(image_blob, confidence, current_time_db, "person")
            logger.info(f"✅ DB insert completed at {current_time_db.strftime('%H:%M:%S')}")
        except Exception as e:
            logger.error(f"❌ Error inserting into database: {e}")

        return True
    else:
        next_allowed = datetime.datetime.fromtimestamp(last_save_time + save_cooldown).strftime('%H:%M:%S')
        logger.info(f"⏳ Cooldown active. Next save allowed after: {next_allowed}")
        return False


def generate_live_feed():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        logger.error("❌ Error: Unable to open camera.")
        yield b''
        return

    last_alert_time = 0
    alert_cooldown = 30  # seconds

    global last_detection_start_time, detection_event_active

    while True:
        success, frame = cap.read()
        if not success:
            logger.error("❌ Failed to grab frame from camera.")
            break

        # Predict the result using YOLO
        results = model.predict(frame, conf=0.5)
        person_detected_in_frame = False

        # Loop through the detected boxes
        for result in results:
            if result.boxes is not None:
                for box in result.boxes:
                    confidence = float(box.conf[0])
                    class_id = int(box.cls[0])
                    label = model.model.names[class_id]

                    if label == 'person' and confidence > 0.5:
                        person_detected_in_frame = True
                        logger.info(f"👤 Person detected with confidence: {confidence}")

                        # Draw bounding box on the detected person
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
                        cv2.putText(frame, f'{label} {confidence:.2f}', (x1, y1 - 10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

                        # Handle detection event
                        current_time = time.time()
                        image_saved = False

                        # If no event is active, start saving images
                        if not detection_event_active:
                            image_saved = save_detected_image(frame.copy(), confidence)
                            if image_saved:
                                detection_event_active = True
                                last_detection_start_time = current_time
                        elif current_time - last_detection_start_time >= save_interval_within_event:
                            image_saved = save_detected_image(frame.copy(), confidence)
                            if image_saved:
                                last_detection_start_time = current_time

                        # Email alert if cooldown period has passed
                        if time.time() - last_alert_time > alert_cooldown:
                            send_email_alert()
                            logger.info("📧 Email alert sent!")
                            last_alert_time = time.time()

        # If no person is detected, reset the detection event
        if not person_detected_in_frame:
            detection_event_active = False

        # Convert the frame to bytes and yield it for live streaming
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

    cap.release()
