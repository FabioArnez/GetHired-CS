"""Flashcards from the theory/ question banks.

A question in theory/*.md looks like::

    ### Q7. Why do we divide attention logits by sqrt(d_k)? `[core]`

    <details><summary>Answer</summary>

    ...markdown...

    </details>

Text between the question and the answer (a program, say) belongs to the question. A bank whose file name ends in a
language of the gym (`11_cpp.md`, `12_rust.md`) is offered only to those who use that language.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from gymlib.langs import LANGS
from gymlib.loader import ROOT

THEORY = ROOT / "theory"

QUESTION_RE = re.compile(r"^### Q(?P<n>\d+)\.\s+(?P<text>.+?)\s+`\[(?P<tag>core|deep)\]`\s*$")
ANSWER_RE = re.compile(r"<details>\s*<summary>\s*Answer\s*</summary>(?P<body>.*?)</details>", re.S)


@dataclass(frozen=True)
class Card:
    file: str  # e.g. "02_probability_statistics"
    n: int
    text: str
    tag: str
    answer: str
    body: str = ""  # what stands between the question and the answer

    @property
    def key(self) -> str:
        return f"{self.file}#Q{self.n}"


def parse_file(path: Path) -> list[Card]:
    lines = path.read_text().splitlines()
    starts = [(i, QUESTION_RE.match(line)) for i, line in enumerate(lines)]
    starts = [(i, m) for i, m in starts if m]
    cards = []
    for k, (i, m) in enumerate(starts):
        end = starts[k + 1][0] if k + 1 < len(starts) else len(lines)
        block = "\n".join(lines[i + 1 : end])
        am = ANSWER_RE.search(block)
        answer = am["body"].strip() if am else block.strip()
        cards.append(Card(path.stem, int(m["n"]), m["text"], m["tag"], answer, block[: am.start()].strip() if am else ""))
    return cards


def bank_lang(stem: str) -> str | None:
    """The language that a bank is about, or None for the banks that are for everybody."""
    name = stem.partition("_")[2]
    return name if name in LANGS else None


def load_cards(topic: str | None = None, directory: Path = THEORY, langs=None) -> list[Card]:
    """`langs`: the languages of the learner. A bank about another language is left out, unless the topic names it."""
    cards: list[Card] = []
    for path in sorted(directory.glob("[0-9]*.md")):
        if topic and topic.lower() not in path.stem.lower():
            continue
        lang = bank_lang(path.stem)
        if lang and langs is not None and lang not in langs and (topic or "").lower() not in (lang, path.stem.lower()):
            continue
        cards.extend(parse_file(path))
    return cards
