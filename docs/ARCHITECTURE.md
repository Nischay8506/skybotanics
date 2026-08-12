# SkyBotanics Architecture

## 1. Overview

SkyBotanics uses an onboard computer mounted on a drone to capture aerial images and perform plant detection locally.

The supplied final implementation integrates four main components:

1. Camera capture
2. YOLO/ONNX inference
3. Pixhawk GPS acquisition
4. GPS EXIF geotagging

## 2. End-to-End Flow

```text
Raspberry Pi Camera
        |
        v
libcamera-still
        |
        v
640 x 480 Image
        |
        v
Resize to 640 x 640
        |
        v
Normalize + CHW conversion
        |
        v
ONNX Runtime
        |
        v
Detection Output
        |
        v
Confidence Filtering
        |
        v
NMS
        |
        +---- No detection ----> Continue capture loop
        |
        v
Plant detected
        |
        v
Pixhawk GPS_RAW_INT
        |
        v
Latitude / Longitude / Altitude
        |
        v
EXIF GPS Metadata
        |
        v
Saved Geotagged JPEG
```

## 3. Training Pipeline

```text
Custom Dataset
      |
      v
data.yaml
      |
      v
YOLO11l
      |
      v
Training
200 epochs
patience=20
      |
      v
Trained Model Artifact
      |
      v
ONNX Export
      |
      v
best.onnx
      |
      v
Raspberry Pi Deployment
```

## 4. Detection Configuration

The supplied deployment code uses:

- Input size: 640 x 640
- Confidence threshold: 0.3
- NMS threshold: 0.5
- Classes: Cassava, Betel, Mango, Hibiscus, Guava

## 5. Hardware Communication

The Raspberry Pi connects to Pixhawk through:

```text
/dev/ttyACM0
```

at:

```text
57600 baud
```

The application requests the MAVLink position data stream and reads `GPS_RAW_INT` messages.

## 6. Geotagging

When a detection is found, the application obtains:

- Latitude
- Longitude
- Altitude

The current implementation stores latitude and longitude in the JPEG EXIF GPS fields. The altitude is retrieved from Pixhawk but is not written into the EXIF structure by the supplied implementation.
