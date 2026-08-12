# SkyBotanics - AI-Based Aerial Plant Detection

SkyBotanics is an aerial plant detection system designed to identify selected plant species from images captured using a Raspberry Pi camera mounted on a drone platform.

The project combines a custom-trained YOLO11 model, ONNX Runtime inference on Raspberry Pi, Raspberry Pi Camera image capture, Pixhawk/MAVLink GPS data, and EXIF geotagging.

## Plant Classes

The deployed model is configured for five classes:

- Cassava
- Betel
- Mango
- Hibiscus
- Guava

## System Architecture

```text
                         SKYBOTANICS
                              |
                 +------------+------------+
                 |                         |
            Model Training            Drone Deployment
                 |                         |
            YOLO11l model              Raspberry Pi 4
                 |                         |
          Custom plant dataset      Raspberry Pi Camera
                 |                         |
             best.pt/model.pt       libcamera-still
                 |                         |
             ONNX export             best.onnx
                 |                         |
                 +-----------> ONNX Runtime
                                      |
                               Plant Detection
                                      |
                              Bounding Boxes
                                      |
                               Plant Detected
                                      |
                              Pixhawk / MAVLink
                                      |
                              GPS Coordinates
                                      |
                              EXIF Geotagging
                                      |
                         Geotagged Detection Image
```

## Hardware

- Hexsoon EDU450 drone platform
- Pixhawk 2.4.8 flight controller
- Raspberry Pi 4B (8 GB)
- Raspberry Pi Camera

## Software

- Python 3.x
- YOLO11 / Ultralytics
- ONNX Runtime
- OpenCV
- NumPy
- Pillow
- piexif
- pymavlink
- Raspberry Pi `libcamera-still`

## Repository Structure

```text
skybotanics/
├── README.md
├── LICENSE
├── .gitignore
├── requirements-pi.txt
├── requirements-training.txt
│
├── training/
│   └── Model_training.py
│
├── raspberry_pi/
│   └── Raspberry_Pi_code.py
│
├── model/
│   ├── best.onnx
│   └── model.pt
│
├── docs/
│   ├── ARCHITECTURE.md
│   └── DEPLOYMENT.md
│
└── examples/
    ├── input/
    └── output/
```

## Model Training

The supplied training script initializes `yolo11l.pt` and trains it using `data.yaml` for 200 epochs with early stopping patience of 20.

The original training configuration is preserved in `training/Model_training.py`.

The dataset and `data.yaml` are intentionally not included in this repository because the supplied project files did not contain the dataset configuration.

To train the model, install the training dependency:

```bash
pip install -r requirements-training.txt
```

Then place the appropriate `data.yaml` and dataset in the training environment and run:

```bash
python training/Model_training.py
```

## Raspberry Pi Deployment

The Raspberry Pi application uses:

- `libcamera-still` to capture a 640x480 image.
- OpenCV and NumPy for preprocessing.
- ONNX Runtime to run `best.onnx`.
- OpenCV NMS for filtering detections.
- MAVLink/Pixhawk for GPS coordinates.
- piexif to store GPS information in the output JPEG.

Install dependencies on the Raspberry Pi:

```bash
pip install -r requirements-pi.txt
```

Make sure the trained model has been converted to the ONNX format required by the Raspberry Pi deployment, and that `Raspberry_Pi_code.py` is available.

The final trained model is maintained as:

```text
model/model.pt
```

The Raspberry Pi deployment requires the corresponding ONNX deployment artifact, but that generated artifact is intentionally kept outside this GitHub repository.

and connects to Pixhawk using:

```text
/dev/ttyACM0
baud: 57600
```

Run:

```bash
cd raspberry_pi
python Raspberry_Pi_code.py
```

## Detection Output

When a plant is detected, the application:

1. Captures the image.
2. Runs ONNX inference.
3. Applies confidence filtering and NMS.
4. Draws the detected class and confidence on the image.
5. Reads latitude, longitude and altitude from Pixhawk.
6. Stores latitude and longitude in the JPEG EXIF GPS fields.
7. Saves the image under:

```text
/home/pi/detections/
```

Output filenames follow the pattern:

```text
plant_<unix_timestamp>.jpg
```

## Important Deployment Notes

The current final Raspberry Pi program is a hardware-specific deployment script. It assumes:

- Raspberry Pi camera utilities are installed.
- `libcamera-still` is available.
- Pixhawk is connected at `/dev/ttyACM0`.
- The Pixhawk is publishing GPS information.
- `best.onnx` is available to the process.
- The Raspberry Pi has the required Python packages.

The code supplied with this repository is preserved as the project's final implementation. No claims about model accuracy are made here because the supplied files do not contain the evaluation report or validation metrics.

## Model Files

The repository includes the supplied:

- `model/model.pt` - final trained lightweight model selected for the project.

The ONNX deployment artifact is intentionally not included in this repository.

## Documentation

See:

- `docs/ARCHITECTURE.md` for the system architecture and data flow.
- `docs/DEPLOYMENT.md` for Raspberry Pi setup and operation.

## Future Enhancements

Potential future improvements include:

- Real-time video inference.
- Improved detection result logging.
- Numerical plant-count reporting.
- GPS/altitude metadata logging in a CSV or database.
- Model performance benchmarking on Raspberry Pi.
- Web-based visualization of geotagged detections.
- Autonomous mission integration.

## Author

Nischay Gujjula

## License

This project is released under the MIT License. See `LICENSE`.
