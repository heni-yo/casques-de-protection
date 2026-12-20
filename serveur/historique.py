from fastapi import APIRouter, Depends

from serveur.base import base, jour_en_utc
from serveur.comptes import utilisateur_connecte

routeur = APIRouter()


@routeur.get("/evenements")
def journal(
    debut: str = "", fin: str = "",
    utilisateur=Depends(utilisateur_connecte), connexion=Depends(base),
):
    # Les points d'interrogation sont remplacés par les valeurs des filtres.
    requete = """
        SELECT evenement.*, utilisateur.nom AS utilisateur
        FROM evenement LEFT JOIN utilisateur ON utilisateur.id = evenement.utilisateur_id
        WHERE 1 = 1
    """
    valeurs = []
    # Un opérateur voit uniquement ses propres actions.
    if utilisateur["role"] == "operateur":
        requete += " AND evenement.utilisateur_id = ?"
        valeurs.append(utilisateur["id"])

    if debut:
        requete += " AND date >= ?"
        valeurs.append(jour_en_utc(debut))
    if fin:
        # On inclut toute la dernière journée, jusqu'à minuit le lendemain.
        requete += " AND date < ?"
        valeurs.append(jour_en_utc(fin, 1))

    requete += " ORDER BY evenement.id DESC LIMIT 100"
    lignes = connexion.execute(requete, valeurs).fetchall()
    return {"evenements": [dict(ligne) for ligne in lignes]}
