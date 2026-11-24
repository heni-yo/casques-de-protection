import csv
import shutil
from pathlib import Path

source = Path("donnees/roboflow_v2")
destination = Path("donnees/yolo")

# Repartir d'un dossier vide pour éviter de garder d'anciennes images
if destination.exists():
    shutil.rmtree(destination)

# Créer les dossiers de chaque lot
for lot in ["entrainement", "validation", "test"]:
    (destination / lot / "images").mkdir(parents=True)
    (destination / lot / "labels").mkdir()

# Lire le CSV une ligne à la fois
with open("listes/corpus_roboflow.csv", encoding="utf-8") as fichier:
    for ligne in csv.DictReader(fichier):
        origine = source / ligne["origine"]
        lot = destination / ligne["lot"]

        # Copier la photo dans son lot
        image = origine / "images" / ligne["image"]
        shutil.copy(image, lot / "images")

        # Pour photo.jpg, lire les annotations dans photo.txt
        nom_label = image.stem + ".txt"
        label_source = origine / "labels" / nom_label
        label_destination = lot / "labels" / nom_label

        boites = []
        for annotation in label_source.read_text().splitlines():
            champs = annotation.split()
            if champs and champs[0] in ("0", "1"):
                boites.append(annotation)

        label_destination.write_text("\n".join(boites))

# Indiquer à YOLO où trouver les images et comment nommer les classes
config = f"""path: {destination.resolve().as_posix()}
train: entrainement/images
val: validation/images
test: test/images
names:
  0: sans_casque
  1: avec_casque
"""

(destination / "casques.yaml").write_text(config)