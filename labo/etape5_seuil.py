import matplotlib.pyplot as plt
from outils import predire, compter

validation = predire("validation")

seuils = [s / 100 for s in range(5, 96, 5)]
precisions, rappels, f1s = [], [], []

print("seuil  precision  rappel  F1    fausses alertes pour 100 images")
for seuil in seuils:
    vp = fp = fn = 0
    for resultat in validation:
        a, b, c, _ = compter(resultat, seuil)
        vp, fp, fn = vp + a, fp + b, fn + c
    precision = vp / (vp + fp) if vp + fp > 0 else 1
    rappel = vp / (vp + fn)
    f1 = 2 * precision * rappel / (precision + rappel) if precision + rappel > 0 else 0
    precisions.append(precision)
    rappels.append(rappel)
    f1s.append(f1)
    print(f"{seuil:.2f}   {precision:.2f}       {rappel:.2f}    {f1:.2f}  {fp / len(validation) * 100:.0f}")

choisi = seuils[f1s.index(max(f1s))]
print()
print("Seuil choisi sur la validation :", choisi)
with open("listes/seuil.txt", "w") as fichier:
    fichier.write(str(choisi))

plt.figure(figsize=(7, 4.5))
plt.plot(seuils, precisions, color="#2a78d6", label="Précision")
plt.plot(seuils, rappels, "--", color="#eb6834", label="Rappel")
plt.plot(seuils, f1s, ":", color="gray", label="F1")
plt.axvline(choisi, color="black", linewidth=0.8, label=f"Seuil choisi ({choisi})")
plt.title("Têtes sans casque : compromis selon le seuil (validation)")
plt.xlabel("Seuil de score")
plt.legend()
plt.tight_layout()
plt.savefig("runs/compromis_seuil.png", dpi=150)
