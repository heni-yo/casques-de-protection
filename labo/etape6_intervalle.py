import csv
import random
from pathlib import Path
from statistics import quantiles

from outils import predire, compter


# 1. Charger le seuil choisi sur la validation et prédire sur les images de test
seuil = float(Path("listes/seuil.txt").read_text())
resultats_test = predire("test")

# Retrouver le groupe de chaque image à partir du CSV
groupe_par_image = {}

with open("listes/corpus_roboflow.csv") as fichier:
    for ligne in csv.DictReader(fichier):
        groupe_par_image[ligne["image"]] = ligne["groupe"]


# 2. Compter les résultats sur toutes les images de test
vp = 0
fp = 0
fn = 0
erreur_totale = 0
bilan_par_groupe = {}

for resultat in resultats_test:
    trouvees, fausses_alertes, manquees, ecart = compter(resultat, seuil)

    vp += trouvees
    fp += fausses_alertes
    fn += manquees
    erreur_totale += ecart

    # Garder aussi les comptes de chaque groupe pour l'intervalle de confiance
    groupe = groupe_par_image[resultat["image"]]

    if groupe not in bilan_par_groupe:
        bilan_par_groupe[groupe] = {"trouvees": 0, "manquees": 0}

    bilan_par_groupe[groupe]["trouvees"] += trouvees
    bilan_par_groupe[groupe]["manquees"] += manquees


# 3. Afficher les résultats du test
nombre_images = len(resultats_test)
nombre_tetes = vp + fn
nombre_alertes = vp + fp

print("Seuil utilisé :", seuil)
print("Têtes sans casque :", nombre_tetes)
print("Têtes trouvées :", vp)
print("Têtes manquées :", fn)

if nombre_alertes > 0:
    print(f"Précision : {vp / nombre_alertes:.1%}")

if nombre_tetes > 0:
    print(f"Rappel : {vp / nombre_tetes:.1%}")

if nombre_images > 0:
    print(f"Fausses alertes pour 100 images : {100 * fp / nombre_images:.1f}")
    print(f"Erreur moyenne de comptage : {erreur_totale / nombre_images:.2f} tête(s) par image")


# 4. Estimer l'intervalle de confiance du rappel par groupes
random.seed(2026)
groupes = list(bilan_par_groupe.values())
rappels = []
if nombre_tetes > 0:
    for _ in range(2000):
        # Tirer autant de groupes qu'au départ. Un groupe peut être tiré plusieurs fois.
        tirage = random.choices(groupes, k=len(groupes))

        trouvees = 0
        manquees = 0
        for groupe in tirage:
            trouvees += groupe["trouvees"]
            manquees += groupe["manquees"]

        # Le rappel est calculable si le tirage contient au moins une tête sans casque.
        if trouvees + manquees > 0:
            rappels.append(trouvees / (trouvees + manquees))

if len(rappels) >= 2:
    # Diviser les rappels en 40 parts : chaque part représente 2,5 %.
    bornes = quantiles(rappels, n=40, method="inclusive")
    print(f"IC à 95 % du rappel : [{bornes[0]:.1%}, {bornes[-1]:.1%}]")