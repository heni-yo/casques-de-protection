from ultralytics import YOLO

modele = YOLO("yolo11n.pt")

modele.train(
    data="donnees/yolo/casques.yaml",  # Chemins des images et noms des classes
    epochs=100,                       # Jusqu’à 100 passages sur les images d’entraînement
    patience=20,                      # Arrêt après 20 passages sans progrès en validation
    seed=2026,                        # Aide à reproduire l’expérience
    workers=0,                        # Charge les images dans le processus principal
    name="entrainement",              # Nom du dossier de résultats
    exist_ok=True,                     # Réutilise ce dossier si tu relances le script
)