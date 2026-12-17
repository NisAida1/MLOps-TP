import os
from contextlib import asynccontextmanager
from typing import Literal

import mlflow.pyfunc
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

MODEL_URI = os.getenv("MODEL_URI", "models/production_model")


@asynccontextmanager
async def lifespan(app):
    app.state.model = None
    try:
        app.state.model = mlflow.pyfunc.load_model(MODEL_URI)
        print(f"Modèle chargé avec succès depuis : {MODEL_URI}", flush=True)
    except Exception as exc:
        print(f"Chargement impossible depuis {MODEL_URI} ({exc})", flush=True)
    yield
    app.state.model = None


app = FastAPI(title="Telco Churn Prediction API", version="1.0.0",
              description="Prédiction du risque de résiliation avec MLflow", lifespan=lifespan)


class ClientFeatures(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    anciennete_mois: int = Field(ge=0, le=120, description="Ancienneté en mois")
    facture_mensuelle: float = Field(gt=0, le=500, description="Facture mensuelle en euros")
    appels_sav: int = Field(ge=0, le=50, description="Nombre d'appels au SAV")
    type_contrat: Literal["Mensuel", "Un_an", "Deux_ans"]


@app.get("/health")
def health_check():
    return {"status": "ok", "model_loaded": app.state.model is not None, "model_uri": MODEL_URI}


@app.post("/predict")
def predict_churn(client: ClientFeatures):
    if app.state.model is None:
        raise HTTPException(status_code=503, detail="Modèle non disponible")
    data = client.model_dump()
    prediction = int(app.state.model.predict(pd.DataFrame([data]))[0])
    return {"churn_prediction": prediction, "risque": "Eleve" if prediction else "Faible",
            "donnees_recues": data}
