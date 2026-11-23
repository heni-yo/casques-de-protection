import uuid
from pathlib import Path
from fastapi import FastAPI, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, ImageOps
from ultralytics import YOLO

racine = Path(__file__).parent.parent
dossier_images = Path(__file__).parent / "images"
dossier_images.mkdir(exist_ok=True)

modele = YOLO(racine / "runs/detect/entrainement/weights/best.pt")
seuil = float((racine / "listes/seuil.txt").read_text())

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.post("/images")
async def recevoir_image(fichier: UploadFile):
    contenu = await fichier.read()
    nom = uuid.uuid4().hex + Path(fichier.filename).suffix.lower()
    (dossier_images / nom).write_bytes(contenu)
    return {"nom": nom, "taille": len(contenu)}


@app.get("/images")
def lister_images():
    return [chemin.name for chemin in sorted(dossier_images.iterdir())]


@app.post("/detecter")
async def detecter(fichier: UploadFile):
    image = ImageOps.exif_transpose(Image.open(fichier.file)).convert("RGB")
    resultat = modele.predict(image, conf=seuil, verbose=False)[0]
    return [
        {"classe": resultat.names[int(c)], "score": float(s), "boite": b.tolist()}
        for c, s, b in zip(resultat.boxes.cls, resultat.boxes.conf, resultat.boxes.xyxy)
    ]
