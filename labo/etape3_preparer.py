import csv
import shutil
from pathlib import Path

source = Path("donnees/roboflow_v2")
cible = Path("donnees/yolo")
shutil.rmtree(cible, ignore_errors=True)

with open("listes/corpus_roboflow.csv") as fichier:
    lignes = list(csv.DictReader(fichier))

for ligne in lignes:
    image = source / ligne["origine"] / "images" / ligne["image"]
    etiquette = source / ligne["origine"] / "labels" / (image.stem + ".txt")
    dossier_images = cible / ligne["lot"] / "images"
    dossier_labels = cible / ligne["lot"] / "labels"
    dossier_images.mkdir(parents=True, exist_ok=True)
    dossier_labels.mkdir(parents=True, exist_ok=True)

    shutil.copy(image, dossier_images)
    boites = [b for b in etiquette.read_text().splitlines() if b.split()[0] in ("0", "1")]
    (dossier_labels / etiquette.name).write_text("\n".join(boites))

config = f"""path: {cible.resolve().as_posix()}
train: entrainement/images
val: validation/images
test: test/images
names:
  0: sans_casque
  1: avec_casque
"""
(cible / "casques.yaml").write_text(config)
print(len(lignes), "images copiees dans", cible)
