from pathlib import Path

dossier = Path("donnees/roboflow_v2")
classes = {"0": "head", "1": "helmet", "2": "person"}
boites = {"head": 0, "helmet": 0, "person": 0}

nb_images = 0
images_sans_tete = 0

for partie in ["train", "test"]:
    for fichier in (dossier / partie / "labels").glob("*.txt"):
        nb_images += 1
        contient_une_tete = False

        for ligne in fichier.read_text().splitlines():
            numero_classe = ligne.split()[0]
            nom = classes[numero_classe]
            boites[nom] += 1

            if nom in ("head", "helmet"):
                contient_une_tete = True

        if not contient_une_tete:
            images_sans_tete += 1

print("Images analysées :", nb_images)
print("Images sans tête annotée :", images_sans_tete)

for nom, nombre in boites.items():
    print(f"{nom} : {nombre} boîtes")

total_tetes = boites["head"] + boites["helmet"]
if total_tetes > 0:
    part_sans_casque = boites["head"] / total_tetes
    print(f"Têtes sans casque : {part_sans_casque:.1%}")