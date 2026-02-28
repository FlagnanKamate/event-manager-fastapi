from fastapi import FastAPI
from app.database import create_table
from app.routers import ingest, monitoring

# On crée l'application FastAPI
app = FastAPI(
    title="Event Manager",
    description="Service central de gestion des événements",
    version="1.0.0"
)

import os

# Au démarrage de l'application, on crée la table si elle n'existe pas
# et on lance le worker asynchrone (Fonctionnalité Bonus) si activé
from app.worker import start_worker

@app.on_event("startup")
def startup():
    create_table()
    if os.getenv("WORKER_ENABLED", "true").lower() == "true":
        start_worker()

# On connecte les routers à l'application
app.include_router(ingest.router)
app.include_router(monitoring.router)

# Route racine pour éviter le 404 sur http://localhost:8000/
@app.get("/")
def read_root():
    return {
        "message": "Bienvenue sur l'Event Manager API",
        "docs": "Visitez http://127.0.0.1:8000/docs pour la documentation interactive"
    }