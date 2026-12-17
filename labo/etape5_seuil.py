import matplotlib.pyplot as plt
from outils import predire, compter

predictions = list(predire("validation"))
if not predictions:
    raise ValueError("Aucune image dans le lot de validation.")

seuils = []
precisions = []
rappels = []
scores_f1 = []

print("Seuil | Précision | Rappel | F1 | Fausses alertes pour 100 images")

# Essayer les seuils de 5 % à 95 %, par pas de 5 %
for pourcentage in range(5, 100, 5):
    seuil = pourcentage / 100
    vp = 0
    fp = 0
    fn = 0

    for image in predictions:
        correctes, fausses_alertes, tetes_manquees, _ = compter(image, seuil)
        vp += correctes
        fp += fausses_alertes
        fn += tetes_manquees

    precision = vp / (vp + fp) if vp + fp > 0 else 1
    rappel = vp / (vp + fn) if vp + fn > 0 else 0

    # Formule du F1 directement avec les nombres de détections
    total_f1 = 2 * vp + fp + fn
    f1 = 2 * vp / total_f1 if total_f1 > 0 else 0

    seuils.append(seuil)
    precisions.append(precision)
    rappels.append(rappel)
    scores_f1.append(f1)

    alertes_pour_100 = 100 * fp / len(predictions)
    print(f"{seuil:.2f} | {precision:.2f} | {rappel:.2f} | {f1:.2f} | {alertes_pour_100:.0f}")

# Garder le seuil qui donne le meilleur F1
position = scores_f1.index(max(scores_f1))
meilleur_seuil = seuils[position]

print("Seuil choisi :", meilleur_seuil)
with open("listes/seuil.txt", "w") as fichier:
    fichier.write(str(meilleur_seuil))

# Tracer les trois scores selon le seuil
plt.plot(seuils, precisions, label="Précision")
plt.plot(seuils, rappels, label="Rappel")
plt.plot(seuils, scores_f1, label="F1")
plt.axvline(meilleur_seuil, linestyle=":", label="Seuil choisi")
plt.xlabel("Seuil de confiance")
plt.ylabel("Score")
plt.legend()
plt.savefig("runs/compromis_seuil.png")