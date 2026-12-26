"""Compile an answer together with the generated main program. Finished programs are kept in .gym/build/."""

from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

from gymlib import langs
from gymlib.bridge import codegen, signatures
from gymlib.loader import ROOT

HERE = Path(__file__).resolve().parent
BUILD = Path(os.environ.get("GYM_BUILD_DIR") or ROOT / ".gym" / "build")
COMPILE_TIMEOUT_S = 60
KEEP = 6  # programs kept per exercise and language


class CompileError(Exception):
    """The answer does not compile, or a function the tests need is missing. The message is for the learner."""


CPP_COMMON = ["-std=c++20", "-w", "-Werror=return-type", "-fdiagnostics-color=never"]
# Mistakes that C++ leaves undefined stop the program, instead of giving a wrong answer that depends on luck.
CPP_CHECKS = "signed-integer-overflow,integer-divide-by-zero,null,bounds,return,unreachable"


def _cpp_flags(checked: bool, clang: bool) -> list[str]:
    if checked:  # slow, but it can say what went wrong and where (worker.explain)
        return [*CPP_COMMON, "-O0", "-g", "-fno-omit-frame-pointer", "-fsanitize=address,undefined", "-fno-sanitize-recover=undefined",
                "-D_LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_DEBUG", "-D_GLIBCXX_DEBUG"]
    trap = ["-fsanitize-trap=all"] if clang else ["-fsanitize-undefined-trap-on-error"]
    return [*CPP_COMMON, "-O2", f"-fsanitize={CPP_CHECKS}", *trap,
            "-D_LIBCPP_HARDENING_MODE=_LIBCPP_HARDENING_MODE_EXTENSIVE", "-D_GLIBCXX_ASSERTIONS"]


RUST_FLAGS = ["--edition", "2024", "-C", "opt-level=2", "-C", "overflow-checks=on", "--color", "never"]


def _key(*parts) -> str:
    h = hashlib.sha256()
    for part in parts:
        h.update(part if isinstance(part, bytes) else str(part).encode())
        h.update(b"\0")
    return h.hexdigest()[:16]


def _identity(compiler: str) -> str:
    st = os.stat(compiler)
    return f"{compiler} {st.st_mtime_ns} {st.st_size} {os.environ.get('RUSTUP_TOOLCHAIN', '')}"


def _compile(cmd: list[str], out: Path) -> str | None:
    """Run a compiler that writes to `out`; the messages if it fails."""
    out.parent.mkdir(parents=True, exist_ok=True)
    # A folder of its own: rustc puts parts beside its output, and names them without the end of the output's name.
    with tempfile.TemporaryDirectory(prefix=".tmp-", dir=out.parent, ignore_cleanup_errors=True) as folder:
        tmp = Path(folder) / out.name
        try:
            p = subprocess.run([*cmd, "-o", str(tmp)], capture_output=True, text=True, timeout=COMPILE_TIMEOUT_S, stdin=subprocess.DEVNULL, cwd=ROOT)
        except subprocess.TimeoutExpired:
            return f"The compiler was stopped after {COMPILE_TIMEOUT_S} s."
        if p.returncode != 0:
            return p.stderr or p.stdout or f"The compiler stopped with code {p.returncode}."
        tmp.replace(out)  # atomic: several runs may build the same program
    return None


_support_lock = threading.Lock()  # the GUI answers several requests at once: let the second one wait for the first


def _support(lang: str, compiler: str, header_name: str = "harness.hpp") -> list[str]:
    """Flags for the part that is the same for every exercise, compiled once: a precompiled header or a library."""
    with _support_lock:
        return _build_support(lang, compiler, header_name)


def _build_support(lang: str, compiler: str, header_name: str) -> list[str]:
    if lang == "rust":
        source = (HERE / "gym.rs").read_bytes()
        folder = BUILD / f"rust-{_key(source, _identity(compiler), *RUST_FLAGS)}"
        lib = folder / "libgym.rlib"
        if not lib.exists() and (err := _compile([compiler, *RUST_FLAGS, "--crate-type", "rlib", "--crate-name", "gym", str(HERE / "gym.rs")], lib)):
            raise RuntimeError(f"gymlib/bridge/gym.rs does not compile:\n{err}")
        return ["--extern", f"gym={lib}"]
    if "clang" not in Path(compiler).name:
        return ["-I", str(HERE)]
    flags = _cpp_flags(False, True)
    parts = [HERE / name for name in dict.fromkeys(("gym.hpp", header_name))]
    # The time and the place of the files too: clang refuses a precompiled header whose sources look newer, even with the
    # same contents, and one that was made in another folder (a copied or moved gym) names the files there.
    contents = [x for p in parts for x in (p.read_bytes(), p.stat().st_mtime_ns, p)]
    header = BUILD / f"cpp-{_key(*contents, _identity(compiler), *flags)}" / f"{Path(header_name).stem}.pch"
    if not header.exists() and (err := _compile([compiler, *flags, "-I", str(HERE), "-x", "c++-header", str(HERE / header_name)], header)):
        raise RuntimeError(f"gymlib/bridge/{header_name} does not compile:\n{err}")
    return ["-I", str(HERE), "-include-pch", str(header)]


def display(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return path.name


def _messages(text: str, source: Path, main: Path) -> str:
    """Compiler messages about the learner's file, with short paths."""
    text = text.replace(str(source), display(source)).replace(str(main), "the program that calls your code")
    text = re.sub(r"^In file included from .*\n", "", text, flags=re.M)
    text = re.sub(r"^(error: aborting due to|For more information about|Some errors have detailed|\d+ errors? generated).*\n?", "", text, flags=re.M)
    return text.strip()[:6000]


def natives(source: Path, lang: str, wants: list[signatures.Wanted]) -> list[signatures.Native]:
    try:
        return signatures.find(source.read_text(), wants, lang)
    except signatures.SignatureError as exc:
        raise CompileError(f"{display(source)}: {exc}") from None


def build(source: Path, lang: str, found: list[signatures.Native], checked: bool = False) -> Path:
    """The program for an answer (from .gym/build/ if nothing has changed). Raises CompileError or ToolchainError."""
    compiler = langs.compiler(lang)
    source = source.resolve()
    main_text = (codegen.rust if lang == "rust" else codegen.cpp)(found, str(source))
    support = _support(lang, compiler)
    flags = RUST_FLAGS if lang == "rust" else _cpp_flags(checked, "clang" in Path(compiler).name)
    key = _key(main_text, source.read_bytes(), _identity(compiler), *support, *flags, *((HERE / f).read_bytes() for f in ("harness.hpp", "gym.hpp") if lang == "cpp"))
    stem = source.stem.split("_")[0]
    exe = BUILD / "programs" / f"{stem}-{lang}{'-checked' if checked else ''}-{key}"
    if exe.exists():
        os.utime(exe)
        return exe
    main = exe.with_name(f"{exe.name}{langs.LANGS[lang].ext}")
    main.parent.mkdir(parents=True, exist_ok=True)
    main.write_text(main_text)
    if lang == "rust":
        cmd = [compiler, *flags, *support, "--crate-name", "answer_main", str(main)]
    else:
        cmd = [compiler, *flags, *(["-I", str(HERE)] if checked else support), str(main), "-lpthread"]
    err = _compile(cmd, exe)
    if err:
        main.unlink(missing_ok=True)
        raise CompileError(_messages(err, source, main))
    _prune(stem, lang)
    return exe


def forget(folder: Path) -> None:
    """Drop the programs built from answers in a temporary folder: nothing will ever ask for them again."""
    path = str(folder.resolve())
    for main in (BUILD / "programs").glob("*.*"):
        if main.suffix in (".cpp", ".rs"):
            try:
                if path in main.read_text():
                    main.with_suffix("").unlink(missing_ok=True)
                    main.unlink(missing_ok=True)
            except FileNotFoundError:  # another run has just dropped it
                pass


KEEP_CHECKS_DAYS = 30


def _folder(name: str) -> Path:
    """A folder for programs of lessons. What has not been used for a month is dropped."""
    folder = BUILD / name
    if not folder.exists():
        folder.mkdir(parents=True, exist_ok=True)
        return folder
    stamp = folder / ".pruned"
    now = time.time()
    if not stamp.exists() or now - stamp.stat().st_mtime > 86400:
        stamp.touch()
        for p in folder.iterdir():
            if p.is_file() and now - p.stat().st_mtime > KEEP_CHECKS_DAYS * 86400:
                p.unlink(missing_ok=True)
    return folder


def _program_command(lang: str, checked: bool) -> tuple[list[str], list[str]]:
    """(the compiler with its flags, what goes behind the source file) for a whole program."""
    compiler = langs.compiler(lang)
    support = _support(lang, compiler, "gym.hpp")  # without the main program of the harness
    if lang == "rust":
        return [compiler, *RUST_FLAGS, "-A", "warnings", *support, "--crate-name", "program"], []
    flags = _cpp_flags(checked, "clang" in Path(compiler).name)
    return [compiler, *flags, *(["-I", str(HERE)] if checked else support)], ["-lpthread"]


def _renamed(source: Path, lang: str) -> list[str]:
    """What makes rustc, and a panic, speak of program.rs."""
    return ["--remap-path-prefix", f"{source}=program.rs"] if lang == "rust" else []


def _program_messages(text: str, source: Path, lang: str) -> str:
    text = _messages(text, source, source).replace(display(source), f"program{langs.LANGS[lang].ext}")
    return text.replace("the program that calls your code", f"program{langs.LANGS[lang].ext}")


def program(text: str, lang: str, checked: bool = False) -> Path:
    """The program for a whole source text, as in a lesson. Raises CompileError or ToolchainError."""
    before, after = _program_command(lang, checked)
    exe = _folder("lessons") / f"{lang}{'-checked' if checked else ''}-{_key(text, *before, *after, _identity(before[0]), "program.rs")}"
    if exe.exists():
        os.utime(exe)
        return exe
    source = exe.with_name(f"{exe.name}.{os.getpid()}.{threading.get_ident()}{langs.LANGS[lang].ext}")
    source.write_text(text)
    try:
        err = _compile([*before, *_renamed(source, lang), str(source), *after], exe)
    finally:
        source.unlink(missing_ok=True)
    if err:
        raise CompileError(_program_messages(err, source, lang))
    return exe


def check(text: str, lang: str) -> str | None:
    """Does a source text compile? The messages if not. Nothing is run, and the outcome is kept."""
    before, _ = _program_command(lang, False)
    note = _folder("checks") / f"{lang}-{_key(text, *before, _identity(before[0]))}.txt"
    if note.exists():
        os.utime(note)
        return note.read_text() or None
    source = note.with_name(f"{note.stem}.{os.getpid()}.{threading.get_ident()}{langs.LANGS[lang].ext}")
    source.write_text(text)
    out = source.with_suffix(".out")
    try:
        cmd = [*before, *_renamed(source, lang), str(source), *(["--emit=metadata", "-o", str(out)] if lang == "rust" else ["-fsyntax-only"])]
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=COMPILE_TIMEOUT_S, stdin=subprocess.DEVNULL, cwd=ROOT)
    finally:
        source.unlink(missing_ok=True)
        out.unlink(missing_ok=True)
    message = _program_messages(p.stderr, source, lang) or "it does not compile" if p.returncode else ""
    part = note.with_name(f"{note.name}.{os.getpid()}.{threading.get_ident()}")
    part.write_text(message)
    part.replace(note)
    return message or None


def _prune(stem: str, lang: str) -> None:
    """Drop the oldest programs of an exercise; whatever is needed again is simply rebuilt."""
    programs = [p for p in (BUILD / "programs").glob(f"{stem}-{lang}-*") if not p.suffix]

    def age(p: Path) -> float:
        try:
            return p.stat().st_mtime
        except FileNotFoundError:
            return 0.0

    for old in sorted(programs, key=age, reverse=True)[KEEP:]:
        for p in (old, old.with_name(old.name + langs.LANGS[lang].ext), old.with_name(old.name + ".dSYM")):
            if p.is_file():
                p.unlink(missing_ok=True)


if sys.byteorder not in ("little", "big"):  # pragma: no cover - both sides use the machine's own order
    raise RuntimeError("unknown byte order")
