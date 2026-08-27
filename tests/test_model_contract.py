from pathlib import Path

import numpy as np
import pytest


@pytest.mark.model
def test_saved_model_output_contract():
    tf = pytest.importorskip("tensorflow")
    model_path = Path(__file__).resolve().parents[1] / "models/ecovision_mobilenetv2.keras"
    model = tf.keras.models.load_model(model_path, compile=False)
    output = model.predict(np.zeros((1, 160, 160, 3), dtype=np.float32), verbose=0)
    assert output.shape == (1, 3)
    assert np.isfinite(output).all()
    assert float(output.sum()) == pytest.approx(1.0, abs=1e-5)

