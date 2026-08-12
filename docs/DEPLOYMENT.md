# Raspberry Pi Deployment Guide

## Prerequisites

Hardware:

- Raspberry Pi 4B
- Raspberry Pi Camera
- Pixhawk 2.4.8
- Drone platform

Software:

- Raspberry Pi OS
- Python
- `libcamera-still`
- Required Python packages

## 1. Clone the Repository

```bash
git clone https://github.com/Nischay8506/skybotanics.git
cd skybotanics
```

## 2. Install Python Dependencies

For the Raspberry Pi deployment:

```bash
pip install -r requirements-pi.txt
```

## 3. Prepare the Model

The final trained model selected for the project is:

```text
model/model.pt
```

The Raspberry Pi deployment uses an ONNX deployment artifact generated from the trained model. That ONNX file is intentionally not committed to GitHub.

The supplied Raspberry Pi code loads the deployment artifact with:

```python
session = ort.InferenceSession("best.onnx")
```

Therefore, generate/place the required `best.onnx` file in the deployment environment before running the Raspberry Pi application.

## 4. Connect Pixhawk

Connect Pixhawk to the Raspberry Pi and verify the serial device:

```bash
ls /dev/ttyACM*
```

The supplied application expects:

```text
/dev/ttyACM0
```

## 5. Verify the Camera

Test the Raspberry Pi camera and confirm that:

```bash
libcamera-still
```

is available.

## 6. Run the Application

```bash
cd raspberry_pi
python Raspberry_Pi_code.py
```

## 7. Detection Storage

Detected images are saved to:

```text
/home/pi/detections
```

The output JPEG contains GPS latitude and longitude in EXIF metadata.

## Troubleshooting

### Camera capture failed

Check:

- Camera connection.
- Camera permissions.
- Availability of `libcamera-still`.
- Camera support in the installed Raspberry Pi OS.

### Pixhawk connection failed

Check:

- USB/serial connection.
- `/dev/ttyACM0` exists.
- Correct baud rate.
- User permissions for the serial device.

### Waiting for GPS fix

The application waits for a `GPS_RAW_INT` message from Pixhawk. Ensure the flight controller is publishing GPS data and has an appropriate GPS fix.

### Model not found

Ensure `best.onnx` is in the working directory used when launching the script, or change the model path in the supplied deployment code.
