from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from serveur import analyses, annotations, comptes, historique, images
from serveur.base import initialiser_base

# Au démarrage, on prépare SQLite et on repère les analyses interrompues.
initialiser_base()
analyses.marquer_analyses_interrompues()

app = FastAPI(title="Casques de protection")
# Ionic et FastAPI utilisent des adresses différentes pendant le développement.
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# Chaque fichier regroupe les routes d'une partie du projet.
app.include_router(comptes.routeur)
app.include_router(images.routeur)
app.include_router(analyses.routeur)
app.include_router(annotations.routeur)
app.include_router(historique.routeur)
