from pathlib import Path
from ultralytics import YOLO

modele = YOLO("runs/detect/entrainement/weights/best.pt")
SANS_CASQUE = 0


def iou(a, b):
    # Chaque boîte contient les coordonnées de ses quatre bords.
    gauche_a, haut_a, droite_a, bas_a = a
    gauche_b, haut_b, droite_b, bas_b = b

    # Trouver les bords de la zone commune aux deux boîtes.
    gauche = max(gauche_a, gauche_b)
    haut = max(haut_a, haut_b)
    droite = min(droite_a, droite_b)
    bas = min(bas_a, bas_b)

    if droite <= gauche or bas <= haut:
        return 0.0

    aire_commune = (droite - gauche) * (bas - haut)
    aire_a = (droite_a - gauche_a) * (bas_a - haut_a)
    aire_b = (droite_b - gauche_b) * (bas_b - haut_b)
    aire_union = aire_a + aire_b - aire_commune

    return aire_commune / aire_union


def predire(lot):
    dossier = Path("donnees/yolo") / lot
    images = sorted((dossier / "images").glob("*.jpg"))
    resultats = []

    for image in images:
        # YOLO renvoie une liste. Ici, on lui donne une seule photo.
        prediction = modele.predict(str(image), conf=0.01, verbose=False)[0]
        hauteur, largeur = prediction.orig_shape

        # Lire les vraies boîtes dans le fichier d'annotations.
        verites = []
        etiquette = dossier / "labels" / (image.stem + ".txt")

        for ligne in etiquette.read_text().splitlines():
            classe, x, y, l, h = map(float, ligne.split())

            gauche = (x - l / 2) * largeur
            haut = (y - h / 2) * hauteur
            droite = (x + l / 2) * largeur
            bas = (y + h / 2) * hauteur

            boite = [gauche, haut, droite, bas]
            verites.append((int(classe), boite))

        # Récupérer les boîtes prédites par YOLO.
        detections = []
        for boite_predite in prediction.boxes:
            classe = int(boite_predite.cls.item())
            score = boite_predite.conf.item()
            boite = boite_predite.xyxy[0].tolist()
            detections.append((classe, score, boite))

        resultats.append({
            "image": image.name,
            "verites": verites,
            "detections": detections,
        })

    return resultats


def compter(resultat, seuil):
    # Garder les détections assez confiantes.
    gardees = []
    alertes = []

    for classe, score, boite in resultat["detections"]:
        if score >= seuil:
            gardees.append(boite)
            if classe == SANS_CASQUE:
                alertes.append((score, boite))

    # Examiner les alertes les plus confiantes en premier.
    alertes.sort(key=lambda alerte: alerte[0], reverse=True)

    # Récupérer les vraies têtes sans casque.
    vraies_tetes = []
    for classe, boite in resultat["verites"]:
        if classe == SANS_CASQUE:
            vraies_tetes.append(boite)

    # Associer chaque alerte à une seule vraie tête.
    tetes_trouvees = set()

    for score, boite_predite in alertes:
        meilleure_iou = 0
        meilleure_tete = None

        for numero, vraie_boite in enumerate(vraies_tetes):
            if numero in tetes_trouvees:
                continue

            chevauchement = iou(boite_predite, vraie_boite)
            if chevauchement > meilleure_iou:
                meilleure_iou = chevauchement
                meilleure_tete = numero

        if meilleure_iou >= 0.5:
            tetes_trouvees.add(meilleure_tete)

    vp = len(tetes_trouvees)
    fp = len(alertes) - vp
    fn = len(vraies_tetes) - vp

    # Ce dernier calcul compte les deux classes.
    ecart = abs(len(gardees) - len(resultat["verites"]))

    return vp, fp, fn, ecart