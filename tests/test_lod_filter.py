import io
import sys
import types
from pathlib import Path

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

import cjseqview  # noqa: E402
import cjseqview_rr  # noqa: E402


def _stream_with_geometry_instance_and_surface():
    header = '{"type":"CityJSON","version":"1.1","transform":{"scale":[1,1,1],"translate":[0,0,0]},"CityObjects":{},"vertices":[]}\n'
    feature = (
        '{"type":"CityJSONFeature","id":"b","CityObjects":{'
        '"b":{"type":"Building","geometry":['
        '{"type":"GeometryInstance","template":0,"boundaries":[0]},'
        '{"type":"MultiSurface","lod":"2","boundaries":[[[0,1,2]]]}'
        ']}},'
        '"vertices":[[0,0,0],[1,0,0],[0,1,0]]}\n'
    )
    return io.StringIO(header + feature)


def test_cjseqview_lod_filter_skips_geometry_instance(monkeypatch):
    monkeypatch.setattr(sys, "stdin", _stream_with_geometry_instance_and_surface())
    monkeypatch.setattr(cjseqview.click, "echo", lambda *args, **kwargs: None)
    rendered = {}
    monkeypatch.setattr(
        cjseqview, "visualise", lambda vs, fs: rendered.update(vs=vs, fs=fs)
    )

    cjseqview.main.callback(lod_filter="2")

    assert rendered["fs"].tolist() == [[0, 1, 2]]


def test_cjseqview_rr_lod_filter_skips_geometry_instance(monkeypatch):
    monkeypatch.setattr(sys, "stdin", _stream_with_geometry_instance_and_surface())
    monkeypatch.setattr(cjseqview_rr.rr, "init", lambda *args, **kwargs: None)
    monkeypatch.setattr(cjseqview_rr.rr, "spawn", lambda *args, **kwargs: None)
    monkeypatch.setattr(cjseqview_rr.click, "echo", lambda *args, **kwargs: None)
    rendered = {}
    monkeypatch.setattr(
        cjseqview_rr,
        "visualise_rr",
        lambda vs, fs, name: rendered.update(vs=vs, fs=fs, name=name),
    )

    cjseqview_rr.main.callback(lod_filter="2")

    assert rendered["fs"].tolist() == [[0, 1, 2]]
