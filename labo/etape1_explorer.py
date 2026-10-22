from pathlib import Path
from collections import Counter
from PIL import Image

dossier = Path("donnees/roboflow_v2")
classes = ["head", "helmet", "person"]

nb_images = 0
nb_boites = Counter()
images_sans_tete = 0
largeurs_tetes = []
tailles_images = Counter()

for partie in ["train", "test"]:
    for etiquette in sorted((dossier / partie / "labels").glob("*.txt")):
        image = Image.open(dossier / partie / "images" / (etiquette.stem + ".jpg"))
        largeur_image, hauteur_image = image.size
        tailles_images[image.size] += 1
        nb_images += 1

        tetes = 0
        for ligne in etiquette.read_text().splitlines():
            classe, x, y, l, h = ligne.split()
            nom = classes[int(classe)]
            nb_boites[nom] += 1
            if nom != "person":
                tetes += 1
                largeurs_tetes.append(float(l) * largeur_image)

        if tetes == 0:
            images_sans_tete += 1

print("Images :", nb_images)
print("Images sans tete :", images_sans_tete)
print()

total_tetes = nb_boites["head"] + nb_boites["helmet"]
for nom in classes:
    print(f"{nom:7} : {nb_boites[nom]:6} boites")
print(f"Part des tetes sans casque : {nb_boites['head'] / total_tetes:.1%}")
print(f"Tetes par image (moyenne) : {total_tetes / nb_images:.1f}")
print()

tres_petites = sum(1 for l in largeurs_tetes if l < 16)
petites = sum(1 for l in largeurs_tetes if 16 <= l < 32)
print(f"Tetes de moins de 16 pixels de large : {tres_petites / total_tetes:.1%}")
print(f"Tetes de 16 a 32 pixels de large : {petites / total_tetes:.1%}")
print()

print("Tailles d'images les plus frequentes :")
for taille, nombre in tailles_images.most_common(5):
    print(" ", taille, ":", nombre)
