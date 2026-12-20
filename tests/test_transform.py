import io
import sys
import types
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


def _install_stubs():
    polyscope = types.ModuleType("polyscope")
    polyscope.init = lambda: None
    sys.modules.setdefault("polyscope", polyscope)
    earcut = types.ModuleType("mapbox_earcut")
    sys.modules.setdefault("mapbox_earcut", earcut)
    rerun = types.ModuleType("rerun")
    rerun.init = lambda *args, **kwargs: None
    rerun.spawn = lambda *args, **kwargs: None
    sys.modules.setdefault("rerun", rerun)
    trimesh = types.ModuleType("trimesh")
    sys.modules.setdefault("trimesh", trimesh)


_install_stubs()

from cjseq_utils import transform_vertices  # noqa: E402
import cjseqview  # noqa: E402
import cjseqview_rr  # noqa: E402


def test_transform_vertices_without_transform_member():
    vertices = [[1.0, 2.0, 3.0], [4.5, 5.5, 6.5]]

    result = transform_vertices(vertices, {"type": "CityJSON"})

    assert result.dtype == np.float64
    assert result.tolist() == vertices


def test_transform_vertices_applies_scale_and_translate():
    vertices = [[1, 2, 3]]
    header = {
        "transform": {
            "scale": [0.5, 0.25, 2.0],
            "translate": [10.0, 20.0, 30.0],
        }
    }

    result = transform_vertices(vertices, header)

    assert result.tolist() == [[10.5, 20.5, 36.0]]


def _stream_without_transform():
    header = '{"type":"CityJSON","version":"2.0","CityObjects":{},"vertices":[]}\n'
    feature = (
        '{"type":"CityJSONFeature","id":"b","CityObjects":{'
        '"b":{"type":"Building","geometry":[{"type":"MultiSurface","lod":"2",'
        '"boundaries":[[[0,1,2]]]}]}},"vertices":[[0,0,0],[1,0,0],[0,1,0]]}\n'
    )
    return io.StringIO(header + feature)


def test_cjseqview_accepts_untransformed_stream(monkeypatch):
    monkeypatch.setattr(sys, "stdin", _stream_without_transform())
    rendered = {}
    monkeypatch.setattr(
        cjseqview,
        "visualise",
        lambda vs, fs: rendered.update(vs=vs, fs=fs),
    )

    cjseqview.main.callback(lod_filter=None)

    assert rendered["vs"].tolist() == [[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]]
    assert rendered["fs"].tolist() == [[0, 1, 2]]


def test_cjseqview_rr_accepts_untransformed_stream(monkeypatch):
    monkeypatch.setattr(sys, "stdin", _stream_without_transform())
    monkeypatch.setattr(cjseqview_rr.rr, "init", lambda *args, **kwargs: None)
    monkeypatch.setattr(cjseqview_rr.rr, "spawn", lambda *args, **kwargs: None)
    rendered = {}
    monkeypatch.setattr(
        cjseqview_rr,
        "visualise_rr",
        lambda vs, fs, name: rendered.update(vs=vs, fs=fs, name=name),
    )

    cjseqview_rr.main.callback(lod_filter=None)

    assert rendered["vs"].tolist() == [[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]]
    assert rendered["fs"].tolist() == [[0, 1, 2]]
