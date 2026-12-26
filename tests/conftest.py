"""Shared test setup: small thread pools, and every test starts from the same random state."""

import os
import random
import sys

# Tests use tiny tensors; big thread pools only add overhead (set before torch is imported).
os.environ.setdefault("OMP_NUM_THREADS", "2")

import pytest  # noqa: E402

if os.environ.get("GYM_LANG", "python") != "python":  # a C++ or Rust answer: see gymlib/bridge/
    from gymlib.bridge.plugin import *  # noqa: E402, F403


@pytest.fixture(autouse=True)
def _seed_everything():
    random.seed(0)
    if "numpy" in sys.modules:
        sys.modules["numpy"].random.seed(0)
    if "torch" in sys.modules:
        sys.modules["torch"].manual_seed(0)
    yield
