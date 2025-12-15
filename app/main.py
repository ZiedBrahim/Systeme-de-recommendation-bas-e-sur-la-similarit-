from fastapi import FastAPI
from .api import endpoints
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Système de Recommandation Temps Réel",
    description="Moteur hybride avec gestion des contraintes et faible latence."
)

app.include_router(endpoints.router, tags=["Recommandation"])

@app.get("/", summary="Statut de l'API")
def read_root():
    return {"message": "Le moteur de recommandation est opérationnel."}

# run server: uvicorn app.main:app --reload
# test: execute demo_cli.py