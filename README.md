# skybotanics
# 🌱 AI Aerial Plant Detection using Raspberry Pi & YOLOv11

## Overview

This project detects plants from aerial images captured by a drone using a Raspberry Pi 4 and a Raspberry Pi Camera.

The system performs onboard inference using a YOLOv11 model exported to ONNX format and executed with ONNX Runtime.

---

## Features

- Drone-based image capture
- Raspberry Pi Camera support
- YOLOv11 ONNX inference
- Plant detection
- Bounding boxes
- Confidence scores
- Plant counting
- Detection image saving
- Lightweight Raspberry Pi deployment

---

## Hardware

- Raspberry Pi 4 (8GB)
- Raspberry Pi Camera
- Pixhawk 2.4.8
- Hexsoon EDU450 Drone
- Power Module

---

## Software

- Python 3.11
- OpenCV
- ONNX Runtime
- NumPy

---

## Folder Structure

```text
capture.py
detector.py
main.py
config.py
```

---

## Installation

```bash
git clone https://github.com/<your_username>/AI-Aerial-Plant-Detection.git

cd AI-Aerial-Plant-Detection
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

## Run

```bash
python main.py
```

---

## Output

The detected image will be saved in

```
output/
```

---

## Future Work

- Real-time video inference
- GPS integration
- Autonomous waypoint missions
- Crop health analysis
- Disease detection

---

## Author

Nischay Gujjula
