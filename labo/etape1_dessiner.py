from pathlib import Path
from PIL import Image, ImageDraw

dossier = Path("donnees/roboflow_v2/train")
nom = "000001_jpg.rf.fddb09e33a544e332617f8ceb53ee805"
couleurs = {"0": "red", "1": "lime", "2": "blue"}

image = Image.open(dossier / "images" / (nom + ".jpg"))
dessin = ImageDraw.Draw(image)
largeur, hauteur = image.size

for ligne in (dossier / "labels" / (nom + ".txt")).read_text().splitlines():
    classe, x, y, l, h = ligne.split()
    x, y, l, h = float(x) * largeur, float(y) * hauteur, float(l) * largeur, float(h) * hauteur
    gauche, haut = x - l / 2, y - h / 2
    droite, bas = x + l / 2, y + h / 2
    dessin.rectangle([gauche, haut, droite, bas], outline=couleurs[classe], width=3)
    print(classe, round(gauche), round(haut), round(droite), round(bas))

Path("runs").mkdir(exist_ok=True)
image.save("runs/apercu_boites.jpg")
print("Image enregistree : runs/apercu_boites.jpg")
