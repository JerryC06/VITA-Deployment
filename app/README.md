# Demo application

The demo turns form values into a FHIR R4 `Bundle`, extracts the 11 clinical features and
scores the record with the trained Scikit-learn pipeline.

```text
Streamlit form
   │  form_to_bundle()          app/fhir_generator.py
   ▼
FHIR Bundle (Patient + 9 Observations)
   │  bundle_to_features()      app/fhir_parser.py
   │  bundle_to_model_input()   → one-row DataFrame, canonical column order
   ▼
Scikit-learn pipeline            app/model.py  (models/vita_heart_model.joblib)
   │
   ▼
probability + label              frontend/web.py, frontend/pages/results.py
```

## Files

| File | Purpose |
| --- | --- |
| `fhir_generator.py` | Validates and normalizes form values (numbers, ranges, allowed tokens) and builds the Bundle; also runnable as a script to print an example Bundle |
| `fhir_parser.py` | Bundle → feature dict / 11-value list / model DataFrame; missing BP or cholesterol becomes `0` (the training pipeline's missing marker) |
| `model.py` | Validates extracted values, loads the joblib pipeline and returns probability, label and the model input row |
| `api.py` | Optional FastAPI server exposing `GET /health` and `POST /predict` |
| *(UI)* | Streamlit pages live in [`frontend/`](../frontend/README.md); `app/` contains application logic and API endpoints |

## Run

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python -m streamlit run frontend/web.py
```

The model is committed at `models/vita_heart_model.joblib`; if it is missing, train it with
`python ml/train.py` (the dataset is at `data/heart.csv`).

## Input rules

| Field | Type | Allowed |
| --- | --- | --- |
| `Age` | integer | 18–120 |
| `Sex` | token | `M`, `F` |
| `ChestPainType` | token | `TA`, `ATA`, `NAP`, `ASY` |
| `RestingBP` | integer (mmHg) | 0–300; `0` = missing |
| `Cholesterol` | integer (mg/dL) | 0–600; `0` = missing |
| `FastingBS` | integer | 0, 1 |
| `RestingECG` | token | `Normal`, `ST`, `LVH` |
| `MaxHR` | integer (beats/min) | 30–250 |
| `ExerciseAngina` | token | `Y`, `N` |
| `Oldpeak` | float (mm) | −3.0–7.0 |
| `ST_Slope` | token | `Up`, `Flat`, `Down` |

Invalid values raise `FormError` and are shown as a UI error instead of producing a
malformed Bundle.

## Input paths

1. **Enter Patient Data** — the 11 fields with validation (see the table below); the Bundle
   is generated from the values.
2. **Upload FHIR Bundle** — any Bundle that follows the mapping (one `Patient` + the 9
   Observations) is parsed and scored; an example Bundle can be downloaded from the page.

Both inputs use the same validation and inference logic in `predict_summary()`. In the
public deployment, Streamlit invokes this function directly. If `VITA_API_URL` is set,
Streamlit instead sends the Bundle to the FastAPI `POST /predict` endpoint; the returned
result goes to the same results page
([`frontend/pages/results.py`](../frontend/pages/results.py)).

To start the optional local HTTP API from the repository root:

```bash
python -m uvicorn app.api:app --reload --port 8000
```

API docs are at <http://127.0.0.1:8000/docs>. The `/predict` endpoint returns a JSON
classification and probability, HTTP 422 for invalid or incomplete clinical data, or
HTTP 503 if the model artifact is unavailable.

## Verification

`tests/test_pipeline.py` covers form → Bundle → features → model input, including string
widget values and the `0` sentinel; `tests/test_app.py` drives the frontend headlessly;
`tests/test_api.py` tests the `/health` and `/predict` endpoints and error responses. The underlying converter and parser were also checked on all 918 dataset rows
with no mismatches.

## Notes

- The form-generated Bundle has no `Condition` (the heart-disease label is unknown at
  prediction time); the parser ignores the label.
- `RestingBP` / `Cholesterol` are the only fields that may be missing. Any other missing
  feature raises `ValueError` rather than silently becoming zero.
- The app is a course prototype; do not use it for clinical decisions.
