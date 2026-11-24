import csv
import random
from collections import Counter
from pathlib import Path

from PIL import Image
import imagehash


# 1. Trouver les images et mélanger leur ordre

dossier = Path("donnees/roboflow_v2")
nombre_voulu = 500
seuil_doublon = 4
seuil_scene = 12

toutes_les_images = sorted(dossier.glob("*/images/*.jpg"))

random.seed(2026)  # Permet de retrouver le même mélange
random.shuffle(toutes_les_images)


# 2. Choisir jusqu'à 500 images en évitant les doublons

images_choisies = []
empreintes = []
doublons_ecartes = 0

for chemin in toutes_les_images:
    with Image.open(chemin) as image:
        empreinte = imagehash.phash(image)

    # Plus la distance entre deux empreintes est petite,
    # plus les deux images se ressemblent.
    est_un_doublon = False

    for empreinte_existante in empreintes:
        distance = empreinte - empreinte_existante

        if distance <= seuil_doublon:
            est_un_doublon = True
            break  # On a trouvé un doublon, on arrête de comparer

    if est_un_doublon:
        doublons_ecartes += 1
        continue  # On passe à l'image suivante

    images_choisies.append(chemin)
    empreintes.append(empreinte)

    if len(images_choisies) == nombre_voulu:
        break


# 3. Mettre les images qui se ressemblent dans le même groupe

nombre_images = len(images_choisies)

# Au départ, chaque image a son propre numéro de groupe.
# Par exemple, avec 4 images, on commence avec [0, 1, 2, 3].
groupes = list(range(nombre_images))

for i in range(nombre_images):
    # Comparer l'image i avec toutes les images placées avant elle.
    # Par exemple, si i vaut 3, alors j prend les valeurs 0, 1 et 2.
    for j in range(i):
        distance = empreintes[i] - empreintes[j]

        if distance <= seuil_scene:
            ancien_groupe = groupes[i]
            groupe_a_rejoindre = groupes[j]

            # Toutes les images de l'ancien groupe rejoignent l'autre groupe.
            for position in range(nombre_images):
                if groupes[position] == ancien_groupe:
                    groupes[position] = groupe_a_rejoindre


# 4. Répartir les groupes entre entraînement, validation et test

taille_des_groupes = Counter(groupes)
liste_groupes = sorted(taille_des_groupes)
random.shuffle(liste_groupes)

lot_du_groupe = {}
nombre_images_reparties = 0

# Avec 500 images, on vise 300 en entraînement et 100 en validation.
# Le test reçoit les images restantes.
fin_entrainement = nombre_images * 0.60
fin_validation = nombre_images * 0.80

for groupe in liste_groupes:
    if nombre_images_reparties < fin_entrainement:
        lot = "entrainement"
    elif nombre_images_reparties < fin_validation:
        lot = "validation"
    else:
        lot = "test"

    lot_du_groupe[groupe] = lot
    nombre_images_reparties += taille_des_groupes[groupe]


# 5. Enregistrer la répartition dans un fichier CSV

Path("listes").mkdir(exist_ok=True)

with open("listes/corpus_roboflow.csv", "w", newline="", encoding="utf-8") as fichier:
    ecrivain = csv.writer(fichier)
    ecrivain.writerow(["image", "origine", "groupe", "lot", "empreinte"])

    for i in range(nombre_images):
        chemin = images_choisies[i]
        origine = chemin.parent.parent.name
        groupe = groupes[i]
        lot = lot_du_groupe[groupe]

        ecrivain.writerow([chemin.name, origine, groupe, lot, empreintes[i]])


# 6. Compter les images et les têtes dans chaque lot

images_par_lot = Counter()
avec_casque = Counter()
sans_casque = Counter()

for i in range(nombre_images):
    chemin = images_choisies[i]
    groupe = groupes[i]
    lot = lot_du_groupe[groupe]

    images_par_lot[lot] += 1

    # Exemple : train/images/photo.jpg → train/labels/photo.txt
    nom_etiquette = chemin.stem + ".txt"
    etiquette = chemin.parent.parent / "labels" / nom_etiquette

    for ligne in etiquette.read_text().splitlines():
        classe = ligne.split()[0]  # Premier élément de la ligne YOLO

        if classe == "0":
            sans_casque[lot] += 1
        elif classe == "1":
            avec_casque[lot] += 1


# 7. Afficher les résultats

groupes_de_plusieurs_images = 0

for taille in taille_des_groupes.values():
    if taille > 1:
        groupes_de_plusieurs_images += 1

print("Doublons écartés :", doublons_ecartes)
print("Images choisies :", nombre_images)
print("Groupes :", len(liste_groupes))
print("Groupes de plus d'une image :", groupes_de_plusieurs_images)
print()

for lot in ["entrainement", "validation", "test"]:
    print(
        f"{lot} : {images_par_lot[lot]} images, "
        f"{avec_casque[lot]} avec casque, "
        f"{sans_casque[lot]} sans casque"
    )