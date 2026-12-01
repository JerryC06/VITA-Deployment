# VITA — FHIR-based Heart Disease Prediction Dashboard

VITA is an educational prototype that predicts the presence of heart disease from
standardized clinical data. A patient record is entered in a form (or uploaded as a FHIR
R4 `Bundle`), converted to FHIR, validated, and reduced to the 11 clinical features used by
a **Scikit-learn** classifier; the probability is shown in a **Streamlit** dashboard.

```text
form / FHIR Bundle  →  FHIR Bundle  →  11 features  →  ML model  →  prediction results
```

VITA is a CS 6440 (Georgia Tech OMS Practicum) course project. It is an educational
prototype, not a medical device, and must not be used for clinical decisions.

## Live demo

[https://vita-health-group31.streamlit.app/](https://vita-health-group31.streamlit.app/)

The application runs as a Streamlit multipage app: `frontend/web.py` is the entry point and
`frontend/pages/results.py` is the results page.
Video: [https://drive.google.com/file/d/1gvt6LafScZAUGIFAS6ZZmj7Psoz_csUh/view?usp=sharing](https://drive.google.com/file/d/1gvt6LafScZAUGIFAS6ZZmj7Psoz_csUh/view?usp=sharing)

---

## Requirements

| Component | Version | Notes |
| --- | --- | --- |
| Python | **3.12** | pinned in `.python-version` |
| Git | any recent version | to clone the repository |
| OS | macOS, Linux, Windows (WSL or PowerShell) | no OS-specific dependencies |
| Java | not required | only needed for the Task 14 FHIR Validator |
| Network | only for the first install and for cloning | the app itself runs offline |

Application dependencies are pinned in `requirements.txt`, including the optional
local FastAPI server (`fastapi` + `uvicorn`). `requirements-dev.txt` additionally installs
`pytest` and `httpx` for automated tests. No database, external service, or cloud account
is required to run the demo locally.

---

## Quick start

### 1. Clone the repository

```bash
git clone https://github.gatech.edu/CS6440FallGroup31/VITA.git
cd VITA
```

The repository is private: you need to be a collaborator. With SSH instead of HTTPS:

```bash
git clone git@github.gatech.edu:CS6440FallGroup31/VITA.git
cd VITA
```

### 2. Create and activate a virtual environment

macOS / Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

The prompt should now start with `(.venv)`. To leave the environment later, run
`deactivate`.

### 3. Install the dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
```

`requirements-dev.txt` installs the runtime packages (including `fastapi` and `uvicorn`)
**plus** `pytest` and `httpx`. If you only want to run Streamlit or the optional API,
`pip install -r requirements.txt` is enough.

Verify the environment:

```bash
python --version
python -c "import pandas, sklearn, joblib, streamlit, fastapi, uvicorn; print('dependencies OK')"
```

Expected: Python 3.12.x and `dependencies OK`.

### 4. Run the application

```bash
python -m streamlit run frontend/web.py
```

Use `python -m streamlit` rather than `streamlit` so the command also works when the
virtual environment's `bin`/`Scripts` directory is not on `PATH`.

Streamlit prints:

```text
Local URL: http://localhost:8501
```

Open that URL in a browser.

### 5. Use the app

The home page offers two input modes that use the same inference path:

1. **Upload FHIR Bundle** — download the example Bundle from the page, upload a `.json`
   file, then press **Predict Heart Disease**.
2. **Enter Patient Data** — fill in the 11 clinical fields and press **Predict Heart
   Disease**; VITA generates a FHIR Bundle first.

Both modes open the results page, which shows:

- the model classification (positive / negative) and the estimated probability;
- a probability progress bar and an educational-use disclaimer;
- the 11 extracted features, with `Missing (model imputation)` for absent blood pressure or
  cholesterol;
- a **Back to Upload / Patient Entry** button.

The model uses a decision threshold of 0.50 internally, but the results page does not
currently display that threshold.

For blood pressure and cholesterol, `0` means *missing* (the dataset's sentinel); the model
imputes those two values from the training median. Other fields are required.

---

## Optional FastAPI mode (local development)

VITA has two supported inference paths. By default, Streamlit calls
`app.model.predict_summary()` **directly** and needs no API server. If the
`VITA_API_URL` environment variable is set, Streamlit instead sends the FHIR Bundle
to `POST /predict` on the FastAPI server. Both paths use the same model validation
and prediction logic.

Start FastAPI from the repository root in a **first terminal**:

```bash
python -m uvicorn app.api:app --reload --port 8000
```

- Health endpoint: <http://127.0.0.1:8000/health>
- Swagger documentation: <http://127.0.0.1:8000/docs>
- Prediction endpoint: `POST http://127.0.0.1:8000/predict` (FHIR Bundle JSON body)

In a **second terminal**, enable API mode and start Streamlit:

macOS / Linux:

```bash
export VITA_API_URL="http://127.0.0.1:8000"
python -m streamlit run frontend/web.py
```

Windows PowerShell:

```powershell
$env:VITA_API_URL = "http://127.0.0.1:8000"
python -m streamlit run frontend/web.py
```

To return to direct mode, unset `VITA_API_URL` and restart Streamlit. In PowerShell:
`Remove-Item Env:VITA_API_URL`. The public Streamlit Community Cloud deployment uses
direct mode; it does **not** host this FastAPI server.

---

## Run the checks

```bash
python scripts/validate_bundles.py     # FHIR structural and round-trip checks
python -m pytest tests -q              # 38 automated tests in the last full local run
```

The 38 tests comprise 16 FHIR mapping tests (`test_mapping.py`), 13 model/pipeline
tests (`test_pipeline.py`), 2 frontend tests (`test_app.py`), and 7 FastAPI tests
(`test_api.py`). The API tests use FastAPI `TestClient` (backed by HTTPX) and **do not**
require a running Uvicorn server. A previous full run passed all 38 tests; rerun them
after installing dependencies in your environment.

---

## Retrain the model (optional)

The trained pipeline is committed at `models/vita_heart_model.joblib`, so the app works
without training. To retrain it from `data/heart.csv`:

```bash
python ml/train.py
```

The script writes `models/vita_heart_model.joblib` (test accuracy ≈ 0.853, ROC-AUC ≈ 0.930).
Restart Streamlit after replacing the model: `app/model.py` caches the loaded pipeline with
`lru_cache`.

---

## Repository layout

| Path                    | Contents                                                                                                                                             |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| [`frontend/`](frontend) | Web UI: `web.py` (entry point, upload + manual form), `pages/results.py` (results), `assets/heart-pulse.png` ([frontend README](frontend/README.md)) |
| [`app/`](app)           | Application logic: FHIR generator, FHIR parser, model loader and optional FastAPI endpoints ([app README](app/README.md))                                                           |
| [`ml/`](ml)             | Training script, preprocessing pipeline and instructions ([ML README](ml/README.md))                                                                 |
| [`models/`](models)     | Trained pipeline used by the app ([model README](models/README.md))                                                                                  |
| [`mappings/`](mappings) | Machine-readable mapping specification, review tables and terminology verification ([mappings README](mappings/README.md))                           |
| [`fhir/`](fhir)         | Two local CodeSystems and example patient Bundles                                                                                                    |
| [`scripts/`](scripts)   | CSV → FHIR, FHIR → features, validation and terminology tooling ([scripts README](scripts/README.md))                                                |
| [`docs/`](docs)         | [FHIR mapping design](docs/fhir-mapping-design.md) and [development environment](docs/environment.md)                                                |
| [`data/`](data)         | Kaggle dataset (`heart.csv`) and synthetic sample rows ([data README](data/README.md))                                                               |
| [`tests/`](tests)       | Mapping, pipeline, frontend and FastAPI endpoint tests                                                                                                                 |
| [`.github/`](.github)   | Issue / pull-request templates; CI is disabled (`ci.yml.disabled`) because the course GitHub Enterprise instance has no runner                       |

---

## Environment packaging check

Everything needed to run the demo is in the repository:

| Item | Included | Where |
| --- | --- | --- |
| Python version | yes | `.python-version` (3.12) |
| Runtime dependencies (pinned) | yes | `requirements.txt` |
| Test dependencies (`pytest`, `httpx`) | yes | `requirements-dev.txt` |
| Trained model | yes | `models/vita_heart_model.joblib` (6 KB) |
| Dataset | yes | `data/heart.csv` (918 rows) |
| FHIR mapping + examples | yes | `mappings/`, `fhir/` |
| UI assets | yes | `frontend/assets/heart-pulse.png` |
| External database / API / secrets | none required | — |

Not packaged (provided by the platform): the Python interpreter itself and OS packages.
The first install needs network access to PyPI; afterwards the app runs offline.

---

## Deployment

The **public demo** runs as a single Streamlit process in direct inference mode; a
separate backend is not required. FastAPI mode is available for local development
when `VITA_API_URL` is configured and Uvicorn is running.

**Streamlit Community Cloud**

- Entry point: `frontend/web.py`
- Python: 3.12
- Dependencies: `requirements.txt` at the repository root
- The repository must be reachable from Streamlit Cloud. The course repository is on
  `github.gatech.edu`, which Streamlit Cloud cannot connect to; mirror the repository to
  `github.com` (public or private) or deploy from a cloud Git provider.
- Add the deployed URL to the **Live demo** section above.

**Render / Railway / a VM**

```bash
pip install -r requirements.txt
python -m streamlit run frontend/web.py --server.port $PORT --server.address 0.0.0.0
```

Set the platform's start command accordingly and expose the port; no other environment
variables are required.

---

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| `command not found: streamlit` | Activate the virtual environment (`.venv`) and use `python -m streamlit run frontend/web.py` |
| `ModuleNotFoundError: pandas` (or `sklearn`, `streamlit`) | `pip install -r requirements-dev.txt` inside the activated environment |
| `Model artifact not found` | Run `python ml/train.py` (the dataset is already in `data/heart.csv`) |
| Port 8501 is busy | `python -m streamlit run frontend/web.py --server.port 8502` |
| Upload rejected | The file must be a FHIR `Bundle` with an `entry` list; use the example Bundle from the upload tab |
| Invalid or missing clinical feature | The Bundle must contain the mapped clinical features; only blood pressure and cholesterol may be missing, and invalid values are rejected |
| `Cannot connect to FastAPI` | Start Uvicorn on port 8000, or unset `VITA_API_URL` to use direct mode |
| `ModuleNotFoundError: fastapi` or `uvicorn` | Install runtime dependencies using `python -m pip install -r requirements.txt` |

---

## Data and privacy

- `data/heart.csv` is the public *Heart Failure Prediction Dataset* from Kaggle
  ([source](https://www.kaggle.com/datasets/fedesoriano/heart-failure-prediction)), included
  for course reproducibility. Refer to the Kaggle page for its licence.
- The Bundles in `fhir/examples/` and the demo form are synthetic (`VITA-0001` …); there is
  no protected health information.
- VITA is an educational prototype and must not be used for clinical decisions.

## Team

CS 6440 Practicum, Group 31 — Yidan Sun, Hong Cai.
