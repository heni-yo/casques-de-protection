import csv
import matplotlib.pyplot as plt


# 1. Lire les résultats de chaque époque
epoques = []
pertes_train = []
pertes_val = []
map50 = []
map50_95 = []

with open("runs/detect/entrainement/results.csv", newline="") as fichier:
    for ligne in csv.DictReader(fichier):
        epoques.append(int(ligne["epoch"]))

        # La perte totale est la somme des trois pertes de YOLO.
        perte_train = (
            float(ligne["train/box_loss"])
            + float(ligne["train/cls_loss"])
            + float(ligne["train/dfl_loss"])
        )
        perte_val = (
            float(ligne["val/box_loss"])
            + float(ligne["val/cls_loss"])
            + float(ligne["val/dfl_loss"])
        )

        pertes_train.append(perte_train)
        pertes_val.append(perte_val)
        map50.append(float(ligne["metrics/mAP50(B)"]))
        map50_95.append(float(ligne["metrics/mAP50-95(B)"]))


# 2. Trouver l’époque qui a obtenu la meilleure mAP50-95
meilleur_score = max(map50_95)
position = map50_95.index(meilleur_score)
meilleure_epoque = epoques[position]


# 3. Tracer les deux graphiques côte à côte
figure, (pertes, scores) = plt.subplots(1, 2, figsize=(12, 4))

pertes.plot(epoques, pertes_train, label="Entraînement")
pertes.plot(epoques, pertes_val, label="Validation")
pertes.set_title("Perte totale")
pertes.set_xlabel("Époque")
pertes.legend()

scores.plot(epoques, map50, label="mAP50")
scores.plot(epoques, map50_95, label="mAP50-95")
scores.axvline(meilleure_epoque, linestyle=":", label="Meilleure époque")
scores.set_title("Scores de validation")
scores.set_xlabel("Époque")
scores.legend()

figure.tight_layout()
figure.savefig("runs/courbes_apprentissage.png")

print("Meilleure époque :", meilleure_epoque)