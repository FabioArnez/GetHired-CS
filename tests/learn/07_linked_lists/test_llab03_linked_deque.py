import random
import zlib
from collections import deque

import pytest

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)

only_python = pytest.mark.not_for("cpp", "rust", reason="the test looks at the Node objects, which stay inside a compiled answer")


class Handle:
    """Stands for a node of a compiled answer: its number, and the value that was pushed."""

    def __init__(self, number, val):
        self.number, self.val = number, val

    def __eq__(self, other):
        return isinstance(other, Handle) and self.number == other.number

    def __hash__(self):
        return hash(self.number)


class NumbersOnly:
    """The learner's deque in C++ or Rust, used like the one in Python.

    Its values are whole numbers. So a text or None stands for a number of its own, and is translated back in the
    answers. Its nodes stay inside: a push returns the number of the node, and `remove` and `move_to_front` receive it.
    A pop from an empty deque is out_of_range in C++ (which arrives as an IndexError) and None in Rust.
    """

    def __init__(self):
        self.deque = m.LinkedDeque()
        self.meaning = {}  # number -> what it stands for

    def number(self, x):
        if isinstance(x, int):
            return x
        n = zlib.crc32(repr(x).encode()) >> 1  # always the same, and it fits in 32 bits with a sign
        assert self.meaning.setdefault(n, x) == x, f"the test needs another number for {x!r}"
        return n

    def value(self, got):
        return self.meaning.get(got, got)

    def popped(self, got):
        if got is None:
            raise IndexError("pop from an empty deque")
        return self.value(got)

    def __len__(self):
        return len(self.deque)

    def to_list(self):
        return [self.value(x) for x in self.deque.to_list()]

    def push_back(self, x):
        return Handle(self.deque.push_back(self.number(x)), x)

    def push_front(self, x):
        return Handle(self.deque.push_front(self.number(x)), x)

    def pop_front(self):
        return self.popped(self.deque.pop_front())

    def pop_back(self):
        return self.popped(self.deque.pop_back())

    def remove(self, node):
        return self.value(self.deque.remove(node.number))

    def move_to_front(self, node):
        return self.deque.move_to_front(node.number)


def new_deque():
    return NumbersOnly() if langs.compiled() else m.LinkedDeque()


def walk(start, stop, link, limit):
    """Values of the nodes strictly between two sentinels, following `link` ('next' or 'prev').
    Stops with a note when the chain ends in None or goes on for longer than it can."""
    values, node = [], getattr(start, link)
    while node is not stop:
        if node is None:
            return values, f"following `{link}` ends in None after {len(values)} value(s)"
        if len(values) > limit:
            return values, f"following `{link}` does not arrive at the other sentinel"
        values.append(node.val)
        node = getattr(node, link)
    return values, ""


def check(d, want, after):
    """The deque holds exactly `want`, front to back, and every link of the chain agrees with that.
    (The links of a compiled answer cannot be seen: there the tests that empty a deque from the back check `prev`.)"""
    if not langs.compiled():
        check_links(d, want, after)
    got = d.to_list()
    assert got == want, f"after {after}: to_list() returned {got!r}, expected {want}"
    assert len(d) == len(want), f"after {after}: len is {len(d)}, expected {len(want)}"


def check_links(d, want, after):
    assert isinstance(d.head, m.Node) and isinstance(d.tail, m.Node), "self.head and self.tail must be Node objects"
    assert d.head is not d.tail, "self.head and self.tail must be two different sentinel nodes"
    forward, problem = walk(d.head, d.tail, "next", len(want) + 2)
    assert not problem, f"after {after}: from head, {problem} (values passed: {forward})"
    assert forward == want, f"after {after}: following `next` from head gives {forward}, expected {want}"
    backward, problem = walk(d.tail, d.head, "prev", len(want) + 2)
    assert not problem, f"after {after}: from tail, {problem} (values passed: {backward})"
    assert backward == want[::-1], (
        f"after {after}: following `prev` from tail gives {backward}, expected {want[::-1]}: a `prev` link is wrong"
    )


def filled(values):
    d = new_deque()
    nodes = [d.push_back(v) for v in values]
    return d, nodes


@pytest.fixture
def link_reads(monkeypatch):
    """Counts how often the `prev` and `next` links of nodes are read, to tell an O(1) method from a walk.
    Usage: reads = link_reads(lambda: d.pop_back()) -> the number of link reads the call made."""

    class CountingNode(m.Node):
        reads = 0

        @property
        def next(self):
            CountingNode.reads += 1
            return self._next

        @next.setter
        def next(self, node):
            self._next = node

        @property
        def prev(self):
            CountingNode.reads += 1
            return self._prev

        @prev.setter
        def prev(self, node):
            self._prev = node

    monkeypatch.setattr(m, "Node", CountingNode)

    def count(action):
        CountingNode.reads = 0
        action()
        return CountingNode.reads

    return count


FEW = 16  # link reads that an O(1) method may make; the reference needs at most 5


def check_from_the_back(d, want, after):
    """Empty the deque with pop_back, which follows the `prev` links only."""
    got = [d.pop_back() for _ in range(len(d))]
    assert got == want[::-1], f"after {after}: pop_back until the deque is empty gave {got}, expected {want[::-1]}: a `prev` link is wrong"
    check(d, [], f"{after}, and popping everything from the back")


# A compiled answer that walks along the chain is refused in the tests with a long deque, because it needs too much time.
LONG = 20_000 if langs.compiled() else 2_000


# ----------------------------------------------------------------------------- step 1


def test_step1_a_new_deque_is_empty():
    check(new_deque(), [], "creating it")


@only_python
def test_step1_an_empty_deque_is_two_linked_sentinels():
    d = m.LinkedDeque()
    assert len(d) == 0, f"len of a new deque is {len(d)}, expected 0"
    assert d.to_list() == [], f"to_list() of a new deque returned {d.to_list()!r}, expected []"
    assert d.head.next is d.tail, "in an empty deque head.next must be the tail sentinel"
    assert d.tail.prev is d.head, "in an empty deque tail.prev must be the head sentinel"


def test_step1_push_back_adds_at_the_end():
    d = new_deque()
    want = []
    for x in [4, 8, 1, 8]:
        d.push_back(x)
        want.append(x)
        check(d, want, f"push_back of {want}")


def test_step1_every_push_makes_another_node():
    d, nodes = filled([5, 5, 5, 5])
    assert len(set(nodes)) == 4, "four calls of push_back must make four different nodes, although the values are equal"
    assert [node.val for node in nodes] == [5, 5, 5, 5], f"the nodes hold {[node.val for node in nodes]}, expected four times 5"
    check(d, [5, 5, 5, 5], "push_back of 5 four times")


@only_python
def test_step1_push_back_returns_the_new_node():
    d = m.LinkedDeque()
    first = d.push_back("a")
    second = d.push_back("b")
    assert isinstance(first, m.Node), f"push_back must return the Node it created, but returned {first!r}"
    assert (first.val, second.val) == ("a", "b"), f"the returned nodes hold {first.val!r} and {second.val!r}, expected 'a' and 'b'"
    assert first.next is second and second.prev is first, "the two nodes returned by push_back('a'), push_back('b') must be neighbours"
    assert first.prev is d.head and second.next is d.tail, "the first node must follow head, and the last must be followed by tail"


def test_step1_none_is_a_value_like_any_other():
    d, _ = filled([None, 0, None, ""])
    check(d, [None, 0, None, ""], "push_back of None, 0, None, ''")


def test_step1_to_list_makes_a_new_list_each_time():
    d, _ = filled([1, 2, 3])
    values = d.to_list()
    values.append(99)
    check(d, [1, 2, 3], "changing the list that to_list() returned")


def test_step1_two_deques_are_separate():
    a, _ = filled([1, 2])
    b, _ = filled(["x"])
    check(a, [1, 2], "filling a second deque")
    check(b, ["x"], "filling a second deque")


@only_python
def test_step1_push_back_and_len_do_not_walk_the_chain(link_reads):
    d, _ = filled(range(500))
    reads = link_reads(lambda: d.push_back(500))
    assert reads <= FEW, f"push_back on a deque of 500 values read {reads} links; it must go straight to tail.prev"
    reads = link_reads(lambda: len(d))
    assert reads <= FEW, f"len on a deque of 501 values read {reads} links; keep a count instead of walking"
    assert len(d) == 501


def test_step1_push_back_on_a_long_deque():
    d, _ = filled(range(LONG))
    assert d.to_list() == list(range(LONG)), f"after {LONG} calls of push_back the values are wrong or in a wrong order"


def test_step1_len_of_a_long_deque():
    d, _ = filled(range(LONG))
    got = {len(d) for _ in range(LONG // 4)}
    assert got == {LONG}, f"len is {got} after {LONG} calls of push_back"


# ----------------------------------------------------------------------------- step 2


def test_step2_push_front_adds_at_the_front():
    d = new_deque()
    want = []
    for x in [4, 8, 1]:
        d.push_front(x)
        want.insert(0, x)
        check(d, want, f"push_front of {x}")


@only_python
def test_step2_push_front_returns_the_new_node():
    d = m.LinkedDeque()
    first = d.push_front("a")
    second = d.push_front("b")
    assert isinstance(second, m.Node), f"push_front must return the Node it created, but returned {second!r}"
    assert (first.val, second.val) == ("a", "b"), f"the returned nodes hold {first.val!r} and {second.val!r}"
    assert second.next is first and first.prev is second, "after push_front('a'), push_front('b') the node of 'b' stands before the node of 'a'"
    assert second.prev is d.head and first.next is d.tail, "the first node must follow head, and the last must be followed by tail"


def test_step2_pushes_at_both_ends():
    rng = random.Random(2)
    d, model = new_deque(), deque()
    for n in range(60):
        x = rng.randint(0, 99)
        if rng.random() < 0.5:
            d.push_front(x)
            model.appendleft(x)
        else:
            d.push_back(x)
            model.append(x)
        check(d, list(model), f"{n + 1} pushes at both ends")


# ----------------------------------------------------------------------------- step 3


def test_step3_pop_front_and_pop_back():
    d, _ = filled([4, 8, 1, 6])
    got = d.pop_front()
    assert got == 4, f"pop_front() on [4, 8, 1, 6] returned {got!r}, expected 4"
    check(d, [8, 1, 6], "pop_front() on [4, 8, 1, 6]")
    got = d.pop_back()
    assert got == 6, f"pop_back() on [8, 1, 6] returned {got!r}, expected 6"
    check(d, [8, 1], "pop_back() on [8, 1, 6]")


def test_step3_popping_the_last_value_leaves_an_empty_deque():
    for pop in ("pop_front", "pop_back"):
        d, _ = filled([7])
        got = getattr(d, pop)()
        assert got == 7, f"{pop}() on [7] returned {got!r}, expected 7"
        check(d, [], f"{pop}() on [7]")
        assert langs.compiled() or (d.head.next is d.tail and d.tail.prev is d.head), f"after {pop}() on [7] the two sentinels must point at each other again"
        d.push_front(1)
        d.push_back(2)
        check(d, [1, 2], f"{pop}() on [7], push_front(1), push_back(2)")


def test_step3_the_prev_links_lead_through_the_whole_chain():
    d, _ = filled([4, 8, 1, 6])
    check_from_the_back(d, [4, 8, 1, 6], "push_back of 4, 8, 1, 6")
    for x in (4, 8, 1):
        d.push_front(x)
    d.push_back(6)
    check_from_the_back(d, [1, 8, 4, 6], "push_front of 4, 8, 1 and push_back of 6")
    d, _ = filled([4, 8, 1, 6])
    d.pop_front()
    d.push_front(9)
    d.pop_back()
    check_from_the_back(d, [9, 8, 1], "pop_front, push_front(9) and pop_back on [4, 8, 1, 6]")


def test_step3_pop_on_an_empty_deque_raises_index_error():
    d = new_deque()
    with pytest.raises(IndexError):
        d.pop_front()
    with pytest.raises(IndexError):
        d.pop_back()
    check(d, [], "two refused pops on an empty deque")
    d.push_back(3)
    d.pop_back()
    with pytest.raises(IndexError):
        d.pop_front()
    check(d, [], "a refused pop on a deque that was emptied")


def test_step3_random_operations_against_a_deque():
    rng = random.Random(17)
    d, model, log = new_deque(), deque(), []
    for _ in range(500):
        op = rng.choice(["push_back", "push_front", "pop_back", "pop_front"])
        if op.startswith("push"):
            x = rng.randint(0, 99)
            log.append(f"{op}({x})")
            getattr(d, op)(x)
            model.append(x) if op == "push_back" else model.appendleft(x)
        elif model:
            log.append(f"{op}()")
            got = getattr(d, op)()
            want = model.pop() if op == "pop_back" else model.popleft()
            assert got == want, f"{op}() returned {got!r}, expected {want!r}; last operations: {log[-6:]}"
        else:
            with pytest.raises(IndexError):
                getattr(d, op)()
        check(d, list(model), f"the operations {log[-6:]}")


@only_python
def test_step3_pops_do_not_walk_the_chain(link_reads):
    d, _ = filled(range(500))
    reads = link_reads(lambda: d.pop_back())
    assert reads <= FEW, f"pop_back on a deque of 500 values read {reads} links; the last node is tail.prev, one step away"
    reads = link_reads(lambda: d.pop_front())
    assert reads <= FEW, f"pop_front on a deque of 499 values read {reads} links; the first node is head.next"
    assert len(d) == 498


def test_step3_a_long_queue():
    n = 20_000
    d = new_deque()
    for x in range(n):
        d.push_back(x)
    assert len(d) == n, f"len is {len(d)} after {n} push_back calls"
    wrong = [x for x in range(n) if d.pop_front() != x]
    assert not wrong, f"{n} values pushed at the back must leave at the front in the same order; {len(wrong)} did not"
    check(d, [], f"{n} push_back and {n} pop_front calls")


def test_step3_a_long_stack():
    d, _ = filled(range(LONG))
    wrong = [x for x in reversed(range(LONG)) if d.pop_back() != x]
    assert not wrong, f"{LONG} values pushed at the back must leave there in the opposite order; {len(wrong)} did not"
    check(d, [], f"{LONG} push_back and {LONG} pop_back calls")


# ----------------------------------------------------------------------------- step 4


@pytest.mark.parametrize("position", [0, 1, 2, 3])
def test_step4_remove_unlinks_the_given_node(position):
    values = ["a", "b", "c", "d"]
    d, nodes = filled(values)
    got = d.remove(nodes[position])
    assert got == values[position], f"remove of the node of {values[position]!r} returned {got!r}"
    want = values[:position] + values[position + 1 :]
    check(d, want, f"remove of the node of {values[position]!r} from {values}")


def test_step4_remove_the_only_node():
    d, nodes = filled([7])
    assert d.remove(nodes[0]) == 7, "remove of the only node must return its value, 7"
    check(d, [], "remove of the only node")
    assert langs.compiled() or (d.head.next is d.tail and d.tail.prev is d.head), "after removing the only node the two sentinels must point at each other"


def test_step4_remove_goes_by_the_node_not_by_the_value():
    d, nodes = filled([5, 5, 5, 5])
    d.remove(nodes[2])
    check(d, [5, 5, 5], "remove of the third of four nodes that all hold 5")
    assert langs.compiled() or (nodes[1].next is nodes[3] and nodes[3].prev is nodes[1]), (
        "four nodes hold the same value 5; remove(third node) must unlink exactly that node, "
        "so the second and the fourth node become neighbours"
    )


def test_step4_remove_among_equal_values():
    d, nodes = filled([5, 5, 6, 5])
    d.remove(nodes[3])
    check(d, [5, 5, 6], "remove of the last node of [5, 5, 6, 5]: not of the first node that holds a 5")
    d.remove(nodes[1])
    check(d, [5, 6], "then remove of the second node")


def test_step4_the_prev_links_after_a_removal():
    for position in range(4):
        d, nodes = filled([4, 8, 1, 6])
        d.remove(nodes[position])
        want = [4, 8, 1, 6][:position] + [4, 8, 1, 6][position + 1 :]
        check_from_the_back(d, want, f"remove of the node at position {position} of [4, 8, 1, 6]")


def test_step4_remove_works_on_nodes_from_both_pushes():
    d = new_deque()
    b = d.push_back("b")
    a = d.push_front("a")
    c = d.push_back("c")
    assert d.remove(a) == "a" and d.remove(c) == "c", "remove must return the value of the node it was given"
    check(d, ["b"], "push_back('b'), push_front('a'), push_back('c'), remove(a), remove(c)")
    assert d.pop_front() == "b" and b.val == "b"
    check(d, [], "removing and popping everything")


@only_python
def test_step4_remove_does_not_walk_the_chain(link_reads):
    d, nodes = filled(range(1000))
    for position in (500, 998, 1, 250):
        reads = link_reads(lambda: d.remove(nodes[position]))
        assert reads <= FEW, (
            f"remove(node) in a deque of about 1000 values read {reads} links. It must not search: "
            "the node's own `prev` and `next` are its two neighbours"
        )
    assert len(d) == 996, f"len is {len(d)} after removing 4 of 1000 nodes"


def test_step4_many_removals_in_a_long_deque():
    d, nodes = filled(range(LONG))
    gone = range(LONG // 2, LONG - 10)
    wrong = [i for i in gone if d.remove(nodes[i]) != i]
    assert not wrong, f"{len(wrong)} of {len(gone)} calls of remove returned a wrong value"
    want = [*range(LONG // 2), *range(LONG - 10, LONG)]
    assert d.to_list() == want, f"after removing {len(gone)} of {LONG} nodes one by one, the wrong values are left"


def test_step4_random_operations_against_a_list():
    rng = random.Random(29)
    d, model, log = new_deque(), [], []  # model: the nodes in the order the deque must have them
    for _ in range(500):
        op = rng.choice(["push_back", "push_front", "pop_back", "pop_front", "remove", "remove"])
        if op.startswith("push"):
            x = rng.randint(0, 9)
            log.append(f"{op}({x})")
            node = getattr(d, op)(x)
            model.append(node) if op == "push_back" else model.insert(0, node)
        elif op.startswith("pop") and model:
            log.append(f"{op}()")
            want = model.pop() if op == "pop_back" else model.pop(0)
            got = getattr(d, op)()
            assert got == want.val, f"{op}() returned {got!r}, expected {want.val!r}; last operations: {log[-6:]}"
        elif op == "remove" and model:
            i = rng.randrange(len(model))
            log.append(f"remove(node at position {i})")
            want = model.pop(i)
            got = d.remove(want)
            assert got == want.val, f"remove(node) returned {got!r}, expected {want.val!r}; last operations: {log[-6:]}"
        check(d, [node.val for node in model], f"the operations {log[-6:]}")


# ----------------------------------------------------------------------------- step 5


@pytest.mark.parametrize("position", [0, 1, 2, 3])
def test_step5_move_to_front(position):
    values = ["a", "b", "c", "d"]
    d, nodes = filled(values)
    result = d.move_to_front(nodes[position])
    assert result is None, f"move_to_front returned {result!r}, expected None"
    want = [values[position]] + values[:position] + values[position + 1 :]
    check(d, want, f"move_to_front of the node of {values[position]!r} in {values}")
    assert langs.compiled() or d.head.next is nodes[position], "move_to_front must move the node itself to the front, not make a new node"


def test_step5_the_prev_links_after_a_move():
    for position in range(4):
        values = [4, 8, 1, 6]
        d, nodes = filled(values)
        d.move_to_front(nodes[position])
        want = [values[position]] + values[:position] + values[position + 1 :]
        check_from_the_back(d, want, f"move_to_front of the node at position {position} of {values}")


def test_step5_move_the_only_node():
    d, nodes = filled([7])
    d.move_to_front(nodes[0])
    check(d, [7], "move_to_front of the only node")


def test_step5_a_moved_node_can_be_moved_and_removed_again():
    d, nodes = filled([1, 2, 3])
    d.move_to_front(nodes[2])
    d.move_to_front(nodes[1])
    d.move_to_front(nodes[2])
    check(d, [3, 2, 1], "moving the nodes of 3, 2 and 3 to the front of [1, 2, 3]")
    assert d.remove(nodes[2]) == 3
    assert d.pop_back() == 1
    check(d, [2], "then remove(node of 3) and pop_back()")


@only_python
def test_step5_move_to_front_does_not_walk_the_chain(link_reads):
    d, nodes = filled(range(1000))
    for position in (999, 500, 0, 3):
        reads = link_reads(lambda: d.move_to_front(nodes[position]))
        assert reads <= FEW, f"move_to_front(node) in a deque of 1000 values read {reads} links; it must not walk along the chain"
    assert len(d) == 1000, f"move_to_front must not change len, but len is {len(d)}"


def test_step5_many_moves_in_a_long_deque():
    d, nodes = filled(range(LONG))
    for node in nodes:  # each one stands behind all the nodes that were moved before it
        d.move_to_front(node)
    assert d.to_list() == list(reversed(range(LONG))), f"moving each of {LONG} nodes to the front, first to last, must turn the order round"
    assert len(d) == LONG, f"move_to_front must not change len, but len is {len(d)}"


def test_step5_random_operations_against_a_list():
    rng = random.Random(41)
    d, model, log = new_deque(), [], []
    for _ in range(600):
        op = rng.choice(["push_back", "push_front", "pop_back", "pop_front", "remove", "move", "move"])
        if op.startswith("push"):
            x = rng.randint(0, 9)
            log.append(f"{op}({x})")
            node = getattr(d, op)(x)
            model.append(node) if op == "push_back" else model.insert(0, node)
        elif op.startswith("pop") and model:
            log.append(f"{op}()")
            want = model.pop() if op == "pop_back" else model.pop(0)
            got = getattr(d, op)()
            assert got == want.val, f"{op}() returned {got!r}, expected {want.val!r}; last operations: {log[-6:]}"
        elif op == "remove" and model:
            i = rng.randrange(len(model))
            log.append(f"remove(node at position {i})")
            node = model.pop(i)
            assert d.remove(node) == node.val, f"remove(node) returned a wrong value; last operations: {log[-6:]}"
        elif op == "move" and model:
            i = rng.randrange(len(model))
            log.append(f"move_to_front(node at position {i})")
            node = model.pop(i)
            d.move_to_front(node)
            model.insert(0, node)
        check(d, [node.val for node in model], f"the operations {log[-6:]}")
