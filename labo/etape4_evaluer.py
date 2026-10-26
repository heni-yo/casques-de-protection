from ultralytics import YOLO

modele = YOLO("runs/detect/entrainement/weights/best.pt")

resultats = modele.val(
    data="donnees/yolo/casques.yaml",
    split="test",
    workers=0,
    name="test",
    exist_ok=True,
)

print()
print("Resultats sur le test :")
for i, numero in enumerate(resultats.box.ap_class_index):
    precision, rappel, map50, map50_95 = resultats.box.class_result(i)
    f1 = 2 * precision * rappel / (precision + rappel)
    print(f"{resultats.names[numero]:12} precision {precision:.2f}  rappel {rappel:.2f}  "
          f"F1 {f1:.2f}  mAP50 {map50:.2f}  mAP50-95 {map50_95:.2f}")

print(f"{'global':12} mAP50 {resultats.box.map50:.2f}  mAP50-95 {resultats.box.map:.2f}")
print("Temps moyen par image (ms) :", {k: round(v, 1) for k, v in resultats.speed.items()})
