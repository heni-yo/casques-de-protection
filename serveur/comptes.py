import hashlib
import hmac
import secrets
import sqlite3
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
from serveur.base import base, maintenant

ROLES = ("operateur", "responsable", "administrateur")

routeur = APIRouter()
porteur = HTTPBearer(auto_error=False)


class Identifiants(BaseModel):
    nom: str
    mot_de_passe: str


class NouveauCompte(BaseModel):
    nom: str
    mot_de_passe: str
    role: str


class Modification(BaseModel):
    role: str | None = None
    actif: bool | None = None
    mot_de_passe: str | None = None


def hacher_mot_de_passe(mot_de_passe):
    sel = secrets.token_hex(16)
    empreinte = hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode(), sel.encode(), 200_000)
    return sel + "$" + empreinte.hex()


def verifier_mot_de_passe(mot_de_passe, valeur_enregistree):
    sel, empreinte = valeur_enregistree.split("$")
    calcul = hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode(), sel.encode(), 200_000)
    return hmac.compare_digest(calcul.hex(), empreinte)


def verifier_regles(role, mot_de_passe):
    if role is not None and role not in ROLES:
        raise HTTPException(400, "Rôle inconnu : choisir operateur, responsable ou administrateur")
    if mot_de_passe is not None and len(mot_de_passe) < 8:
        raise HTTPException(400, "Le mot de passe doit contenir au moins 8 caractères")


def sans_mot_de_passe(utilisateur):
    donnees = dict(utilisateur)
    del donnees["mot_de_passe"]
    return donnees


def utilisateur_connecte(
    identifiants: HTTPAuthorizationCredentials | None = Depends(porteur),
    connexion=Depends(base),
):
    if identifiants is None:
        raise HTTPException(401, "Connexion requise")
    utilisateur = connexion.execute(
        "SELECT utilisateur.* FROM jeton JOIN utilisateur ON utilisateur.id = jeton.utilisateur_id "
        "WHERE jeton.valeur = ? AND utilisateur.actif = 1",
        (identifiants.credentials,),
    ).fetchone()
    if utilisateur is None:
        raise HTTPException(401, "Session invalide : veuillez vous reconnecter")
    return utilisateur


def autoriser(utilisateur, *roles):
    if utilisateur["role"] not in roles:
        raise HTTPException(403, "Action non permise pour votre rôle")


@routeur.post("/connexion")
def se_connecter(identifiants: Identifiants, connexion=Depends(base)):
    utilisateur = connexion.execute(
        "SELECT * FROM utilisateur WHERE nom = ? AND actif = 1", (identifiants.nom,)
    ).fetchone()
    if utilisateur is None or not verifier_mot_de_passe(identifiants.mot_de_passe, utilisateur["mot_de_passe"]):
        raise HTTPException(401, "Nom ou mot de passe incorrect")

    jeton = secrets.token_hex(32)
    connexion.execute(
        "INSERT INTO jeton (valeur, utilisateur_id, date_creation) VALUES (?, ?, ?)",
        (jeton, utilisateur["id"], maintenant()),
    )
    connexion.commit()
    return {"jeton": jeton, "utilisateur": sans_mot_de_passe(utilisateur)}


@routeur.post("/deconnexion")
def se_deconnecter(
    identifiants=Depends(porteur),
    utilisateur=Depends(utilisateur_connecte),
    connexion=Depends(base),
):
    connexion.execute("DELETE FROM jeton WHERE valeur = ?", (identifiants.credentials,))
    connexion.commit()
    return {"message": "Déconnexion réussie"}


@routeur.get("/moi")
def moi(utilisateur=Depends(utilisateur_connecte)):
    return sans_mot_de_passe(utilisateur)


@routeur.get("/utilisateurs")
def lister_utilisateurs(utilisateur=Depends(utilisateur_connecte), connexion=Depends(base)):
    autoriser(utilisateur, "administrateur")
    comptes = connexion.execute("SELECT * FROM utilisateur ORDER BY nom").fetchall()
    return [sans_mot_de_passe(compte) for compte in comptes]


@routeur.post("/utilisateurs")
def creer_utilisateur(compte: NouveauCompte, utilisateur=Depends(utilisateur_connecte), connexion=Depends(base)):
    autoriser(utilisateur, "administrateur")
    verifier_regles(compte.role, compte.mot_de_passe)
    if not compte.nom.strip():
        raise HTTPException(400, "Le nom est obligatoire")

    try:
        curseur = connexion.execute(
            "INSERT INTO utilisateur (nom, mot_de_passe, role, date_creation) VALUES (?, ?, ?, ?)",
            (compte.nom.strip(), hacher_mot_de_passe(compte.mot_de_passe), compte.role, maintenant()),
        )
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Ce nom d'utilisateur existe déjà")
    connexion.commit()

    nouveau = connexion.execute("SELECT * FROM utilisateur WHERE id = ?", (curseur.lastrowid,)).fetchone()
    return sans_mot_de_passe(nouveau)


@routeur.patch("/utilisateurs/{numero}")
def modifier_utilisateur(
    numero: int,
    modification: Modification,
    utilisateur=Depends(utilisateur_connecte),
    connexion=Depends(base),
):
    autoriser(utilisateur, "administrateur")
    verifier_regles(modification.role, modification.mot_de_passe)
    if numero == utilisateur["id"] and (modification.role is not None or modification.actif is False):
        raise HTTPException(400, "Vous ne pouvez pas retirer vos propres droits")
    if connexion.execute("SELECT id FROM utilisateur WHERE id = ?", (numero,)).fetchone() is None:
        raise HTTPException(404, "Utilisateur introuvable")

    if modification.role is not None:
        connexion.execute("UPDATE utilisateur SET role = ? WHERE id = ?", (modification.role, numero))
    if modification.actif is not None:
        connexion.execute("UPDATE utilisateur SET actif = ? WHERE id = ?", (int(modification.actif), numero))
    if modification.mot_de_passe is not None:
        nouveau_mot_de_passe = hacher_mot_de_passe(modification.mot_de_passe)
        connexion.execute("UPDATE utilisateur SET mot_de_passe = ? WHERE id = ?", (nouveau_mot_de_passe, numero))
    if modification.actif is False or modification.mot_de_passe is not None:
        connexion.execute("DELETE FROM jeton WHERE utilisateur_id = ?", (numero,))
    connexion.commit()

    compte = connexion.execute("SELECT * FROM utilisateur WHERE id = ?", (numero,)).fetchone()
    return sans_mot_de_passe(compte)
