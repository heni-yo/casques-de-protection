import hashlib
import threading
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from PIL import Image, ImageOps
from pydantic import BaseModel

from serveur.base import base, connecter, journaliser, maintenant
from serveur.comptes import autoriser, utilisateur_connecte
from serveur.images import dossier_images, trouver_image, verifier_id_client

racine = Path(__file__).parent.parent
NOM_MODELE = "yolo11n-casques"
FICHIER_MODELE = "runs/detect/entrainement/weights/best.pt"
seuil = float((racine / "listes/seuil.txt").read_text())

if (racine / FICHIER_MODELE).exists():
    from ultralytics import YOLO

    modele = YOLO(racine / FICHIER_MODELE)
    empreinte_modele = hashlib.sha256((racine / FICHIER_MODELE).read_bytes()).hexdigest()
else:
    modele = None
    empreinte_modele = None

verrou = threading.Lock()
routeur = APIRouter()


class DemandeAnalyse(BaseModel):
    id_client: str = ""


def detecter_tetes(source, seuil_utilise):
    if modele is None:
        raise RuntimeError("Service de détection indisponible : le fichier du modèle est introuvable")
    image = ImageOps.exif_transpose(Image.open(source)).convert("RGB")
    with verrou:
        resultat = modele.predict(image, conf=seuil_utilise, verbose=False)[0]
    return [
        {"classe": resultat.names[int(c)], "score": float(s), "boite": b.tolist()}
        for c, s, b in zip(resultat.boxes.cls, resultat.boxes.conf, resultat.boxes.xyxy)
    ]


def enregistrer_resultat(connexion, analyse_id, detections):
    # Plusieurs analyses peuvent utiliser la même version du modèle.
    connexion.execute(
        "INSERT OR IGNORE INTO version_modele (nom, fichier, empreinte, date_ajout) VALUES (?, ?, ?, ?)",
        (NOM_MODELE, FICHIER_MODELE, empreinte_modele, maintenant()),
    )
    version = connexion.execute("SELECT id FROM version_modele WHERE empreinte = ?", (empreinte_modele,)).fetchone()

    # Une ligne par tête détectée. Une liste vide est aussi un résultat valide.
    for detection in detections:
        x1, y1, x2, y2 = detection["boite"]
        connexion.execute(
            "INSERT INTO detection (analyse_id, classe, score, x1, y1, x2, y2) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (analyse_id, detection["classe"], detection["score"], x1, y1, x2, y2),
        )
    connexion.execute(
        "UPDATE analyse SET etat = 'termine', version_modele_id = ?, date_fin = ? WHERE id = ?",
        (version["id"], maintenant(), analyse_id),
    )


def marquer_analyses_interrompues():
    connexion = connecter()
    connexion.execute(
        "UPDATE analyse SET etat = 'echec', message_erreur = ?, date_fin = ? WHERE etat IN ('en_attente', 'en_cours')",
        ("Analyse interrompue par un redémarrage du serveur : relancez-la", maintenant()),
    )
    connexion.commit()
    connexion.close()


def lire_analyse(connexion, numero):
    analyse = connexion.execute(
        "SELECT analyse.*, version_modele.nom AS modele, version_modele.empreinte AS empreinte_modele "
        "FROM analyse LEFT JOIN version_modele ON version_modele.id = analyse.version_modele_id "
        "WHERE analyse.id = ?",
        (numero,),
    ).fetchone()
    if analyse is None:
        raise HTTPException(404, "Analyse introuvable")

    detections = connexion.execute(
        "SELECT * FROM detection WHERE analyse_id = ? ORDER BY score DESC", (numero,)
    ).fetchall()
    resultat = dict(analyse)
    resultat["detections"] = [
        {"classe": d["classe"], "score": d["score"], "boite": [d["x1"], d["y1"], d["x2"], d["y2"]]}
        for d in detections
    ]
    return resultat


@routeur.post("/images/{numero}/analyses")
def analyser_image(numero: int, demande: DemandeAnalyse, utilisateur=Depends(utilisateur_connecte), connexion=Depends(base)):
    autoriser(utilisateur, "operateur", "responsable")
    image = trouver_image(numero, utilisateur, connexion)
    id_client = verifier_id_client(demande.id_client)
    auteur = utilisateur["id"]

    # Si Ionic renvoie la même demande, on retrouve son résultat sans relancer YOLO.
    ajout = connexion.execute(
        """INSERT INTO analyse (image_id, demandeur_id, id_client, seuil, etat, date_demande)
           VALUES (?, ?, ?, ?, 'en_attente', ?)
           ON CONFLICT(demandeur_id, id_client) DO NOTHING""",
        (numero, auteur, id_client, seuil, maintenant()),
    )
    if ajout.rowcount == 0:
        ancienne = connexion.execute(
            "SELECT id, image_id FROM analyse WHERE demandeur_id = ? AND id_client = ?", (auteur, id_client)
        ).fetchone()
        if ancienne["image_id"] != numero:
            raise HTTPException(409, "Cette demande concerne une autre image.")
        return lire_analyse(connexion, ancienne["id"])

    analyse_id = ajout.lastrowid
    journaliser(connexion, "analyse_demandee", auteur, numero, f"analyse {analyse_id}")
    connexion.commit()

    # On attend le résultat de YOLO avant de répondre à Ionic.
    try:
        connexion.execute("UPDATE analyse SET etat = 'en_cours', date_debut = ? WHERE id = ?", (maintenant(), analyse_id))
        connexion.commit()

        chemin = dossier_images / image["fichier"]
        if not chemin.exists():
            raise RuntimeError("Le fichier de l'image est introuvable sur le serveur")
        detections = detecter_tetes(chemin, seuil)
        enregistrer_resultat(connexion, analyse_id, detections)
        details = f"analyse {analyse_id} : {len(detections)} tête(s), modèle {NOM_MODELE}, seuil {seuil}"
        journaliser(connexion, "analyse_terminee", auteur, numero, details)
    except Exception as erreur:
        # On annule les boîtes incomplètes et on garde la raison de l'échec.
        connexion.rollback()
        connexion.execute(
            "UPDATE analyse SET etat = 'echec', message_erreur = ?, date_fin = ? WHERE id = ?",
            (str(erreur), maintenant(), analyse_id),
        )
        journaliser(connexion, "analyse_echec", auteur, numero, str(erreur))

    connexion.commit()
    return lire_analyse(connexion, analyse_id)


@routeur.get("/images/{numero}/analyses")
def historique_analyses(numero: int, utilisateur=Depends(utilisateur_connecte), connexion=Depends(base)):
    trouver_image(numero, utilisateur, connexion)
    analyses = connexion.execute("SELECT id FROM analyse WHERE image_id = ? ORDER BY id DESC", (numero,)).fetchall()
    return [lire_analyse(connexion, analyse["id"]) for analyse in analyses]
