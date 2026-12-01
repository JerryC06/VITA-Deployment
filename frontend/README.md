# VITA frontend

VITA uses a Streamlit multipage frontend with two input modes and a separate results page.

| File | Purpose |
| --- | --- |
| `frontend/web.py` | Entry point; FHIR Bundle upload and manual entry (11 features) |
| `frontend/pages/results.py` | Predicted classification, estimated probability bar, extracted features, return button |
| `frontend/assets/heart-pulse.png` | Logo used by both pages |

## Prediction paths

Both input modes produce a FHIR R4 `Bundle`:

- **Upload FHIR Bundle**: parse the uploaded `.json` Bundle and submit it for prediction.
- **Enter Patient Data**: validate the form values, generate a FHIR Bundle using
  `app.fhir_generator.form_to_bundle()`, and submit it for prediction.

The prediction function in `web.py` supports two backends:

| Mode | Configuration | Prediction flow |
| --- | --- | --- |
| **Direct** (default, including Streamlit Cloud) | `VITA_API_URL` unset | `app.model.predict_summary(bundle)` |
| **FastAPI** (local integration) | `VITA_API_URL=http://127.0.0.1:8000` | `POST /predict` to `app.api`, then the same model pipeline |

The prediction result is stored in `st.session_state`, then Streamlit navigates to
`pages/results.py` using `st.switch_page()`.

## Run

From the repository root after installing `requirements.txt`:

```bash
python -m streamlit run frontend/web.py
```

Open <http://localhost:8501>. A trained model must exist at
`models/vita_heart_model.joblib` (included in this repository).

To run through FastAPI, start the server separately:

```bash
python -m uvicorn app.api:app --reload --port 8000
```

Then, in a second PowerShell terminal:

```powershell
$env:VITA_API_URL = "http://127.0.0.1:8000"
python -m streamlit run frontend/web.py
```

Unset `VITA_API_URL` and restart Streamlit to return to direct mode.

## Results and validation

The results page displays a positive/negative classification, an estimated probability
with a progress bar, 11 extracted clinical features, and a medical-use disclaimer.
The model's 0.50 threshold is applied internally, **not shown** in the current UI.

Input validation rejects incomplete or out-of-range clinical features. `RestingBP` and
`Cholesterol` may be absent and are imputed by the saved model pipeline; other clinical
features are required. FHIR-specific validation is limited to the project's mapping and
basic structural checks, rather than full FHIR profile conformance validation.

## Tests

```bash
python -m pip install -r requirements-dev.txt
python -m pytest tests -q
```

`tests/test_app.py` uses Streamlit `AppTest` to check the frontend; `tests/test_api.py`
uses FastAPI `TestClient` for API and error-handling tests. The last full local run had
38 passing tests. No API server is needed for unit/API tests.

VITA is an educational prototype; its output is not a clinical diagnosis.
