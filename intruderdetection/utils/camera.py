import cv2

class CameraHandler:
    def __init__(self):
        self.camera_index = 0  # Default to camera 0

    def get_camera_source(self):
        return self.camera_index

    def capture_frame(self):
        cap = cv2.VideoCapture(self.camera_index)
        ret, frame = cap.read()
        cap.release()
        if ret:
            return frame
        else:
            print("❌ Failed to capture frame.")
            return None

    def gen_frame(self):
        cap = cv2.VideoCapture(self.camera_index)
        while True:
            success, frame = cap.read()
            if not success:
                break
            else:
                ret, buffer = cv2.imencode('.jpg', frame)
                frame = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
        cap.release()