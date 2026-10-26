from ultralytics import YOLO

modele = YOLO("yolo11n.pt")

modele.train(
    data="donnees/yolo/casques.yaml",
    epochs=100,
    patience=20,
    imgsz=640,
    batch=16,
    seed=2026,
    deterministic=True,
    workers=0,
    name="entrainement",
    exist_ok=True,
)
