import uuid
from pathlib import Path
from fastapi import Depends, FastAPI, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, ImageOps
from ultralytics import YOLO
from serveur.base import base, dossier_donnees, en_utc, maintenant, migrer
from serveur.comptes import autoriser, routeur as routeur_comptes, utilisateur_connecte

racine = Path(__file__).parent.parent
dossier_images = dossier_donnees / "images"
dossier_images.mkdir(parents=True, exist_ok=True)

migrer()
modele = YOLO(racine / "runs/detect/entrainement/weights/best.pt")
seuil = float((racine / "listes/seuil.txt").read_text())

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.include_router(routeur_comptes)


@app.post("/images")
def recevoir_image(
    fichier: UploadFile,
    date_capture: str | None = Form(None),
    provenance_date: str = Form("inconnue"),
    utilisateur=Depends(utilisateur_connecte),
    connexion=Depends(base),
):
    autoriser(utilisateur, "operateur", "responsable")
    if date_capture:
        try:
            date_capture = en_utc(date_capture)
        except ValueError:
            raise HTTPException(400, "Date de capture invalide : exemple attendu 2026-12-17T14:30:00Z")
    else:
        date_capture = None
        provenance_date = "inconnue"

    contenu = fichier.file.read()
    nom = uuid.uuid4().hex + Path(fichier.filename).suffix.lower()
    (dossier_images / nom).write_bytes(contenu)

    curseur = connexion.execute(
        "INSERT INTO image (fichier, nom_original, taille, date_capture, provenance_date_capture, date_reception, "
        "auteur_id) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (nom, fichier.filename, len(contenu), date_capture, provenance_date, maintenant(), utilisateur["id"]),
    )
    connexion.commit()
    image = connexion.execute("SELECT * FROM image WHERE id = ?", (curseur.lastrowid,)).fetchone()
    return dict(image)


@app.get("/images")
def lister_images(utilisateur=Depends(utilisateur_connecte), connexion=Depends(base)):
    if utilisateur["role"] == "operateur":
        images = connexion.execute(
            "SELECT * FROM image WHERE auteur_id = ? ORDER BY id DESC", (utilisateur["id"],)
        ).fetchall()
    else:
        images = connexion.execute("SELECT * FROM image ORDER BY id DESC").fetchall()
    return [dict(image) for image in images]


@app.post("/detecter")
def detecter(fichier: UploadFile):
    image = ImageOps.exif_transpose(Image.open(fichier.file)).convert("RGB")
    resultat = modele.predict(image, conf=seuil, verbose=False)[0]
    return [
        {"classe": resultat.names[int(c)], "score": float(s), "boite": b.tolist()}
        for c, s, b in zip(resultat.boxes.cls, resultat.boxes.conf, resultat.boxes.xyxy)
    ]
