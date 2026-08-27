from pathlib import Path

import pytest


@pytest.mark.model
def test_streamlit_app_starts_without_exception():
    streamlit_testing = pytest.importorskip("streamlit.testing.v1")
    app_path = Path(__file__).resolve().parents[1] / "app.py"
    app = streamlit_testing.AppTest.from_file(str(app_path)).run(timeout=45)
    assert not app.exception

