"""llab03 · Build a Linked Deque  (medium · 40 min)

Lesson: Lab: build a linked deque (learn/07_linked_lists)
Kind: build it, step by step. Do the steps in order and run the tests after each one.

Problem
-------
Write the class `LinkedDeque`: a double-ended queue made of doubly linked nodes. Every value sits in a node of
its own, and a node knows the node before it (`prev`) and the node after it (`next`).

The chain is held between two **sentinel** nodes that carry no value and are never removed: `self.head` stands
before the first value and `self.tail` after the last. In an empty deque they point at each other:
`head.next is tail` and `tail.prev is head`. So every node that holds a value has a node on both sides, and no
method needs a special case for an empty deque or for the first or last value.

The class `Node` is given: `Node(val)` makes a node with the fields `val`, `prev` and `next` (both None at
first). The two sentinels must be called `self.head` and `self.tail`: the tests walk the chain from both of them
to check every link. Do not store the values in a Python list or a `collections.deque`.

Interface. All of it except `to_list` must be O(1): no method may walk along the chain.

    LinkedDeque()          an empty deque: two sentinels linked to each other
    len(d)                 the number of values                                           O(1)
    d.push_back(x)         add x after the last value; returns the new Node               O(1)
    d.push_front(x)        add x before the first value; returns the new Node             O(1)
    d.to_list()            the values from front to back, as a new Python list            O(n)
    d.pop_front()          remove the first value and return it                           O(1)
    d.pop_back()           remove the last value and return it                            O(1)
    d.remove(node)         unlink this node from the chain and return its value           O(1)
    d.move_to_front(node)  make this node the first one; returns None                     O(1)

`pop_front` and `pop_back` raise `IndexError` on an empty deque. The `node` given to `remove` and
`move_to_front` is always a node that is in this deque at that moment (one that `push_back` or `push_front`
returned and that has not been removed since): the tests never pass anything else. A node that has been removed
is not used again.

Examples
--------
    d = LinkedDeque()
    d.push_back(4); d.push_back(8)
    d.push_front(1)
    d.to_list()            ->  [1, 4, 8]
    d.pop_back()           ->  8
    d.pop_front()          ->  1
    len(d)                 ->  1

    d = LinkedDeque()
    a = d.push_back("a"); b = d.push_back("b"); c = d.push_back("c")
    b.val                  ->  "b"
    d.remove(b)            ->  "b"        no search: the node itself says where it is
    d.to_list()            ->  ["a", "c"]
    d.move_to_front(c)
    d.to_list()            ->  ["c", "a"]

Aim for
-------
O(1) for everything except `to_list`, and not one `if` about an empty deque outside the two pops.
"""

from __future__ import annotations

from typing import Any

STEPS = [
    "`__init__`, `__len__`, `push_back` and `to_list`: two sentinels; a new node is linked in before `tail`",
    "`push_front`: the same on the other side, after `head`",
    "`pop_front` and `pop_back`: unlink the first or the last node and return its value (`IndexError` when empty)",
    "`remove(node)`: unlink a node you are holding, in O(1) and without a search",
    "`move_to_front(node)`: unlink the node and link it in again after `head`",
]


class Node:
    """One link of the chain: a value, the node before it and the node after it."""

    def __init__(self, val: Any = None) -> None:
        self.val = val
        self.prev: Node | None = None
        self.next: Node | None = None


class LinkedDeque:
    # --- step 1
    def __init__(self) -> None:
        # TODO: your code here
        raise NotImplementedError

    def __len__(self) -> int:
        # TODO: your code here
        raise NotImplementedError

    def push_back(self, x: Any) -> Node:
        # TODO: your code here
        raise NotImplementedError

    def to_list(self) -> list[Any]:
        # TODO: your code here
        raise NotImplementedError

    # --- step 2
    def push_front(self, x: Any) -> Node:
        # TODO: your code here
        raise NotImplementedError

    # --- step 3
    def pop_front(self) -> Any:
        # TODO: your code here
        raise NotImplementedError

    def pop_back(self) -> Any:
        # TODO: your code here
        raise NotImplementedError

    # --- step 4
    def remove(self, node: Node) -> Any:
        # TODO: your code here
        raise NotImplementedError

    # --- step 5
    def move_to_front(self, node: Node) -> None:
        # TODO: your code here
        raise NotImplementedError
