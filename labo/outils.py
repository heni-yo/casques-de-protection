from pathlib import Path
from ultralytics import YOLO

modele = YOLO("runs/detect/entrainement/weights/best.pt")
SANS_CASQUE = 0


def iou(a, b):
    largeur = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    hauteur = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    commun = largeur * hauteur
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - commun
    return commun / union


def predire(lot):
    images = sorted(Path(f"donnees/yolo/{lot}/images").glob("*.jpg"))
    predictions = modele.predict([str(i) for i in images], conf=0.01, verbose=False)
    resultats = []
    for image, prediction in zip(images, predictions):
        hauteur, largeur = prediction.orig_shape
        verites = []
        etiquette = Path(f"donnees/yolo/{lot}/labels") / (image.stem + ".txt")
        for ligne in etiquette.read_text().splitlines():
            classe, x, y, l, h = map(float, ligne.split())
            boite = [(x - l / 2) * largeur, (y - h / 2) * hauteur, (x + l / 2) * largeur, (y + h / 2) * hauteur]
            verites.append((int(classe), boite))
        detections = []
        for classe, score, boite in zip(prediction.boxes.cls, prediction.boxes.conf, prediction.boxes.xyxy):
            detections.append((int(classe), float(score), boite.tolist()))
        resultats.append({"image": image.name, "verites": verites, "detections": detections})
    return resultats


def compter(resultat, seuil):
    gardees = [d for d in resultat["detections"] if d[1] >= seuil]
    alertes = sorted([d for d in gardees if d[0] == SANS_CASQUE], key=lambda d: -d[1])
    vraies = [v[1] for v in resultat["verites"] if v[0] == SANS_CASQUE]

    trouvees = set()
    for classe, score, boite in alertes:
        meilleur_iou, numero = 0, None
        for i, vraie in enumerate(vraies):
            valeur = iou(boite, vraie)
            if i not in trouvees and valeur > meilleur_iou:
                meilleur_iou, numero = valeur, i
        if meilleur_iou >= 0.5:
            trouvees.add(numero)

    vp = len(trouvees)
    fp = len(alertes) - vp
    fn = len(vraies) - vp
    ecart = abs(len(gardees) - len(resultat["verites"]))
    return vp, fp, fn, ecart
