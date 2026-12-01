"""Smoke tests for the Streamlit frontend (run headlessly with AppTest)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

FRONTEND = ROOT / "frontend" / "web.py"


def _app() -> AppTest:
    return AppTest.from_file(str(FRONTEND), default_timeout=60)


def test_frontend_loads_with_both_input_modes():
    app = _app().run()
    assert not app.exception
    assert [tab.label for tab in app.tabs] == ["Upload FHIR Bundle", "Enter Patient Data"]
    assert any(button.label == "Predict Heart Disease" for button in app.button)


def test_manual_entry_produces_a_prediction():
    app = _app().run()
    submit = [button for button in app.button if button.label == "Predict Heart Disease"][-1]
    submit.click().run()
    assert not app.exception
    assert not list(app.error)
    result = app.session_state["vita_result"]
    assert 0.0 <= float(result["probability"]) <= 1.0
    assert int(result["label"]) in (0, 1)
    assert app.session_state["vita_bundle"]["resourceType"] == "Bundle"
