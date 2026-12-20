import secrets
import sqlite3

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
from serveur.base import base, journaliser, maintenant

ROLES = ("operateur", "responsable", "administrateur")

routeur = APIRouter()
porteur = HTTPBearer(auto_error=False)


class Identifiants(BaseModel):
    nom: str
    mot_de_passe: str


class NouveauCompte(Identifiants):
    role: str


def ajouter_compte(connexion, nom, mot_de_passe, role):
    # Même insertion pour le premier administrateur et les comptes créés dans Ionic.
    nom = nom.strip()
    if not nom or not mot_de_passe.strip():
        raise HTTPException(400, "Le nom et le mot de passe sont obligatoires.")
    if role not in ROLES:
        raise HTTPException(400, "Rôle inconnu")
    try:
        curseur = connexion.execute(
            "INSERT INTO utilisateur (nom, mot_de_passe, role, date_creation) VALUES (?, ?, ?, ?)",
            (nom, mot_de_passe, role, maintenant()),
        )
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Ce nom d'utilisateur existe déjà.")
    return {"id": curseur.lastrowid, "nom": nom, "role": role}


# FastAPI lit le jeton dans l'en-tête Authorization de chaque requête protégée.
def utilisateur_connecte(
    identifiants: HTTPAuthorizationCredentials | None = Depends(porteur),
    connexion=Depends(base),
):
    if identifiants is None:
        raise HTTPException(401, "Connexion requise")
    utilisateur = connexion.execute(
        "SELECT utilisateur.id, nom, role FROM jeton JOIN utilisateur ON utilisateur.id = jeton.utilisateur_id "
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
def se_connecter(demande: Identifiants, connexion=Depends(base)):
    # Démo locale uniquement. Le mot de passe fictif reste lisible dans SQLite.
    utilisateur = connexion.execute(
        "SELECT id, nom, role FROM utilisateur WHERE nom = ? AND mot_de_passe = ? AND actif = 1",
        (demande.nom.strip(), demande.mot_de_passe),
    ).fetchone()
    if utilisateur is None:
        raise HTTPException(401, "Nom ou mot de passe incorrect.")

    # Un nouveau jeton permet de rester connecté sur plusieurs appareils.
    jeton = secrets.token_hex(32)
    connexion.execute(
        "INSERT INTO jeton (valeur, utilisateur_id, date_creation) VALUES (?, ?, ?)",
        (jeton, utilisateur["id"], maintenant()),
    )
    connexion.commit()
    return {"jeton": jeton, "utilisateur": dict(utilisateur)}


@routeur.post("/deconnexion")
def se_deconnecter(
    identifiants=Depends(porteur),
    utilisateur=Depends(utilisateur_connecte),
    connexion=Depends(base),
):
    connexion.execute("DELETE FROM jeton WHERE valeur = ?", (identifiants.credentials,))
    connexion.commit()
    return {"message": "Déconnexion réussie"}


@routeur.get("/utilisateurs")
def lister_utilisateurs(utilisateur=Depends(utilisateur_connecte), connexion=Depends(base)):
    autoriser(utilisateur, "administrateur")
    comptes = connexion.execute("SELECT id, nom, role FROM utilisateur ORDER BY nom")
    return [dict(compte) for compte in comptes]


@routeur.post("/utilisateurs")
def creer_utilisateur(compte: NouveauCompte, utilisateur=Depends(utilisateur_connecte), connexion=Depends(base)):
    autoriser(utilisateur, "administrateur")
    nouveau = ajouter_compte(connexion, compte.nom, compte.mot_de_passe, compte.role)
    journaliser(connexion, "compte_cree", utilisateur["id"], details=f"{nouveau['nom']} ({compte.role})")
    connexion.commit()
    return nouveau
