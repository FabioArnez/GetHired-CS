"""alg78 · Implement a Trie  (medium · 25 min)

Pattern: prefix tree (nested maps + end-of-word flag)            Similar: LeetCode 208
Why it matters: the data structure behind autocomplete, longest-match tokenisers and
constrained decoding (masking a language model's next-token choices to stay inside a set of
allowed strings). It is also a clean small class to design live: nodes, invariants, methods.

Problem
-------
Implement a class `Trie` for a set of lowercase words:

  * Trie()                       an empty set.
  * insert(word) -> None         add `word` (inserting it again changes nothing).
  * search(word) -> bool         True if `word` was inserted (a prefix of an inserted word
                                 does not count).
  * starts_with(prefix) -> bool  True if some inserted word starts with `prefix`
                                 (a word counts as a prefix of itself).

Design the node representation yourself.

Examples
--------
    t = Trie()
    t.insert("jepa")
    t.search("jepa")        ->  True
    t.search("jep")         ->  False     only a prefix
    t.starts_with("jep")    ->  True
    t.insert("jet")
    t.starts_with("je")     ->  True
    t.search("je")          ->  False

Constraints
-----------
Words and prefixes are non-empty strings of lowercase letters, length <= 30; up to 3 * 10^4
calls in total.

Aim for
-------
Each operation O(L) for a word or prefix of length L, independent of how many words are
stored.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "A node represents a prefix. It needs its children (one per next letter) and a flag saying "
    "whether the prefix itself is a complete inserted word.",
    "A node can be a small {{class with `children: dict[str, Node]` and `is_word: bool` :: struct "
    "with `unordered_map<char, Node*> children` (or an array of 26 pointers) and `bool is_word = "
    "false` :: struct with `children: HashMap<char, Node>` and `is_word: bool`; derive Default for "
    "it}}. insert walks down letter by letter, creating missing children, then sets is_word on the "
    "last node.",
    "search and starts_with share a walk: follow the letters, returning None as soon as a child is "
    "missing. search then checks node.is_word; starts_with only checks the walk succeeded.",
]


class _Node:
    __slots__ = ("children", "is_word")  # many small objects: slots save memory

    def __init__(self) -> None:
        self.children: dict[str, _Node] = {}
        self.is_word = False


# <<< HIDE


class Trie:
    def __init__(self) -> None:
        # >>> SOLUTION
        self.root = _Node()  # the node for the empty prefix
        # <<< SOLUTION

    # >>> HIDE
    def _walk(self, s: str) -> _Node | None:
        """The node for prefix `s`, or None if no inserted word starts with `s`."""
        node = self.root
        for ch in s:
            node = node.children.get(ch)
            if node is None:
                return None
        return node

    # <<< HIDE
    def insert(self, word: str) -> None:
        # >>> SOLUTION
        node = self.root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = _Node()
            node = node.children[ch]
        node.is_word = True  # mark the END; the path alone only says "prefix"
        # <<< SOLUTION

    def search(self, word: str) -> bool:
        # >>> SOLUTION
        node = self._walk(word)
        return node is not None and node.is_word
        # <<< SOLUTION

    def starts_with(self, prefix: str) -> bool:
        # >>> SOLUTION
        return self._walk(prefix) is not None
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: insert / search / starts_with are O(L). Memory: O(total characters inserted)
#   nodes in the worst case (no shared prefixes); shared prefixes are stored once.
#
# Node representations:
#   * dict of children (used here): compact for sparse alphabets, works for any characters.
#   * list of 26 slots: faster indexing (ord(ch) - ord("a")), but 26 pointers per node.
#   * Nested plain dicts with a sentinel key: root = {}; node = node.setdefault(ch, {});
#     node["$"] = True at the end. Shortest to type in an interview; say that "$" must not be a
#     valid character.
#
# Common bugs:
#   * search returns True for prefixes (forgetting the is_word flag).
#   * Marking is_word on every node along the path.
#   * A class-level mutable default (children = {} in the class body): every node shares it.
#
# Follow-ups interviewers ask:
#   * delete(word)?  Unset is_word; then prune nodes bottom-up that have no children and are
#     not words (recursion returning "can delete me").
#   * How many words start with p?  Store a counter in each node, incremented on insert.
#   * Autocomplete top-k?  From the prefix node, DFS (or keep the best k completions cached in
#     each node, updated on insert).
#   * Wildcard '.' in search (LeetCode 211)?  DFS: at a '.', try every child.
#   * Many words on a grid (LeetCode 212)?  Trie + grid backtracking (alg65).
#   * Constrained decoding: at each step, the allowed next tokens are the children of the
#     current trie node; mask every other logit to -inf.
# Related: alg65 (word search), alg66 (letter combinations), alg72 (word break).
# <<< HIDE
