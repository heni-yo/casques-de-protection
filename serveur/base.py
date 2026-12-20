import os
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from fastapi import HTTPException

dossier_serveur = Path(__file__).parent
# Ce dossier contient la base SQLite et les fichiers des photos.
dossier_donnees = Path(os.environ.get("CASQUES_DONNEES", dossier_serveur / "donnees"))
chemin_base = dossier_donnees / "casques.db"
VERSION_BASE = 8
FUSEAU = ZoneInfo("America/Toronto")


def connecter():
    dossier_donnees.mkdir(parents=True, exist_ok=True)
    connexion = sqlite3.connect(chemin_base, check_same_thread=False)
    connexion.row_factory = sqlite3.Row  # Permet de lire image["fichier"] par son nom.
    connexion.execute("PRAGMA foreign_keys = ON")
    return connexion


def base():
    # FastAPI partage cette connexion pendant la requête, puis la ferme.
    connexion = connecter()
    try:
        yield connexion
    finally:
        connexion.close()


def initialiser_base():
    connexion = connecter()
    try:
        # SQLite donne le numéro 0 à une nouvelle base.
        version = connexion.execute("PRAGMA user_version").fetchone()[0]
        if version == 0:
            schema = (dossier_serveur / "schema.sql").read_text(encoding="utf-8")
            connexion.executescript(f"BEGIN;\n{schema}\nPRAGMA user_version = {VERSION_BASE}; COMMIT;")
        elif version != VERSION_BASE:
            raise RuntimeError(f"Base incompatible (version {version}, version attendue {VERSION_BASE}).")
    finally:
        connexion.close()


# Les dates en base sont toutes en UTC. Le journal filtre les jours de Montréal.
def maintenant():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def en_utc(texte):
    moment = datetime.fromisoformat(texte)
    if moment.tzinfo is None:
        raise ValueError("Fuseau horaire manquant")
    return moment.astimezone(timezone.utc).isoformat(timespec="seconds")


def jour_en_utc(jour, jours_en_plus=0):
    try:
        minuit = datetime.strptime(jour, "%Y-%m-%d").replace(tzinfo=FUSEAU)
    except ValueError:
        raise HTTPException(400, "Date invalide, utilisez AAAA-MM-JJ")
    date = minuit + timedelta(days=jours_en_plus)
    return date.astimezone(timezone.utc).isoformat(timespec="seconds")


def journaliser(connexion, type_evenement, utilisateur_id, image_id=None, details=""):
    connexion.execute(
        "INSERT INTO evenement (date, type, utilisateur_id, image_id, details) VALUES (?, ?, ?, ?, ?)",
        (maintenant(), type_evenement, utilisateur_id, image_id, details),
    )
