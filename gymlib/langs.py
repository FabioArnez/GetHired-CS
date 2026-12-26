"""The languages an exercise can be solved in: Python everywhere, C++ and Rust for data structures and algorithms.

A solution in C++ or Rust sits next to the Python one (`alg01_two_sum.cpp`, `.rs`) and holds only code and notes:
the problem statement and the hints stay in the Python file. See gymlib/bridge/ for how compiled answers are run.
"""

from __future__ import annotations

import os
import re
import shutil
from dataclasses import dataclass


@dataclass(frozen=True)
class Lang:
    key: str
    name: str
    ext: str
    comment: str  # what starts a line comment (stub markers are written behind it)
    placeholder: str  # the line a stub gets in place of the reference code
    unfinished: str  # text that shows a stub has nothing in it yet


PYTHON = "python"
LANGS = {
    PYTHON: Lang(PYTHON, "Python", ".py", "#", "raise NotImplementedError", "NotImplementedError"),
    "cpp": Lang("cpp", "C++", ".cpp", "//", "throw NotImplemented();", "NotImplemented()"),
    "rust": Lang("rust", "Rust", ".rs", "//", "todo!()", "todo!()"),
}
COMPILED = tuple(k for k in LANGS if k != PYTHON)
ALIASES = {"py": PYTHON, "c++": "cpp", "cxx": "cpp", "cc": "cpp", "rs": "rust"}
BY_EXT = {lang.ext: lang for lang in LANGS.values()}


class ToolchainError(Exception):
    """The compiler of a language is not installed. The message says how to get it."""


def parse(name: str) -> str:
    """The key of a language from what somebody typed ('C++', 'rs'). Raises KeyError."""
    key = name.strip().lower()
    key = ALIASES.get(key, key)
    if key not in LANGS:
        raise KeyError(name)
    return key


def compiler(lang: str) -> str:
    """The path of the compiler (GYM_CXX and GYM_RUSTC override the search)."""
    if lang == "cpp":
        found = next((p for p in map(shutil.which, filter(None, (os.environ.get("GYM_CXX"), "clang++", "g++"))) if p), None)
        if found:
            return found
        raise ToolchainError(
            "C++ needs a compiler (clang++ or g++), and none was found. On macOS: xcode-select --install. "
            "On Linux: install the package clang. Set GYM_CXX if yours has another name."
        )
    if lang == "rust":
        home = os.path.expanduser("~/.cargo/bin/rustc")
        found = next((p for p in map(shutil.which, filter(None, (os.environ.get("GYM_RUSTC"), "rustc", home))) if p), None)
        if found:
            return found
        raise ToolchainError("Rust needs rustc, and it was not found. Install it from https://rustup.rs, or set GYM_RUSTC.")
    raise KeyError(lang)


def compiled() -> bool:
    """For tests: True when the answer is in C++ or Rust, where an input must be larger before a slow answer shows."""
    return current() != PYTHON


def current() -> str:
    """The language the tests of this process run against (GYM_LANG, set by the service layer)."""
    return parse(os.environ.get("GYM_LANG") or PYTHON)


WORDING = re.compile(r"\{\{(.*? :: .*?)\}\}", re.S)


def choose(text: str, lang: str) -> str:
    """The text in the words of one language: `{{Python :: C++ :: Rust}}`, or `{{Python :: C++ and Rust}}`. Hints and
    statements in solutions/*.py use it where a name or a trap belongs to one language."""
    def pick(m: re.Match) -> str:
        parts = m[1].split(" :: ")
        return parts[min(list(LANGS).index(lang), len(parts) - 1)]

    return WORDING.sub(pick, text)
