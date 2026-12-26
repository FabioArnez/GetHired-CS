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

# >>> HIDE
HINTS = [
    "Step 1: in `__init__` make two nodes, `self.head = Node()` and `self.tail = Node()`, point `head.next` at "
    "the tail and `tail.prev` at the head, and keep a count. `push_back(x)` puts a new node between "
    "`self.tail.prev` (take hold of it in a local name first) and `self.tail`: four links have to be set, the "
    "new node's `prev` and `next` and one link of each neighbour. Return the new node.",
    "Steps 1 and 2 are one operation: put a node between two nodes that are neighbours. Write it once as a "
    "helper method, for example `_link_between(node, before, after)`, and both pushes are one line each: "
    "between `tail.prev` and `tail`, or between `head` and `head.next`.",
    "Step 3: the first node is `self.head.next`. If the deque is empty that is the tail sentinel, which must "
    "never be unlinked, so test the count first and `raise IndexError`. To unlink a node, make its two "
    "neighbours point at each other: `node.prev.next = node.next` and `node.next.prev = node.prev`.",
    "Steps 4 and 5: the two lines that unlink a node never asked where the node is. So `remove(node)` is those "
    "two lines, the count and `return node.val`, and both pops can call it. `move_to_front(node)` is an unlink "
    "followed by the link-in of `push_front`, without making a new node: the count does not change.",
]
# <<< HIDE


class Node:
    """One link of the chain: a value, the node before it and the node after it."""

    def __init__(self, val: Any = None) -> None:
        self.val = val
        self.prev: Node | None = None
        self.next: Node | None = None


class LinkedDeque:
    # --- step 1
    def __init__(self) -> None:
        # >>> SOLUTION
        self.head = Node()  # sentinel: stands before the first value
        self.tail = Node()  # sentinel: stands after the last value
        self.head.next = self.tail
        self.tail.prev = self.head
        self.size = 0
        # <<< SOLUTION

    def __len__(self) -> int:
        # >>> SOLUTION
        return self.size
        # <<< SOLUTION

    def push_back(self, x: Any) -> Node:
        # >>> SOLUTION
        node = Node(x)
        self._link_between(node, self.tail.prev, self.tail)
        self.size += 1
        return node
        # <<< SOLUTION

    def to_list(self) -> list[Any]:
        # >>> SOLUTION
        values = []
        node = self.head.next
        while node is not self.tail:  # the sentinels are passed over: they hold no value
            values.append(node.val)
            node = node.next
        return values
        # <<< SOLUTION

    # --- step 2
    def push_front(self, x: Any) -> Node:
        # >>> SOLUTION
        node = Node(x)
        self._link_between(node, self.head, self.head.next)
        self.size += 1
        return node
        # <<< SOLUTION

    # --- step 3
    def pop_front(self) -> Any:
        # >>> SOLUTION
        if self.size == 0:  # head.next would be the tail sentinel, which must stay
            raise IndexError("pop from an empty deque")
        return self.remove(self.head.next)
        # <<< SOLUTION

    def pop_back(self) -> Any:
        # >>> SOLUTION
        if self.size == 0:
            raise IndexError("pop from an empty deque")
        return self.remove(self.tail.prev)
        # <<< SOLUTION

    # --- step 4
    def remove(self, node: Node) -> Any:
        # >>> SOLUTION
        self._unlink(node)
        self.size -= 1
        return node.val
        # <<< SOLUTION

    # --- step 5
    def move_to_front(self, node: Node) -> None:
        # >>> SOLUTION
        self._unlink(node)
        self._link_between(node, self.head, self.head.next)  # the same node again: the count is unchanged
        # <<< SOLUTION

    # >>> HIDE
    def _link_between(self, node: Node, before: Node, after: Node) -> None:
        """Put `node` between two neighbours: four links. The neighbours arrive as arguments, so they were
        read before any link changed."""
        node.prev = before
        node.next = after
        before.next = node
        after.prev = node

    def _unlink(self, node: Node) -> None:
        """Take `node` out: its two neighbours point at each other. The sentinels guarantee both exist."""
        node.prev.next = node.next
        node.next.prev = node.prev
        node.prev = node.next = None  # a removed node no longer leads into the chain
    # <<< HIDE


# >>> HIDE
# Notes
# -----
# Costs: every method O(1) except `to_list`, O(n). Memory: one node per value (a value and two references), plus
#   the two sentinels.
# Why the sentinels: without them `push_back` on an empty deque has to set both ends, and removing the first or
#   last node has to move an end instead of a neighbour's link. That is four cases per method, and each is a
#   place for a bug. With them, every value has two neighbours and each operation is the same few lines.
# The order of the link changes: reach both neighbours BEFORE changing a link, or pass them as arguments as
#   `_link_between` does. After `before.next = node`, the expression `before.next` no longer leads to the old
#   neighbour.
# Why `remove(node)` is the point of the lab: an array must shift everything behind a removed value, O(n), and
#   a singly linked list must walk from the head to find the node in front, O(n). With `prev` the node itself
#   leads to both neighbours. A cache that throws out the entry that was not used for the longest time needs
#   exactly this pair: `remove` and `move_to_front` on a node it already holds (alg35).
# What Python's own deque does differently:
#   - `collections.deque` is also doubly linked, but its links join blocks of 64 slots, not single values. That
#     saves memory and makes walking fast, and it gives `d[i]` in O(n / 64) steps.
#   - It never hands out its nodes, so it cannot remove from the middle in O(1): `del d[i]` and `d.remove(x)`
#     are O(n). When you need O(1) removal in the middle, you build the nodes yourself, as here.
#   - `collections.OrderedDict` is a dict with a doubly linked list through its entries, and its
#     `move_to_end(key)` is this lab's `move_to_front` on the other side.
# Follow-up questions: "can it be done with one sentinel?" (yes: a ring, where the sentinel is both ends).
#   "What does a removed node keep?" (here its links are cleared, so a stale node cannot lead back into the
#   chain, and Python can free it). "Singly linked with a tail pointer: which of the four end operations stays
#   O(1)?" (all but pop_back).
# <<< HIDE
