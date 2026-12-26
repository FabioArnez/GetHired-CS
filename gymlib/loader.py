"""Load the implementation under test: your attempt in exercises/, or the reference in solutions/.

Every test file starts with::

    from gymlib.loader import load_for
    m = load_for(__file__)

`tests/<track>/test_<id>_<slug>.py` loads `<target>/<track>/<id>_<slug>.py`, where the
target directory is chosen by the GYM_TARGET environment variable:

    unset or "exercises"  ->  exercises/   (your attempts; the default)
    "solutions"           ->  solutions/   (reference implementations)
    an absolute path      ->  that directory (used by `gym.py selfcheck` for fresh stubs)

GYM_LANG picks the language: "python" (the default), "cpp" or "rust". For the last two, `load_for` returns a stand-in
that forwards every call to the compiled answer (gymlib/bridge/).
"""

from __future__ import annotations

import hashlib
import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT / "tests"


def target_dir() -> Path:
    target = Path(os.environ.get("GYM_TARGET", "exercises"))
    return target if target.is_absolute() else ROOT / target


def load_file(path: str | Path) -> ModuleType:
    """Import a Python file by path under a unique module name (no packages needed)."""
    path = Path(path).resolve()
    digest = hashlib.sha1(str(path).encode()).hexdigest()[:10]
    name = f"gym_{path.stem}_{digest}"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # needed for dataclasses, pickling, typing.get_type_hints
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return module


def load(relpath: str | Path) -> ModuleType:
    """Load `<target>/<relpath>`."""
    path = target_dir() / relpath
    if not path.exists():
        raise FileNotFoundError(f"{path} does not exist (run `python gym.py build` to create missing stubs)")
    return load_file(path)


def relpath_for_test(test_file: str | Path) -> Path:
    """tests/02_numpy/test_np01_x.py -> 02_numpy/np01_x.py"""
    rel = Path(test_file).resolve().relative_to(TESTS)
    if not rel.name.startswith("test_"):
        raise ValueError(f"test files must be named test_<id>_<slug>.py, got {rel.name}")
    return rel.with_name(rel.name.removeprefix("test_"))


def load_for(test_file: str | Path) -> ModuleType:
    """Load the implementation that the given test file checks (in the language named by GYM_LANG)."""
    from gymlib import langs

    lang = langs.current()
    if lang != langs.PYTHON:
        from gymlib import bridge

        return bridge.load(relpath_for_test(test_file), lang)
    return load(relpath_for_test(test_file))
