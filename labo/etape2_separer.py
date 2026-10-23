import csv
import random
from collections import Counter
from pathlib import Path
from PIL import Image
import imagehash

dossier = Path("donnees/roboflow_v2")
graine = 2026
nb_images = 500
seuil_doublon = 4
seuil_scene = 12

toutes = sorted(dossier.glob("*/images/*.jpg"))
random.seed(graine)
random.shuffle(toutes)

choisies = []
empreintes = []
doublons_ecartes = 0

for chemin in toutes:
    empreinte = imagehash.phash(Image.open(chemin))
    if any(empreinte - autre <= seuil_doublon for autre in empreintes):
        doublons_ecartes += 1
        continue
    choisies.append(chemin)
    empreintes.append(empreinte)
    if len(choisies) == nb_images:
        break

groupes = list(range(nb_images))
for i in range(nb_images):
    for j in range(i):
        if empreintes[i] - empreintes[j] <= seuil_scene:
            ancien, nouveau = groupes[i], groupes[j]
            groupes = [nouveau if g == ancien else g for g in groupes]

liste_groupes = sorted(set(groupes))
random.shuffle(liste_groupes)

lot_du_groupe = {}
cumul = 0
for g in liste_groupes:
    if cumul < 0.6 * nb_images:
        lot_du_groupe[g] = "entrainement"
    elif cumul < 0.8 * nb_images:
        lot_du_groupe[g] = "validation"
    else:
        lot_du_groupe[g] = "test"
    cumul += groupes.count(g)

Path("listes").mkdir(exist_ok=True)
with open("listes/corpus_roboflow.csv", "w", newline="") as fichier:
    ecrivain = csv.writer(fichier)
    ecrivain.writerow(["image", "origine", "groupe", "lot", "empreinte"])
    for chemin, groupe, empreinte in zip(choisies, groupes, empreintes):
        origine = chemin.parent.parent.name
        ecrivain.writerow([chemin.name, origine, groupe, lot_du_groupe[groupe], empreinte])

print("Doublons ecartes :", doublons_ecartes)
print("Images choisies :", len(choisies))
print("Groupes :", len(liste_groupes))
print("Groupes de plus d'une image :", sum(1 for g in liste_groupes if groupes.count(g) > 1))
print()

images_par_lot = Counter()
tetes_par_lot = Counter()
for chemin, groupe in zip(choisies, groupes):
    lot = lot_du_groupe[groupe]
    images_par_lot[lot] += 1
    etiquette = chemin.parent.parent / "labels" / (chemin.stem + ".txt")
    for ligne in etiquette.read_text().splitlines():
        classe = ligne.split()[0]
        if classe == "0":
            tetes_par_lot[lot, "sans casque"] += 1
        if classe == "1":
            tetes_par_lot[lot, "avec casque"] += 1

for lot in ["entrainement", "validation", "test"]:
    print(f"{lot:13} : {images_par_lot[lot]:3} images, "
          f"{tetes_par_lot[lot, 'avec casque']:4} avec casque, "
          f"{tetes_par_lot[lot, 'sans casque']:4} sans casque")
