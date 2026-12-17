from fastapi.testclient import TestClient

from src.app import app

CLIENT = {"anciennete_mois": 2, "facture_mensuelle": 95.5,
          "appels_sav": 4, "type_contrat": "Mensuel"}


def test_health_endpoint():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"
        assert response.json()["model_loaded"] is True


def test_predict_high_risk():
    with TestClient(app) as client:
        response = client.post("/predict", json=CLIENT)
        assert response.status_code == 200
        assert response.json() == {"churn_prediction": 1, "risque": "Eleve",
                                   "donnees_recues": CLIENT}


def test_predict_validation_error():
    with TestClient(app) as client:
        for invalid in [{"facture_mensuelle": -50.0}, {"type_contrat": "Inconnu"},
                        {"appels_sav": 51}, {"anciennete_mois": "2"}]:
            response = client.post("/predict", json={**CLIENT, **invalid})
            assert response.status_code == 422
