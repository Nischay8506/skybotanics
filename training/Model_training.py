from ultralytics import YOLO

if __name__ == "__main__":
    model = YOLO("yolo11l.pt")

    train_results = model.train(
        data="data.yaml",
        epochs=200,
        patience=20,
        device=0, 
    )
