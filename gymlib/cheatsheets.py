"""Quick-reference cheat sheets (cheatsheets/*.md) for the GUI's Cheat sheet tab and `gym.py cheat`.

A sheet is Markdown: a `# <Name> cheat sheet` title, then `## Section`s made of paragraphs, list items, tables and
code fences. Search keeps a whole section when its heading matches, and otherwise only the matching blocks:
a table row (under its header), a list item, a paragraph, or one top-level chunk of a code fence (chunks are
separated by two blank lines, so each template function is found on its own).
"""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass
from pathlib import Path

from gymlib.langs import COMPILED, PYTHON
from gymlib.loader import ROOT

SHEETS_DIR = ROOT / "cheatsheets"
ORDER = ("python", "algorithms", "cpp", "rust", "numpy", "pytorch")
ALIASES = {"py": "python", "alg": "algorithms", "algo": "algorithms", "algos": "algorithms", "c++": "cpp", "rs": "rust", "np": "numpy",
           "torch": "pytorch", "pt": "pytorch"}
TRACK_SHEET = {"00_python_warmups": "python", "01_algorithms": "algorithms", "02_numpy": "numpy",
               "10_practical_engineering": "python", "learn": "python"}  # every other track is PyTorch


@dataclass(frozen=True)
class Sheet:
    key: str  # file stem, e.g. "numpy"
    title: str  # e.g. "NumPy"
    path: Path
    markdown: str  # its code in Python

    def in_language(self, lang: str) -> str:
        return in_language(self.path, lang)

    @property
    def sections(self) -> list[str]:
        return [title for title, _ in sections(self.markdown) if title]


def load_sheets() -> list[Sheet]:
    rank = {k: i for i, k in enumerate(ORDER)}
    out = []
    sheets = [p for p in SHEETS_DIR.glob("*.md") if "." not in p.stem]  # algorithms.cpp.md belongs to algorithms.md
    for path in sorted(sheets, key=lambda p: (rank.get(p.stem, len(ORDER)), p.stem)):
        text = path.read_text()
        m = re.search(r"^# (.+?)\s*$", text, re.M)
        title = re.sub(r"\s+cheat sheet$", "", m.group(1), flags=re.I) if m else path.stem
        out.append(Sheet(path.stem, title, path, text))
    return out


# ----------------------------------------------------------------------------- code in several languages

# A page `X.md` with Python code may have `X.cpp.md` and `X.rust.md` beside it: one code block for each Python block of
# the page, in the same order (tooling_tests/test_templates.py checks the numbers and runs the code).
_PYTHON_FENCE = re.compile(r"^```python\b[^\n]*\n.*?^```[ \t]*$", re.M | re.S)


def versions(path: Path) -> dict[str, list[str]]:
    """The code blocks of a page in the other languages, fences included; without a language whose number differs."""
    n = len(_PYTHON_FENCE.findall(path.read_text()))
    out = {}
    for lang in COMPILED:
        beside = path.with_name(f"{path.stem}.{lang}.md")
        if beside.exists():
            blocks = re.findall(rf"^```{lang}\b[^\n]*\n.*?^```[ \t]*$", beside.read_text(), re.M | re.S)
            if len(blocks) == n:
                out[lang] = blocks
    return out


def with_versions(path: Path) -> str:
    """The page with every Python block followed by the same in C++ and Rust: the GUI makes tabs of them."""
    others = versions(path)
    n = iter(range(10**6))

    def add(m: re.Match) -> str:
        k = next(n)
        return "\n\n".join([m[0], *(blocks[k] for blocks in others.values())])

    return _PYTHON_FENCE.sub(add, path.read_text())


def in_language(path: Path, lang: str) -> str:
    """The page with its code in one language (Python where there is no other version)."""
    blocks = versions(path).get(lang) if lang != PYTHON else None
    if not blocks:
        return path.read_text()
    left = iter(blocks)
    return _PYTHON_FENCE.sub(lambda m: next(left), path.read_text())


def sheet_for_track(track: str, lang: str = "python") -> str:
    """The sheet that opens first beside an exercise."""
    if lang != "python":
        return lang
    return TRACK_SHEET.get(track, "pytorch")


def resolve(word: str) -> str | None:
    """A sheet key from a loose name ('np', 'torch', 'algorithms'), or None."""
    word = word.lower()
    keys = {s.key for s in load_sheets()}
    key = ALIASES.get(word, word)
    return key if key in keys else None


# ----------------------------------------------------------------------------- parsing and search


def sections(markdown: str) -> list[tuple[str, list[str]]]:
    """[(heading, blocks)] split at `## ` lines outside code fences; the part before the first one has heading ''."""
    out: list[tuple[str, list[str]]] = []
    title, lines, fenced = "", [], False
    for line in markdown.splitlines():
        if line.startswith("```"):
            fenced = not fenced
        if not fenced and line.startswith("## "):
            out.append((title, _blocks(lines)))
            title, lines = line[3:].strip(), []
        elif not (not fenced and line.startswith("# ")):  # drop the sheet title
            lines.append(line)
    out.append((title, _blocks(lines)))
    return [(t, b) for t, b in out if t or b]


def _blocks(lines: list[str]) -> list[str]:
    """Paragraphs, list items, tables and code-fence chunks, each as one Markdown string."""
    blocks: list[str] = []
    cur: list[str] = []
    kind = ""  # "", "fence", "table", "item", "para"

    def flush() -> None:
        nonlocal cur, kind
        if cur:
            blocks.extend(_fence_chunks(cur) if kind == "fence" else ["\n".join(cur)])
        cur, kind = [], ""

    for line in lines:
        if kind == "fence":
            cur.append(line)
            if line.startswith("```"):
                flush()
        elif line.startswith("```"):
            flush()
            cur, kind = [line], "fence"
        elif not line.strip():
            flush()
        elif line.startswith("|"):
            if kind != "table":
                flush()
                kind = "table"
            cur.append(line)
        elif re.match(r"(?:[-*]|\d+\.) ", line):
            flush()
            cur, kind = [line], "item"
        elif kind in ("item", "para") and cur:
            cur.append(line)  # continuation line
        else:
            flush()
            cur, kind = [line], "para"
    flush()
    return blocks


def _fence_chunks(fence: list[str]) -> list[str]:
    """Split a code fence into top-level chunks: at two blank lines, or at one blank line between two unindented
    lines (one-liner groups). A chunk of only imports, decorators or comments joins the next one."""
    opening, body = fence[0], fence[1:-1]
    chunks: list[list[str]] = []
    cur: list[str] = []
    blank, prev = 0, ""
    for line in body:
        if not line.strip():
            blank += 1
            cur.append(line)
            continue
        top = not line.startswith((" ", "\t"))
        if top and any(ln.strip() for ln in cur) and (blank >= 2 or (blank == 1 and not prev.startswith((" ", "\t")))):
            chunks.append(cur)
            cur = []
        blank, prev = 0, line
        cur.append(line)
    chunks.append(cur)
    merged: list[list[str]] = []
    for chunk in chunks:
        first = next((ln for ln in chunk if ln.strip()), "")
        if merged and (first.startswith("impl ") or all(ln.startswith(("import ", "from ", "@", "#", "//", "use ")) for ln in merged[-1] if ln.strip())):
            merged[-1] += chunk
        else:
            merged.append(chunk)
    return ["\n".join([opening, *_trim(c), "```"]) for c in merged]


def _trim(lines: list[str]) -> list[str]:
    while lines and not lines[-1].strip():
        lines = lines[:-1]
    while lines and not lines[0].strip():
        lines = lines[1:]
    return lines


def _matcher(query: str):
    words = query.lower().split()
    return lambda text: all(w in text.lower() for w in words)


def search(markdown: str, query: str) -> tuple[list[tuple[str, list[str]]], int]:
    """The parts of a sheet that match every word of `query` (case-insensitive), and how many units matched."""
    hit = _matcher(query)
    found, count = [], 0
    for title, blocks in sections(markdown):
        whole = bool(title) and hit(title)
        kept = []
        for b in blocks:
            if b.startswith("|"):
                rows = b.splitlines()
                body = [r for r in rows[2:] if whole or hit(f"{title} {rows[0]} {r}")]
                if body:
                    kept.append("\n".join(rows[:2] + body))
                    count += len(body)
            elif whole or (hit(f"{title} {b}") and not _imports_only(b)):  # every name is imported: just noise
                kept.append(b)
                count += 1
        if kept:
            found.append((title, kept))
    return found, count


def _imports_only(block: str) -> bool:
    if not block.startswith("```"):
        return False
    if block.startswith(("```cpp", "```rust")):
        return all(ln.startswith(("#include", "using ", "use ", "type ")) for ln in block.splitlines()[1:-1] if ln.strip())
    try:
        body = ast.parse("\n".join(block.splitlines()[1:-1])).body
    except SyntaxError:
        return False
    return bool(body) and all(isinstance(node, (ast.Import, ast.ImportFrom)) for node in body)


def to_markdown(found: list[tuple[str, list[str]]]) -> str:
    return "\n\n".join((f"## {title}\n\n" if title else "") + "\n\n".join(blocks) for title, blocks in found)
