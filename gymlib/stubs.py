"""Generate an exercise stub from a reference solution.

Markers (each on its own line, at the indentation of the code it wraps):

    # >>> SOLUTION            Replaced in the stub. By default the stub gets
    ...reference code...        `# TODO: your code here` + `raise NotImplementedError`.
    # === STUB                Optional. Lines after it are the stub's code instead of the
    # ...commented code...      default; write them commented out with "# " so the
    # <<< SOLUTION              solution file still runs. "# # text" gives a comment.

    # >>> HIDE                Removed from the stub entirely: HINTS, NOTES, imports or
    ...                         helpers that would give the approach away.
    # <<< HIDE

C++ and Rust solutions use the same markers behind // instead of #, and the default stub line of the language
(`throw NotImplemented();`, `todo!()`). Nothing here checks that such a stub compiles: `gym.py selfcheck` does.
"""

from __future__ import annotations

import ast
import re
import textwrap
from dataclasses import dataclass
from functools import lru_cache

from gymlib.langs import LANGS, PYTHON


@dataclass(frozen=True)
class Markers:
    MARK: re.Pattern
    SEP: re.Pattern
    COMMENTED: re.Pattern
    NEAR: re.Pattern  # a malformed marker


@lru_cache(maxsize=None)
def markers(lang: str = PYTHON) -> Markers:
    c = re.escape(LANGS[lang].comment)
    return Markers(
        re.compile(rf"^(?P<indent>[ \t]*){c} (?P<dir>>>>|<<<) (?P<kind>SOLUTION|HIDE)[ \t]*$"),
        re.compile(rf"^[ \t]*{c} === STUB[ \t]*$"),
        re.compile(rf"^(?P<indent>[ \t]*){c}(?: (?P<rest>.*))?$"),
        re.compile(rf"^[ \t]*{c}\s*(?:(?:>>>|<<<)\s*(?:SOLUTION|HIDE)|===\s*STUB)", re.I),
    )


class StubError(ValueError):
    pass


def _uncomment(line: str, where: str, lang: str) -> str:
    if not line.strip():
        return ""
    m = markers(lang).COMMENTED.match(line)
    if m is None:
        c = LANGS[lang].comment
        raise StubError(f"{where}: lines after '{c} === STUB' must be commented out with '{c} '")
    return m["indent"] + (m["rest"] or "")


def _trailing_blank(out: list[str]) -> int:
    n = 0
    for line in reversed(out):
        if line.strip():
            break
        n += 1
    return n


def make_stub(source: str, filename: str = "<solution>", lang: str = PYTHON) -> str:
    MARK, SEP, NEAR = markers(lang).MARK, markers(lang).SEP, markers(lang).NEAR
    comment = LANGS[lang].comment
    lines = source.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        m = MARK.match(line)
        if m is None:
            if SEP.match(line):
                raise StubError(f"{filename}:{i + 1}: '# === STUB' outside a SOLUTION block")
            if NEAR.match(line):
                raise StubError(f"{filename}:{i + 1}: malformed marker {line.strip()!r}")
            out.append(line)
            i += 1
            continue
        if m["dir"] == "<<<":
            raise StubError(f"{filename}:{i + 1}: closing marker without an opening one")
        kind, indent = m["kind"], m["indent"]
        j = i + 1
        body: list[str] = []
        while True:
            if j >= len(lines):
                raise StubError(f"{filename}:{i + 1}: '# >>> {kind}' is never closed")
            mj = MARK.match(lines[j])
            if mj is not None:
                if mj["dir"] == "<<<" and mj["kind"] == kind:
                    break
                raise StubError(f"{filename}:{j + 1}: markers cannot be nested")
            body.append(lines[j])
            j += 1
        if kind == "SOLUTION":
            seps = [k for k, b in enumerate(body) if SEP.match(b)]
            if len(seps) > 1:
                raise StubError(f"{filename}:{i + 1}: more than one '# === STUB' in a block")
            if seps:
                start = seps[0]
                for k, b in enumerate(body[start + 1 :], start=i + start + 3):
                    out.append(_uncomment(b, f"{filename}:{k}", lang))
            else:
                if indent == "":
                    raise StubError(
                        f"{filename}:{i + 1}: a module-level SOLUTION block needs a '# === STUB' section"
                    )
                out.append(f"{indent}{comment} TODO: your code here")
                after = next((x.strip() for x in lines[j + 1 :] if x.strip() and not x.strip().startswith("//")), "")
                more = ";" if lang == "rust" and not after.startswith("}") else ""  # todo!() followed by another statement
                out.append(f"{indent}{LANGS[lang].placeholder}{more}")
        i = j + 1
        if kind == "HIDE":  # do not leave more than two blank lines where a block was removed
            while i < len(lines) and not lines[i].strip():
                if _trailing_blank(out) < 2:
                    out.append("")
                i += 1

    text = "\n".join(out)
    text = text.rstrip("\n") + "\n"
    if lang != PYTHON:
        return text
    try:
        compile(text, filename, "exec")
    except SyntaxError as exc:
        raise StubError(f"{filename}: generated stub is not valid Python: {exc}") from exc
    return text


def split_solution(source: str, lang: str = PYTHON) -> tuple[str, str]:
    """(reference code, notes) for the compare view: markers removed, HINTS and stub alternatives
    dropped, hidden imports/helpers kept; comment-only HIDE blocks become Markdown notes."""
    MARK, SEP = markers(lang).MARK, markers(lang).SEP
    comment = re.escape(LANGS[lang].comment)
    lines = source.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    code: list[str] = []
    notes: list[str] = []
    i = 0
    while i < len(lines):
        m = MARK.match(lines[i])
        if m is None or m["dir"] == "<<<":
            if m is None:
                code.append(lines[i])
            i += 1
            continue
        kind = m["kind"]
        j = i + 1
        body: list[str] = []
        while j < len(lines):
            mj = MARK.match(lines[j])
            if mj and mj["dir"] == "<<<" and mj["kind"] == kind:
                break
            body.append(lines[j])
            j += 1
        if kind == "SOLUTION":
            sep = next((k for k, b in enumerate(body) if SEP.match(b)), len(body))
            code.extend(body[:sep])
        else:
            nonblank = [b for b in body if b.strip()]
            if nonblank and all(b.lstrip().startswith(LANGS[lang].comment) for b in nonblank):
                notes.append("\n".join(re.sub(rf"^\s*{comment} ?", "", b) for b in body).strip("\n"))
            elif any(re.match(r"^\s*HINTS\s*[:=]", b) for b in body):
                try:
                    tree = ast.parse(textwrap.dedent("\n".join(body)))
                except SyntaxError:
                    tree = None
                if tree is not None:
                    drop: set[int] = set()
                    for node in tree.body:
                        targets = (
                            node.targets if isinstance(node, ast.Assign)
                            else [node.target] if isinstance(node, ast.AnnAssign) else []
                        )
                        if any(isinstance(t, ast.Name) and t.id == "HINTS" for t in targets):
                            drop.update(range(node.lineno - 1, node.end_lineno))
                    kept = [b for k, b in enumerate(body) if k not in drop]
                    if any(b.strip() for b in kept):
                        code.extend(kept)
            else:
                code.extend(body)
        i = j + 1
    text = re.sub(r"\n{4,}", "\n\n\n", "\n".join(code)).rstrip("\n") + "\n"
    return text, "\n\n".join(n for n in notes if n)
