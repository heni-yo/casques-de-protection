import csv
import random
from outils import predire, compter

seuil = float(open("listes/seuil.txt").read())
test = predire("test")

with open("listes/corpus_roboflow.csv") as fichier:
    groupe_de = {ligne["image"]: ligne["groupe"] for ligne in csv.DictReader(fichier)}

vp = fp = fn = ecarts = 0
par_groupe = {}
tetes = []
for resultat in test:
    a, b, c, e = compter(resultat, seuil)
    vp, fp, fn, ecarts = vp + a, fp + b, fn + c, ecarts + e
    groupe = groupe_de[resultat["image"]]
    trouvees, ratees = par_groupe.get(groupe, (0, 0))
    par_groupe[groupe] = (trouvees + a, ratees + c)
    tetes += [1] * a + [0] * c

print("Seuil (choisi sur la validation) :", seuil)
print(f"Tetes sans casque : {vp + fn}, trouvees {vp}, ratees {fn}")
print(f"Precision {vp / (vp + fp):.2f}  Rappel {vp / (vp + fn):.2f}")
print(f"Fausses alertes pour 100 images : {fp / len(test) * 100:.0f}")
print(f"Erreur de comptage moyenne : {ecarts / len(test):.2f} tete par image")
print()

random.seed(2026)
groupes = list(par_groupe.values())
rappels = []
for _ in range(2000):
    tirage = random.choices(groupes, k=len(groupes))
    rappels.append(sum(t[0] for t in tirage) / sum(t[0] + t[1] for t in tirage))
rappels.sort()

rappels_tetes = []
for _ in range(2000):
    tirage = random.choices(tetes, k=len(tetes))
    rappels_tetes.append(sum(tirage) / len(tirage))
rappels_tetes.sort()

print("Groupes dans le test :", len(groupes))
print("Groupes avec au moins une tete sans casque :", sum(1 for t in groupes if t[0] + t[1] > 0))
print(f"IC 95 % du rappel, par groupes (correct) : [{rappels[49]:.2f} ; {rappels[1949]:.2f}]")
print(f"IC 95 % du rappel, par tetes (trop etroit) : [{rappels_tetes[49]:.2f} ; {rappels_tetes[1949]:.2f}]")
