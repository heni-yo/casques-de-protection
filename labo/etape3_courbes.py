import csv
import matplotlib.pyplot as plt

with open("runs/detect/entrainement/results.csv") as fichier:
    lignes = list(csv.DictReader(fichier))

epoques = [int(l["epoch"]) for l in lignes]
perte_entrainement = [float(l["train/box_loss"]) + float(l["train/cls_loss"]) + float(l["train/dfl_loss"]) for l in lignes]
perte_validation = [float(l["val/box_loss"]) + float(l["val/cls_loss"]) + float(l["val/dfl_loss"]) for l in lignes]
map50 = [float(l["metrics/mAP50(B)"]) for l in lignes]
map50_95 = [float(l["metrics/mAP50-95(B)"]) for l in lignes]
meilleure = epoques[map50_95.index(max(map50_95))]

figure, (gauche, droite) = plt.subplots(1, 2, figsize=(12, 4.5))

gauche.plot(epoques, perte_entrainement, color="#2a78d6", label="Entraînement")
gauche.plot(epoques, perte_validation, "--", color="#eb6834", label="Validation")
gauche.axvline(meilleure, color="gray", linestyle=":", label=f"Meilleure époque ({meilleure})")
gauche.set_title("Perte totale")
gauche.set_xlabel("Époque")
gauche.legend()

droite.plot(epoques, map50, color="#2a78d6", label="mAP@0,5")
droite.plot(epoques, map50_95, "--", color="#eb6834", label="mAP@0,5:0,95")
droite.axvline(meilleure, color="gray", linestyle=":")
droite.set_title("Métriques sur la validation")
droite.set_xlabel("Époque")
droite.legend()

plt.tight_layout()
plt.savefig("runs/courbes_apprentissage.png", dpi=150)
print("Epoques effectuees :", len(epoques))
print("Meilleure epoque :", meilleure)
print(f"Perte finale : entrainement {perte_entrainement[-1]:.2f}, validation {perte_validation[-1]:.2f}")
print("Graphique enregistre : runs/courbes_apprentissage.png")
