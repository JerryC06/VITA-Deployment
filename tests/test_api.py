
from copy import deepcopy

from fastapi.testclient import TestClient

from app.api import app
from app.fhir_generator import form_to_bundle

client = TestClient(app)


def valid_bundle():
    """Generate a complete FHIR Bundle for testing."""
    return form_to_bundle({
        "Age": 54,
        "Sex": "M",
        "ChestPainType": "TA",
        "RestingBP": 140,
        "Cholesterol": 260,
        "FastingBS": 1,
        "RestingECG": "ST",
        "MaxHR": 150,
        "ExerciseAngina": "Y",
        "Oldpeak": 2.3,
        "ST_Slope": "Flat",
    })


def test_health():
    response = client.get("/health")
    assert response.status_code == 200


def test_valid_prediction():
    response = client.post("/predict", json=valid_bundle())
    assert response.status_code == 200
    assert "probability" in response.json()
    assert "label" in response.json()


def test_empty_bundle():
    response = client.post("/predict", json={
        "resourceType": "Bundle",
        "entry": []
    })
    assert response.status_code == 422


def test_missing_entry():
    response = client.post("/predict", json={
        "resourceType": "Bundle"
    })
    assert response.status_code == 422


def test_wrong_resource_type():
    response = client.post("/predict", json={
        "resourceType": "Patient",
        "entry": [{}]
    })
    assert response.status_code == 422


def test_missing_clinical_features():
    response = client.post("/predict", json={
        "resourceType": "Bundle",
        "type": "collection",
        "entry": [{
            "resource": {
                "resourceType": "Patient",
                "id": "test-patient-001",
                "gender": "male",
                "birthDate": "1970-01-01"
            }
        }]
    })
    assert response.status_code == 422


def test_invalid_blood_pressure():
    bundle = deepcopy(valid_bundle())
    found_bp = False

    for entry in bundle["entry"]:
        resource = entry.get("resource", {})
        coding = resource.get("code", {}).get("coding", [])

        if any(c.get("code") == "8480-6" for c in coding):
            resource["valueQuantity"]["value"] = -20
            found_bp = True
            break

    assert found_bp, "Blood pressure Observation not found"

    response = client.post("/predict", json=bundle)

    assert response.status_code == 422
    assert "RestingBP" in response.json()["detail"]
