import io
import sqlite3
import uuid
from math import ceil

from fastapi import APIRouter, Depends, Form, HTTPException, Response, UploadFile
from fastapi.responses import FileResponse
from PIL import Image, ImageOps

from serveur.base import base, dossier_donnees, en_utc, journaliser, maintenant
from serveur.comptes import autoriser, utilisateur_connecte

routeur = APIRouter()
dossier_images = dossier_donnees / "images"
dossier_images.mkdir(parents=True, exist_ok=True)
TAILLE_MAX = 20 * 1024 * 1024
EXTENSIONS = {"JPEG": ".jpg", "PNG": ".png"}


def controler_image(contenu):
    if not contenu:
        raise HTTPException(400, "Le fichier est vide")
    if len(contenu) > TAILLE_MAX:
        raise HTTPException(413, "La photo dépasse 20 Mo")

    # On vérifie le contenu réel du fichier et son orientation sur le téléphone.
    try:
        with Image.open(io.BytesIO(contenu)) as photo:
            if photo.format not in EXTENSIONS:
                raise HTTPException(415, "Choisissez une photo JPEG ou PNG")
            if min(photo.size) < 64 or max(photo.size) > 10000:
                raise HTTPException(400, "Chaque côté doit mesurer entre 64 et 10 000 pixels")
            largeur, hauteur = ImageOps.exif_transpose(photo).size
            return EXTENSIONS[photo.format], largeur, hauteur
    except (OSError, Image.DecompressionBombError):
        raise HTTPException(400, "Image invalide ou endommagée")


def verifier_id_client(texte):
    try:
        return str(uuid.UUID(texte))
    except ValueError:
        raise HTTPException(400, "Identifiant d'envoi invalide")


def trouver_image(numero, utilisateur, connexion):
    # On vérifie le propriétaire avant de montrer la photo ou ses résultats.
    image = connexion.execute("SELECT * FROM image WHERE id = ?", (numero,)).fetchone()
    if image is None:
        raise HTTPException(404, "Image introuvable")
    if utilisateur["role"] == "operateur" and image["auteur_id"] != utilisateur["id"]:
        raise HTTPException(403, "Cette image appartient à un autre utilisateur")
    return image


@routeur.post("/images", status_code=201)
def recevoir_image(
    reponse: Response,
    fichier: UploadFile,
    id_client: str = Form(""),
    date_capture: str | None = Form(None),
    provenance_date: str = Form("inconnue"),
    utilisateur=Depends(utilisateur_connecte),
    connexion=Depends(base),
):
    autoriser(utilisateur, "operateur", "responsable")
    id_client = verifier_id_client(id_client)
    auteur = utilisateur["id"]

    if date_capture:
        try:
            date_capture = en_utc(date_capture)
        except ValueError:
            raise HTTPException(400, "Date de capture invalide")
    else:
        date_capture = None
        provenance_date = "inconnue"

    contenu = fichier.file.read(TAILLE_MAX + 1)
    extension, largeur, hauteur = controler_image(contenu)
    nom = uuid.uuid4().hex + extension
    original = fichier.filename or "photo"

    # Si la photo a déjà été envoyée, SQLite n'ajoute aucune ligne.
    ajout = connexion.execute(
        """INSERT INTO image (id_client, fichier, nom_original, taille, largeur, hauteur,
                              date_capture, provenance_date_capture, date_reception, auteur_id)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT(auteur_id, id_client) DO NOTHING""",
        (id_client, nom, original, len(contenu), largeur, hauteur,
         date_capture, provenance_date, maintenant(), auteur),
    )
    if ajout.rowcount == 0:
        ancienne = connexion.execute(
            "SELECT id FROM image WHERE auteur_id = ? AND id_client = ?", (auteur, id_client)
        ).fetchone()
        reponse.status_code = 200
        return dict(trouver_image(ancienne["id"], utilisateur, connexion))

    # On garde le fichier original sur le disque et sa fiche dans SQLite.
    chemin = dossier_images / nom
    try:
        chemin.write_bytes(contenu)
        journaliser(connexion, "image_recue", auteur, ajout.lastrowid, original)
        connexion.commit()
    except (OSError, sqlite3.Error):
        connexion.rollback()
        chemin.unlink(missing_ok=True)
        raise HTTPException(500, "Impossible de sauvegarder la photo")
    return dict(trouver_image(ajout.lastrowid, utilisateur, connexion))


@routeur.get("/images")
def lister_images(page: int = 1, utilisateur=Depends(utilisateur_connecte), connexion=Depends(base)):
    # La galerie lit les fiches des photos sans charger les fichiers en mémoire.
    # Un opérateur ne peut consulter que ses propres images.
    auteur_id = utilisateur["id"] if utilisateur["role"] == "operateur" else None
    requete = """
        SELECT image.id, image.date_reception, utilisateur.nom AS auteur,
               (SELECT etat FROM analyse WHERE image_id = image.id ORDER BY id DESC LIMIT 1) AS etat
        FROM image LEFT JOIN utilisateur ON utilisateur.id = image.auteur_id
        WHERE ? IS NULL OR image.auteur_id = ?
        ORDER BY image.id DESC
    """
    images = [dict(ligne) for ligne in connexion.execute(requete, (auteur_id, auteur_id))]

    # On arrondit au-dessus pour garder la dernière page même si elle est incomplète.
    par_page = 12
    total = len(images)
    pages = max(1, ceil(total / par_page))
    page = min(max(1, page), pages)
    debut = (page - 1) * par_page
    return {"page": page, "pages": pages, "total": total, "images": images[debut:debut + par_page]}


@routeur.get("/images/{numero}")
def voir_image(numero: int, utilisateur=Depends(utilisateur_connecte), connexion=Depends(base)):
    return dict(trouver_image(numero, utilisateur, connexion))


@routeur.get("/images/{numero}/fichier")
def telecharger_fichier(numero: int, utilisateur=Depends(utilisateur_connecte), connexion=Depends(base)):
    image = trouver_image(numero, utilisateur, connexion)
    return FileResponse(dossier_images / image["fichier"])


@routeur.get("/images/{numero}/miniature")
def miniature(numero: int, utilisateur=Depends(utilisateur_connecte), connexion=Depends(base)):
    image = trouver_image(numero, utilisateur, connexion)
    photo = ImageOps.exif_transpose(Image.open(dossier_images / image["fichier"])).convert("RGB")
    photo.thumbnail((300, 300))
    tampon = io.BytesIO()
    photo.save(tampon, "JPEG")
    return Response(tampon.getvalue(), media_type="image/jpeg")
