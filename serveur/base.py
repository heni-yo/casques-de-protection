import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

dossier_serveur = Path(__file__).parent
dossier_donnees = Path(os.environ.get("CASQUES_DONNEES", dossier_serveur / "donnees"))
chemin_base = dossier_donnees / "casques.db"


def connecter():
    dossier_donnees.mkdir(parents=True, exist_ok=True)
    connexion = sqlite3.connect(chemin_base, check_same_thread=False)
    connexion.row_factory = sqlite3.Row
    connexion.execute("PRAGMA foreign_keys = ON")
    return connexion


def base():
    connexion = connecter()
    try:
        yield connexion
    finally:
        connexion.close()


def migrer():
    connexion = connecter()
    version = connexion.execute("PRAGMA user_version").fetchone()[0]
    for fichier in sorted((dossier_serveur / "migrations").glob("*.sql")):
        numero = int(fichier.name[:3])
        if numero > version:
            connexion.executescript(fichier.read_text(encoding="utf-8"))
            connexion.execute(f"PRAGMA user_version = {numero}")
            print("Migration appliquée :", fichier.name)
    connexion.close()


def maintenant():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def en_utc(texte):
    date = datetime.fromisoformat(texte)
    if date.tzinfo is None:
        raise ValueError("fuseau horaire manquant")
    return date.astimezone(timezone.utc).isoformat(timespec="seconds")
