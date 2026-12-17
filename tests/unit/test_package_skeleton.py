"""Smoke test that the package skeleton is importable (keeps CI meaningful pre-implementation)."""

import importlib


def test_package_importable() -> None:
    assert importlib.import_module("depguard").__doc__
