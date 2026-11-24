from ultralytics import YOLO

# 1. Évaluer le modèle sur le lot de test
modele = YOLO("runs/detect/entrainement/weights/best.pt")

resultats = modele.val(
    data="donnees/yolo/casques.yaml",
    split="test",
    workers=0,
    name="test",
    exist_ok=True,
)

# 2. Afficher les résultats de chaque classe
metriques = resultats.box

for position, numero_classe in enumerate(metriques.ap_class_index):
    nom_classe = resultats.names[numero_classe]
    precision, rappel, ap50, ap50_95 = metriques.class_result(position)

    f1 = 0
    if precision + rappel > 0:
        f1 = 2 * precision * rappel / (precision + rappel)

    print(f"\nClasse : {nom_classe}")
    print(f"Précision : {precision:.2f}")
    print(f"Rappel : {rappel:.2f}")
    print(f"F1 : {f1:.2f}")
    print(f"AP50 : {ap50:.2f}")
    print(f"AP50-95 : {ap50_95:.2f}")

# 3. Afficher les moyennes sur les classes
print(f"\nmAP50 globale : {metriques.map50:.2f}")
print(f"mAP50-95 globale : {metriques.map:.2f}")

# 4. Afficher le temps moyen de chaque étape
for etape, temps in resultats.speed.items():
    print(f"{etape} : {temps:.1f} ms par image")