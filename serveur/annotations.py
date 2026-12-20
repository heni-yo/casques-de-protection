from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from serveur.base import base, journaliser, maintenant
from serveur.comptes import autoriser, utilisateur_connecte
from serveur.images import trouver_image

CLASSES = ("avec_casque", "sans_casque")

routeur = APIRouter()


class Boite(BaseModel):
    classe: str
    boite: list[float]


class NouvelleVersion(BaseModel):
    boites: list[Boite]


class Signalement(BaseModel):
    message: str


def verifier_boite(boite, image):
    if boite.classe not in CLASSES:
        raise HTTPException(400, "Classe inconnue : choisir avec_casque ou sans_casque")
    if len(boite.boite) != 4:
        raise HTTPException(400, "Une boîte doit avoir 4 coordonnées : x1, y1, x2, y2")
    x1, y1, x2, y2 = boite.boite
    # Les coins de la boîte sont mesurés en pixels sur la photo originale.
    if not (x1 < x2 and y1 < y2):
        raise HTTPException(400, "Boîte invalide : il faut x1 < x2 et y1 < y2")
    if image["largeur"] and (x1 < 0 or y1 < 0 or x2 > image["largeur"] or y2 > image["hauteur"]):
        raise HTTPException(400, "Boîte en dehors de l'image")


def lire_version(connexion, numero):
    # La validation est facultative. LEFT JOIN garde aussi les corrections en attente.
    annotation = connexion.execute(
        """SELECT annotation.*, auteur.nom AS auteur, validateur.nom AS validateur
           FROM annotation
           JOIN utilisateur AS auteur ON auteur.id = annotation.auteur_id
           LEFT JOIN utilisateur AS validateur ON validateur.id = annotation.validateur_id
           WHERE annotation.id = ?""",
        (numero,),
    ).fetchone()
    if annotation is None:
        raise HTTPException(404, "Annotation introuvable")

    boites = connexion.execute("SELECT * FROM annotation_boite WHERE annotation_id = ?", (numero,)).fetchall()
    resultat = dict(annotation)
    resultat["boites"] = []
    for ligne in boites:
        coins = [ligne["x1"], ligne["y1"], ligne["x2"], ligne["y2"]]
        resultat["boites"].append({"classe": ligne["classe"], "boite": coins})
    return resultat


@routeur.get("/images/{numero}/annotations")
def lister_versions(numero: int, utilisateur=Depends(utilisateur_connecte), connexion=Depends(base)):
    trouver_image(numero, utilisateur, connexion)
    versions = connexion.execute(
        "SELECT id FROM annotation WHERE image_id = ? ORDER BY numero DESC", (numero,)
    ).fetchall()
    return [lire_version(connexion, version["id"]) for version in versions]


@routeur.post("/images/{numero}/annotations", status_code=201)
def creer_version(
    numero: int, version: NouvelleVersion, utilisateur=Depends(utilisateur_connecte), connexion=Depends(base)
):
    autoriser(utilisateur, "responsable")
    image = trouver_image(numero, utilisateur, connexion)
    for boite in version.boites:
        verifier_boite(boite, image)

    # Pour chaque image, la première correction porte le numéro 1, puis 2, 3, etc.
    ajout = connexion.execute(
        """INSERT INTO annotation (image_id, numero, auteur_id, date_creation)
           SELECT ?, COALESCE(MAX(numero), 0) + 1, ?, ?
           FROM annotation WHERE image_id = ?""",
        (numero, utilisateur["id"], maintenant(), numero),
    )

    # Une correction sans boîte indique qu'il n'y a aucune tête.
    for boite in version.boites:
        x1, y1, x2, y2 = boite.boite
        connexion.execute(
            "INSERT INTO annotation_boite (annotation_id, classe, x1, y1, x2, y2) VALUES (?, ?, ?, ?, ?, ?)",
            (ajout.lastrowid, boite.classe, x1, y1, x2, y2),
        )
    correction = lire_version(connexion, ajout.lastrowid)
    details = f"version {correction['numero']} : {len(version.boites)} boîte(s)"
    journaliser(connexion, "correction", utilisateur["id"], numero, details)
    connexion.commit()
    return correction


@routeur.post("/annotations/{numero}/valider")
def valider_version(numero: int, utilisateur=Depends(utilisateur_connecte), connexion=Depends(base)):
    autoriser(utilisateur, "responsable")
    annotation = lire_version(connexion, numero)
    trouver_image(annotation["image_id"], utilisateur, connexion)
    if annotation["date_validation"] is None:
        connexion.execute(
            "UPDATE annotation SET validateur_id = ?, date_validation = ? WHERE id = ?",
            (utilisateur["id"], maintenant(), numero),
        )
        journaliser(connexion, "validation", utilisateur["id"], annotation["image_id"], f"version {annotation['numero']}")
        connexion.commit()
    return lire_version(connexion, numero)


@routeur.post("/images/{numero}/signalements", status_code=201)
def signaler(numero: int, signalement: Signalement, utilisateur=Depends(utilisateur_connecte), connexion=Depends(base)):
    autoriser(utilisateur, "operateur", "responsable")
    trouver_image(numero, utilisateur, connexion)
    if not signalement.message.strip():
        raise HTTPException(400, "Décrivez la détection à corriger")
    journaliser(connexion, "signalement", utilisateur["id"], numero, signalement.message.strip())
    connexion.commit()
    return {"message": "Signalement envoyé au responsable"}
