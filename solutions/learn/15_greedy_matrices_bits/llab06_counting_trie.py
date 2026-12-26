"""llab06 · Build a Counting Trie  (medium · 35 min)

Lesson: Lab: build a counting trie (learn/15_greedy_matrices_bits)
Kind: build it, step by step. Do the steps in order and run the tests after each one.

Problem
-------
Write the class `CountingTrie`: a collection of words that counts. A word can be added several times, and the
trie answers two questions without looking through its words: "how many times was this word added?" and "how
many of the added words start with this prefix?".

The words are kept in a tree of `Node` objects, one node for every prefix of every word:

  * the root stands for the empty prefix "";
  * the child of a node under the letter ch stands for the node's prefix followed by ch;
  * so the walk from the root along the letters of a word, one child per letter, ends at the node of that word.

The class `Node` is given. Use it for every node, the root included, and use its three fields:

    children    a dict from a letter to the child node for that letter (empty if there is no child)
    ends        how many of the added words end exactly at this node (0: its prefix is not a word)
    passes      how many of the added words start with this node's prefix; a word that ends at the node is
                one of them (from step 2 on)

Do not keep the words in a list, a set, a dict or a `Counter` beside the tree: every answer must come from the
nodes. The tests count how often your methods read the field `children`, to tell a walk along one word from a
walk over the whole tree.

Interface. L is the length of the word or prefix that is given.

    CountingTrie()          an empty trie: a root and nothing else
    t.add(word)             add one copy of the word; returns None                                O(L)
    t.count(word)           how many copies of exactly this word are in the trie. 0 if there      O(L)
                            is none: a prefix of an added word is not that word
    t.count_prefix(p)       how many of the added words, every copy counted, start with p.        O(L)
                            A word starts with itself, and every word starts with "", so
                            count_prefix("") is the number of words in the trie
    t.remove(word)          take ONE copy of the word out and return True. If the trie holds      O(L)
                            no copy, change nothing and return False. A node that no word
                            passes through any more leaves the tree; the root always stays
    t.node_count()          the number of nodes in the tree, the root included                    O(1)
    t.complete(p)           the different words that start with p, each of them once, as a new    visits the nodes of
                            list in alphabetical order; [] if there are none                      p and those below p

`node_count` is O(1) because the trie keeps the number of its nodes in a field. Give that field another name
than the method (`self.nodes`, say): a field `self.node_count` would hide the method, and `t.node_count()`
would fail with "'int' object is not callable".

A word is a string of one or more lowercase letters, a to z. The empty string is not a word: `add("")` raises
`ValueError` and changes nothing, `count("")` is 0 and `remove("")` is False. As a prefix the empty string is
welcome: `count_prefix("")` and `complete("")` are about all words.

Examples
--------
    t = CountingTrie()
    t.add("cat"); t.add("car"); t.add("cat"); t.add("card"); t.add("do")
    t.count("cat")            ->  2
    t.count("ca")             ->  0        a prefix of three words, but not a word that was added
    t.count("cards")          ->  0
    t.count_prefix("ca")      ->  4        cat, cat, car, card
    t.count_prefix("car")     ->  2        car, card
    t.count_prefix("")        ->  5
    t.node_count()            ->  8        the root and c, ca, cat, car, card, d, do
    t.complete("ca")          ->  ["car", "card", "cat"]
    t.complete("")            ->  ["car", "card", "cat", "do"]
    t.remove("cat")           ->  True     one copy is left, and no node goes
    t.remove("cow")           ->  False
    t.remove("card")          ->  True     the node of "card" goes; the node of "car" stays, "car" ends there
    t.node_count()            ->  7
    t.remove("do")            ->  True     the nodes of "do" and "d" go
    t.node_count()            ->  5

Aim for
-------
The costs in the interface: `count_prefix` reads one number at the end of one walk, and `complete` never looks
at a part of the tree that is not under its prefix.
"""

from __future__ import annotations

STEPS = [
    "`__init__`, `add` and `count`: one node per letter; a word is counted at the node where it ends",
    "`count_prefix`: every node knows how many words pass through it, so one walk gives the answer",
    "`remove` and `node_count`: one copy leaves, and with it every node that no word passes through",
    "`complete`: the different words under a prefix, in alphabetical order, by a walk below its node",
]

# >>> HIDE
HINTS = [
    "Step 1: `self.root = Node()`. `add(word)`: start with `node = self.root`; for each letter `ch`, make the "
    "child if it is missing (`if ch not in node.children: node.children[ch] = Node()`), then step down "
    "(`node = node.children[ch]`). After the last letter, `node.ends += 1`. `count(word)` is the same walk "
    "without making anything: when a letter has no child the answer is 0, otherwise it is `ends` of the node "
    "you arrive at. A walk that returns the node it arrives at, or None, is worth a helper method of its own.",
    "Step 2: in `add`, add 1 to `passes` of every node on the way, the root included: the root before the loop, "
    "each child right after you step down to it. `count_prefix(p)` is then the walk of `count` with `passes` in "
    "place of `ends`. For the empty prefix the walk makes no step and you read the root: the total.",
    "Step 3: first find out whether there is a copy (`self.count(word) == 0`: return False), because a failed "
    "remove must change nothing. Then walk again and take 1 off `passes` of every node, the root included. The "
    "first child whose `passes` drops to 0 was used by this word alone: delete it from its parent with "
    "`del node.children[ch]` and stop, everything below it goes with it. If you reach the end, take 1 off "
    "`ends` there. For `node_count`, keep a number: 1 in `__init__`, plus 1 for every `Node()` in `add`, and in "
    "`remove` minus one for the child you cut and one for every letter of the word after it: the part that is "
    "cut off is a chain, with one node per letter.",
    "Step 4: walk to the node of the prefix; if the walk falls off, return []. From that node, a recursive "
    "helper with three arguments, the node, the word spelled so far and the result list: if `node.ends > 0`, "
    "append the word; then for each letter in `sorted(node.children)`, call the helper on that child with the "
    "word plus the letter. A node's own word before its children, and the children in alphabetical order, "
    "gives the whole list in alphabetical order without sorting any words.",
]
# <<< HIDE


class Node:
    """One node of the trie. It stands for one prefix: the letters on the way from the root down to it."""

    def __init__(self) -> None:
        self.children: dict[str, Node] = {}  # letter -> the node for this node's prefix followed by that letter
        self.ends = 0  # how many added words end exactly here
        self.passes = 0  # how many added words start with this node's prefix (step 2)


class CountingTrie:
    # --- step 1 (and step 3: the number of nodes)
    def __init__(self) -> None:
        # >>> SOLUTION
        self.root = Node()  # the empty prefix: every word passes through it
        self.nodes = 1  # the number of nodes, so that node_count() is O(1)
        # <<< SOLUTION

    # --- step 1 (and step 2: passes; step 3: the number of nodes)
    def add(self, word: str) -> None:
        # >>> SOLUTION
        if not word:
            raise ValueError("the empty string is not a word")
        node = self.root
        node.passes += 1
        for ch in word:
            if ch not in node.children:
                node.children[ch] = Node()
                self.nodes += 1
            node = node.children[ch]
            node.passes += 1  # this word starts with the prefix of every node on its way
        node.ends += 1  # the mark that tells a word from a mere prefix
        # <<< SOLUTION

    def count(self, word: str) -> int:
        # >>> SOLUTION
        node = self._walk(word)
        return 0 if node is None else node.ends  # the root's `ends` is always 0, so count("") is 0
        # <<< SOLUTION

    # --- step 2
    def count_prefix(self, prefix: str) -> int:
        # >>> SOLUTION
        node = self._walk(prefix)
        return 0 if node is None else node.passes
        # <<< SOLUTION

    # --- step 3
    def remove(self, word: str) -> bool:
        # >>> SOLUTION
        if self.count(word) == 0:  # look before changing anything: a failed remove leaves no trace
            return False
        node = self.root
        node.passes -= 1
        for i, ch in enumerate(word):
            child = node.children[ch]
            child.passes -= 1
            if child.passes == 0:  # only this copy used the child, so only the rest of this word hangs below it
                del node.children[ch]
                self.nodes -= len(word) - i  # the child and one node for every letter after it
                return True
            node = child
        node.ends -= 1
        return True
        # <<< SOLUTION

    def node_count(self) -> int:
        # >>> SOLUTION
        return self.nodes
        # <<< SOLUTION

    # --- step 4
    def complete(self, prefix: str) -> list[str]:
        # >>> SOLUTION
        words: list[str] = []
        start = self._walk(prefix)
        if start is not None:
            self._collect(start, prefix, words)
        return words
        # <<< SOLUTION

    # >>> HIDE
    def _walk(self, text: str) -> Node | None:
        """The node that stands for `text`, or None if no added word starts with it."""
        node = self.root
        for ch in text:
            if ch not in node.children:
                return None
            node = node.children[ch]
        return node

    def _collect(self, node: Node, word: str, words: list[str]) -> None:
        """Append every word at or below `node`: the node's own word first, then its children by letter."""
        if node.ends > 0:
            words.append(word)
        for ch in sorted(node.children):
            self._collect(node.children[ch], word + ch, words)
    # <<< HIDE


# >>> HIDE
# Notes
# -----
# Costs: `add`, `count`, `count_prefix` and `remove` take one step per letter, O(L), however many words the
#   trie holds. `complete` visits the nodes of the prefix and the nodes below it (and sorts at most 26 letters
#   at each). Memory: one node per different prefix. In Python a node is an object with a dict of its own, so
#   a trie costs far more memory than a set of the same words unless the words share long beginnings.
# The invariant that carries steps 2 and 3: `passes` of a node is the number of added words that start with
#   its prefix. It equals `ends` of the node plus `passes` of all its children. `add` and `remove` keep it by
#   touching every node of one path, which they walk anyway.
# Why `ends` is needed: the node of "car" exists as soon as "card" is added. Only a mark at the node can say
#   whether "car" itself was added. A set of words needs a flag there, a counting collection a number.
# Why the cut in `remove` is right: when `passes` of a child drops to 0, the removed copy was the only word
#   through it. So nothing but the rest of this one word hangs below, a chain, and one `del` cuts all of it.
#   An equivalent rule without `passes`: walk back up from the end and delete nodes while they have no
#   children and no word ends at them.
# Common bugs: `count` that answers 1 for a prefix (the walk arrived, but `ends` was not read); a `remove`
#   that lowers counts on the way down and then finds out that the word is not there; forgetting that the
#   root passes every word; sorting words in `complete` (not wrong, but the walk order is alphabetical already).
# What Python offers instead: there is no trie in the standard library. For whole words a `Counter` (a dict)
#   is simpler and faster: `count` in O(1) on average. For prefix questions on words that do not change, a
#   sorted list answers with `bisect`: all words with one prefix are neighbours, so two binary searches find
#   the block in O(L log n), and the memory is the words alone. The trie wins when words come and go between
#   the questions, because inserting into a sorted list is O(n).
# The plain version, a set of words without counts and without removal, is the gym exercise alg78.
# Follow-up questions: "the longest prefix shared by all words?" (walk down from the root while a child has
#   `passes` equal to the root's). "The k most frequent completions?" (walk the subtree with a heap of size
#   k, or keep the best completions at every node and pay for it on `add`). "Less memory?" (merge chains of
#   single children into one node with a string on its edge: a radix tree.)
# <<< HIDE
