import io
import sys
import types
from pathlib import Path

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

import cjseqview_rr  # noqa: E402


def _stream_with_repeated_object_ids():
    header = '{"type":"CityJSON","version":"1.1","transform":{"scale":[1,1,1],"translate":[0,0,0]},"CityObjects":{},"vertices":[]}\n'
    feature = (
        '{"type":"CityJSONFeature","id":"b","CityObjects":{'
        '"b":{"type":"Building","geometry":[{"type":"MultiSurface","lod":"2",'
        '"boundaries":[[[0,1,2]]]}]}},"vertices":[[0,0,0],[1,0,0],[0,1,0]]}\n'
    )
    return io.StringIO(header + feature + feature)


def test_rr_entity_names_are_unique_per_feature(monkeypatch):
    monkeypatch.setattr(sys, "stdin", _stream_with_repeated_object_ids())
    monkeypatch.setattr(cjseqview_rr.rr, "init", lambda *args, **kwargs: None)
    monkeypatch.setattr(cjseqview_rr.rr, "spawn", lambda *args, **kwargs: None)
    names = []
    monkeypatch.setattr(
        cjseqview_rr,
        "visualise_rr",
        lambda vs, fs, name: names.append(name),
    )

    cjseqview_rr.main.callback(lod_filter=None)

    assert len(names) == 2
    assert len(set(names)) == 2


def test_rr_feature_without_cityobjects_does_not_crash(monkeypatch):
    header = '{"type":"CityJSON","version":"1.1","transform":{"scale":[1,1,1],"translate":[0,0,0]},"CityObjects":{},"vertices":[]}\n'
    feature = '{"type":"CityJSONFeature","id":"empty","CityObjects":{},"vertices":[]}\n'
    monkeypatch.setattr(sys, "stdin", io.StringIO(header + feature))
    monkeypatch.setattr(cjseqview_rr.rr, "init", lambda *args, **kwargs: None)
    monkeypatch.setattr(cjseqview_rr.rr, "spawn", lambda *args, **kwargs: None)
    calls = []
    monkeypatch.setattr(
        cjseqview_rr, "visualise_rr", lambda vs, fs, name: calls.append(name)
    )

    cjseqview_rr.main.callback(lod_filter=None)

    assert len(calls) == 1
