from typing import Any

from fastapi import FastAPI, HTTPException

from app.model import ModelNotReady, predict_summary
from app.fhir_generator import FormError

app = FastAPI(title="VITA Heart Disease Prediction API")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/predict")
def predict(bundle: dict[str, Any]):

    # Basic FHIR Bundle validation
    if (
        bundle.get("resourceType") != "Bundle"
        or not isinstance(bundle.get("entry"), list)
        or not bundle["entry"]
    ):
        raise HTTPException(
            status_code=422,
            detail="Expected a FHIR Bundle with a non-empty entry list."
        )

    try:
        result = predict_summary(bundle)
        return result

    except ModelNotReady:
        raise HTTPException(
            status_code=503,
            detail="Prediction model is not available."
        )

    except FormError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        ) from exc

    except (ValueError, TypeError, KeyError, IndexError):
        raise HTTPException(
            status_code=422,
            detail="Invalid or incomplete clinical data in FHIR Bundle."
        )
