import sys
import types
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.modules.setdefault("mapbox_earcut", types.ModuleType("mapbox_earcut"))

import geom_help  # noqa: E402


def test_to_2d_handles_normal_parallel_to_reference_vector():
    normal = np.array([1.0, 1.0, 1.0])
    normal /= np.linalg.norm(normal)

    for point in ([0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]):
        x, y = geom_help.to_2d(np.array(point, dtype=float), normal)
        assert np.isfinite(x)
        assert np.isfinite(y)

    a = np.array([1.0, -1.0, 0.0])
    b = np.array([-1.0, 1.0, 0.0])
    pa = geom_help.to_2d(a, normal)
    pb = geom_help.to_2d(b, normal)
    assert np.hypot(pa[0] - pb[0], pa[1] - pb[1]) == pytest.approx(
        np.linalg.norm(a - b)
    )

