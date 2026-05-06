"""Pytest setup: put ``src`` on path and load ``io.py`` without shadowing stdlib ``io``."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve().parent
_SRC = _HERE.parent / "src"
sys.path.insert(0, str(_SRC))

_spec = importlib.util.spec_from_file_location("phasec_io_impl", _SRC / "io.py")
_IO = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
_spec.loader.exec_module(_IO)


@pytest.fixture(scope="session")
def io_helpers():
    return _IO
