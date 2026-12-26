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


class Node:
    """One node of the trie. It stands for one prefix: the letters on the way from the root down to it."""

    def __init__(self) -> None:
        self.children: dict[str, Node] = {}  # letter -> the node for this node's prefix followed by that letter
        self.ends = 0  # how many added words end exactly here
        self.passes = 0  # how many added words start with this node's prefix (step 2)


class CountingTrie:
    # --- step 1 (and step 3: the number of nodes)
    def __init__(self) -> None:
        # TODO: your code here
        raise NotImplementedError

    # --- step 1 (and step 2: passes; step 3: the number of nodes)
    def add(self, word: str) -> None:
        # TODO: your code here
        raise NotImplementedError

    def count(self, word: str) -> int:
        # TODO: your code here
        raise NotImplementedError

    # --- step 2
    def count_prefix(self, prefix: str) -> int:
        # TODO: your code here
        raise NotImplementedError

    # --- step 3
    def remove(self, word: str) -> bool:
        # TODO: your code here
        raise NotImplementedError

    def node_count(self) -> int:
        # TODO: your code here
        raise NotImplementedError

    # --- step 4
    def complete(self, prefix: str) -> list[str]:
        # TODO: your code here
        raise NotImplementedError
