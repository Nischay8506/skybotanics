import cv2
import numpy as np
import subprocess
from PIL import Image
import piexif
from pymavlink import mavutil
import time
import onnxruntime as ort
import os

# CONFIGURATION
LABELS = ['Cassava', 'Betel', 'Mango', 'Hibiscus', 'Guava']
INPUT_WIDTH, INPUT_HEIGHT = 640, 640
CONF_THRESH, NMS_THRESH = 0.3, 0.5
SAVE_DIR = "/home/pi/detections"
os.makedirs(SAVE_DIR, exist_ok=True)

#  MODEL SETUP 
session = ort.InferenceSession("best.onnx")
input_name = session.get_inputs()[0].name
output_name = session.get_outputs()[0].name

#  CONNECT TO PIXHAWK 
print(" Connecting to Pixhawk...")
connection = mavutil.mavlink_connection('/dev/ttyACM0', baud=57600)
connection.wait_heartbeat()
print(f" Connected to system {connection.target_system}")

# Request GPS stream
connection.mav.request_data_stream_send(connection.target_system, connection.target_component,
                                        mavutil.mavlink.MAV_DATA_STREAM_POSITION, 1, 1)

#  FUNCTIONS 

def capture_frame():
    subprocess.run(["libcamera-still", "-n", "-o", "temp.jpg", "--width", "640", "--height", "480"])
    return cv2.imread("temp.jpg")

def preprocess(frame):
    image = cv2.resize(frame, (INPUT_WIDTH, INPUT_HEIGHT))
    image = image / 255.0
    image = image.transpose(2, 0, 1).astype(np.float32)
    image = np.expand_dims(image, axis=0)
    return image

def postprocess(outputs, frame):
    frame_height, frame_width = frame.shape[:2]
    boxes, scores, class_ids = [], [], []

    detections = outputs[0]
    if len(detections.shape) == 3:
        detections = detections[0]

    for det in detections:
        conf = float(det[4])
        if conf > CONF_THRESH:
            class_confidences = det[5:]
            class_id = int(np.argmax(class_confidences))
            score = float(class_confidences[class_id])
            if score > CONF_THRESH:
                cx, cy, w, h = det[0:4]
                x = int((cx - w / 2) * frame_width / INPUT_WIDTH)
                y = int((cy - h / 2) * frame_height / INPUT_HEIGHT)
                w = int(w * frame_width / INPUT_WIDTH)
                h = int(h * frame_height / INPUT_HEIGHT)
                boxes.append([x, y, w, h])
                scores.append(score)
                class_ids.append(class_id)

    indices = cv2.dnn.NMSBoxes(boxes, scores, CONF_THRESH, NMS_THRESH)
    for idx in indices:
        i = int(idx)
        if i < len(boxes) and class_ids[i] < len(LABELS):
            x, y, w, h = boxes[i]
            label = f"{LABELS[class_ids[i]]}: {scores[i]:.2f}"
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(frame, label, (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
    return frame, len(indices) > 0

def deg_to_dms_rational(deg_float):
    deg = int(deg_float)
    min_float = (deg_float - deg) * 60
    minute = int(min_float)
    sec = int((min_float - minute) * 60 * 100)
    return ((deg, 1), (minute, 1), (sec, 100))

def get_gps_coordinates():
    while True:
        msg = connection.recv_match(type='GPS_RAW_INT', blocking=True, timeout=5)
        if msg:
            gps_data = msg.to_dict()
            lat = gps_data['lat'] / 1e7
            lon = gps_data['lon'] / 1e7
            alt = gps_data['alt'] / 1000
            return lat, lon, alt
        print(" Waiting for GPS fix...")

def save_geotagged_image(image_np, lat, lon, filename):
    try:
        image = Image.fromarray(cv2.cvtColor(image_np, cv2.COLOR_BGR2RGB))
        lat_ref = 'N' if lat >= 0 else 'S'
        lon_ref = 'E' if lon >= 0 else 'W'
        gps_ifd = {
            piexif.GPSIFD.GPSLatitudeRef: lat_ref,
            piexif.GPSIFD.GPSLatitude: deg_to_dms_rational(abs(lat)),
            piexif.GPSIFD.GPSLongitudeRef: lon_ref,
            piexif.GPSIFD.GPSLongitude: deg_to_dms_rational(abs(lon)),
        }
        exif_dict = {"GPS": gps_ifd}
        exif_bytes = piexif.dump(exif_dict)
        image.save(filename, exif=exif_bytes)
        print(f" Saved geotagged image: {filename}")
    except Exception as e:
        print(f" Error saving image: {e}")

#  MAIN LOOP 
print(" Starting headless plant detection...")

try:
    while True:
        frame = capture_frame()
        if frame is None:
            print(" Camera capture failed.")
            continue

        input_tensor = preprocess(frame)
        outputs = session.run([output_name], {input_name: input_tensor})
        processed_frame, found = postprocess(outputs, frame)

        if found:
            print(" Plant detected. Fetching GPS...")
            lat, lon, alt = get_gps_coordinates()
            timestamp = int(time.time())
            filename = os.path.join(SAVE_DIR, f"plant_{timestamp}.jpg")
            save_geotagged_image(processed_frame, lat, lon, filename)
        else:
            print(" No plant detected.")

        time.sleep(2) 

except KeyboardInterrupt:
    print("\n Stopped by user.")