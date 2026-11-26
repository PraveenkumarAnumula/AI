"""Tests for the setup check and the config helper.

Folder names like `01_python_basics` start with a digit, so they can't be used
in a normal `import` statement. `importlib.import_module` handles them fine.
"""

import importlib

import pytest

from utils.config import get_env, require_env

hello = importlib.import_module("01_python_basics.hello")


def test_python_version_is_312_or_newer():
    major, minor, *_ = (int(part) for part in hello.get_python_version().split("."))
    assert (major, minor) >= (3, 12)


def test_setup_ok_inside_venv():
    assert hello.setup_ok()


def test_get_env_returns_default_when_missing(monkeypatch):
    monkeypatch.delenv("SOME_MISSING_VAR", raising=False)
    assert get_env("SOME_MISSING_VAR", "fallback") == "fallback"


def test_require_env_raises_when_missing(monkeypatch):
    monkeypatch.delenv("SOME_MISSING_VAR", raising=False)
    with pytest.raises(RuntimeError, match="SOME_MISSING_VAR"):
        require_env("SOME_MISSING_VAR")
