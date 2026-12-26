import random

import pytest

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)

# A compiled answer shows its list of parents to the tests, but the tests cannot write into it.
only_python = pytest.mark.not_for("cpp", "rust", reason="the test writes into self.parent, which only Python allows")
NEGATIVE = langs.current() != "rust"  # an item is a usize in Rust, so a negative one cannot even be passed


class Search:
    """The slow way, as a reference: keep every link and search afresh for every question."""

    def __init__(self, n):
        self.links = [[] for _ in range(n)]

    def reach(self, a):
        seen, todo = {a}, [a]
        while todo:
            for other in self.links[todo.pop()]:
                if other not in seen:
                    seen.add(other)
                    todo.append(other)
        return seen

    def connected(self, a, b):
        return b in self.reach(a)

    def union(self, a, b):
        joined = not self.connected(a, b)
        self.links[a].append(b)
        self.links[b].append(a)
        return joined

    def groups(self):
        out, seen = [], set()
        for x in range(len(self.links)):
            if x not in seen:
                group = self.reach(x)
                seen |= group
                out.append(sorted(group))
        return out

    def count(self):
        return len(self.groups())


def climb(parent, x):
    """(root, steps): follow `parent` from x until an item is its own parent."""
    start, steps = x, 0
    while parent[x] != x:
        x = parent[x]
        steps += 1
        assert steps <= len(parent), (
            f"following self.parent upwards from item {start} never arrives at a root: self.parent is {list(parent)}"
        )
    return x, steps


def check_forest(d, n, after):
    """`d.parent` is a list of n ints from 0 to n - 1, and every walk upwards ends at a root."""
    assert isinstance(d.parent, list), f"self.parent must be a list, but it is a {type(d.parent).__name__}"
    assert len(d.parent) == n, f"after {after}: self.parent has {len(d.parent)} cells, expected {n}"
    for x, p in enumerate(d.parent):
        assert isinstance(p, int) and 0 <= p < n, f"after {after}: self.parent[{x}] is {p!r}, which is not an item"
    for x in range(n):
        climb(d.parent, x)


class Watched(list):
    """A list that counts how often it is read: one for every cell read by index, all cells for a loop over it."""

    reads = 0

    def __getitem__(self, i):
        Watched.reads += 1
        return list.__getitem__(self, i)

    def __iter__(self):
        Watched.reads += len(self)
        return list.__iter__(self)


def parent_reads(d, action):
    """How many cells of `d.parent` the call `action()` reads."""
    d.parent = Watched(d.parent)
    Watched.reads = 0
    try:
        action()
        return Watched.reads
    finally:
        d.parent = list(d.parent)


def chain(n):
    """A forest of one tree as deep as it can be: n - 1 -> n - 2 -> ... -> 1 -> 0."""
    return [0] + list(range(n - 1))


# ----------------------------------------------------------------------------- step 1


def test_step1_every_item_starts_as_its_own_root():
    d = m.DisjointSets(5)
    assert d.parent == [0, 1, 2, 3, 4], f"after DisjointSets(5), self.parent is {d.parent!r}, expected [0, 1, 2, 3, 4]"
    for x in range(5):
        assert d.find(x) == x, f"in a new DisjointSets(5), find({x}) returned {d.find(x)!r}, expected {x}"
    assert d.count() == 5, f"count() of a new DisjointSets(5) is {d.count()!r}, expected 5"


def test_step1_no_items_at_all():
    d = m.DisjointSets(0)
    assert d.parent == [], f"after DisjointSets(0), self.parent is {d.parent!r}, expected []"
    assert d.count() == 0, f"count() of DisjointSets(0) is {d.count()!r}, expected 0"


@only_python
def test_step1_find_follows_the_parents_up_to_the_root():
    forest = [0, 0, 1, 2, 4, 4, 6]  # 3 -> 2 -> 1 -> 0, 5 -> 4, and 6 alone
    want = [0, 0, 0, 0, 4, 4, 6]
    for x in range(7):
        d = m.DisjointSets(7)
        d.parent = list(forest)
        got = d.find(x)
        assert got == want[x], f"with self.parent = {forest}, find({x}) returned {got!r}, expected {want[x]}"


def test_step1_find_refuses_an_item_that_does_not_exist():
    d = m.DisjointSets(4)
    assert d.find(3) == 3, "find(3) on a new DisjointSets(4) must return 3"
    for x in (4, 7, -1, -4) if NEGATIVE else (4, 7):
        with pytest.raises(IndexError):
            d.find(x)  # also for -1: parent[-1] is the last cell and raises nothing by itself
    with pytest.raises(IndexError):
        m.DisjointSets(0).find(0)


@only_python
def test_step1_two_structures_do_not_share_their_lists():
    d, e = m.DisjointSets(3), m.DisjointSets(3)
    d.parent[2] = 0
    assert e.parent == [0, 1, 2], f"changing one structure changed another one: its self.parent is {e.parent!r}"
    assert d.find(2) == 0 and e.find(2) == 2, "find must read the list of its own structure"


@only_python
def test_step1_count_is_a_number_that_is_kept():
    d = m.DisjointSets(2000)
    result = []
    used = parent_reads(d, lambda: result.append(d.count()))
    assert result == [2000], f"count() of a new DisjointSets(2000) is {result[0]!r}, expected 2000"
    assert used <= 5, f"count() read {used} cells of self.parent; keep the number of groups in a field, so that it is O(1)"


def test_step1_count_is_not_worked_out_again_for_every_call():
    n, calls = (1_000_000, 1500) if langs.compiled() else (20_000, 50)
    d = m.DisjointSets(n)
    for _ in range(calls):
        got = d.count()
        assert got == n, f"count() of a new DisjointSets({n}) is {got!r}, expected {n}"


# ----------------------------------------------------------------------------- step 2


def test_step2_union_example():
    d = m.DisjointSets(6)
    steps = [(0, 1, True), (3, 4, True), (1, 0, False), (1, 4, True), (0, 3, False), (4, 1, False)]
    for a, b, want in steps:
        got = d.union(a, b)
        assert got is want, f"union({a}, {b}) returned {got!r}, expected {want} (unions so far: {steps})"
    assert d.connected(0, 3) is True, "after union(0, 1), union(3, 4), union(1, 4): connected(0, 3) must be True"
    assert d.connected(1, 3) is True, "after union(0, 1), union(3, 4), union(1, 4): connected(1, 3) must be True"
    assert d.connected(0, 2) is False, "item 2 was never joined to anything: connected(0, 2) must be False"
    assert d.connected(2, 5) is False, "items 2 and 5 are both alone: connected(2, 5) must be False"
    assert d.count() == 3, f"count() is {d.count()!r}, expected 3: the groups are 0 1 3 4, 2 and 5"


def test_step2_an_item_is_connected_to_itself():
    d = m.DisjointSets(3)
    assert d.connected(1, 1) is True, "connected(1, 1) must be True"
    assert d.union(1, 1) is False, "union(1, 1) joins nothing and must return False"
    assert d.count() == 3, f"union(1, 1) must not change the count, but count() is {d.count()!r}"


def test_step2_two_structures_do_not_share_their_groups():
    d, e = m.DisjointSets(3), m.DisjointSets(3)
    d.union(0, 2)
    assert e.connected(0, 2) is False, "a union in one structure changed another one: connected(0, 2) must be False there"
    assert (d.count(), e.count()) == (2, 3), f"count() is {d.count()!r} and {e.count()!r}, expected 2 and 3"
    assert e.parent == [0, 1, 2], f"a union in one structure changed the parents of another one to {e.parent!r}"


def test_step2_a_union_that_joins_nothing_changes_nothing():
    d = m.DisjointSets(5)
    for a, b in [(0, 1), (1, 2), (3, 4)]:
        d.union(a, b)
    for a, b in [(0, 2), (2, 0), (4, 3), (1, 1), (0, 1)]:
        assert d.union(a, b) is False, f"{a} and {b} are in one group already: union({a}, {b}) must return False"
        assert d.count() == 2, f"after union({a}, {b}), which joined nothing, count() is {d.count()!r}, expected 2"
        check_forest(d, 5, f"union({a}, {b}) inside one group")
    assert d.connected(2, 3) is False, "the groups 0 1 2 and 3 4 were never joined: connected(2, 3) must be False"


def test_step2_union_links_two_roots_not_the_two_items():
    d = m.DisjointSets(6)
    d.union(0, 1)
    d.union(1, 2)  # 0, 1, 2 are one group
    d.union(3, 4)
    d.union(4, 5)  # 3, 4, 5 are one group
    members = {}
    for x in range(6):
        members.setdefault(climb(d.parent, x)[0], []).append(x)
    assert sorted(members.values()) == [[0, 1, 2], [3, 4, 5]], f"two groups of three expected, self.parent is {d.parent!r}"
    (r1, g1), (r2, g2) = sorted(members.items(), key=lambda pair: pair[1])
    a = next(x for x in g1 if x != r1)  # an item of the first group that is not its root
    b = next(x for x in g2 if x != r2)
    assert d.union(a, b) is True, f"union({a}, {b}) joins two groups and must return True"
    check_forest(d, 6, f"union({a}, {b})")
    tops = [x for x in range(6) if d.parent[x] == x]
    assert len(tops) == 1 and tops[0] in (r1, r2), (
        f"the roots were {r1} and {r2}. After union({a}, {b}) one of them must be under the other and nothing else "
        f"may be a root, but self.parent is {d.parent!r}"
    )
    for x in range(6):
        for y in range(6):
            assert d.connected(x, y) is True, (
                f"after union({a}, {b}) all six items are one group, but connected({x}, {y}) is False: "
                f"link the two ROOTS, not the items {a} and {b} (self.parent is {d.parent!r})"
            )
    assert d.count() == 1, f"count() is {d.count()!r}, expected 1"


def test_step2_union_and_connected_refuse_an_item_that_does_not_exist():
    d = m.DisjointSets(4)
    for a, b in [(0, 4), (4, 0), (-1, 2), (2, -5)] if NEGATIVE else [(0, 4), (4, 0)]:
        with pytest.raises(IndexError):
            d.union(a, b)
        with pytest.raises(IndexError):
            d.connected(a, b)
    assert d.count() == 4, f"a refused union must not change the count, but count() is {d.count()!r}"


def test_step2_random_unions_against_a_search():
    rng = random.Random(21)
    for n in (1, 2, 9, 30):
        d, model, log = m.DisjointSets(n), Search(n), []
        for _ in range(120):
            a, b = rng.randrange(n), rng.randrange(n)
            if rng.random() < 0.5:
                log.append(f"union({a}, {b})")
                got, want = d.union(a, b), model.union(a, b)
                assert got is want, f"n = {n}: union({a}, {b}) returned {got!r}, expected {want}; last calls: {log[-6:]}"
                check_forest(d, n, f"the calls {log[-6:]}")
            else:
                got, want = d.connected(a, b), model.connected(a, b)
                assert got is want, f"n = {n}: connected({a}, {b}) returned {got!r}, expected {want}; last calls: {log[-6:]}"
            assert d.count() == model.count(), (
                f"n = {n}: count() is {d.count()!r}, expected {model.count()}; last calls: {log[-6:]}"
            )


# ----------------------------------------------------------------------------- step 3


def test_step3_size_of_example():
    d = m.DisjointSets(6)
    assert [d.size_of(x) for x in range(6)] == [1] * 6, "in a new structure every group has one item"
    d.union(0, 1)
    d.union(3, 4)
    d.union(1, 4)
    assert d.parent == [0, 0, 2, 0, 3, 5], (
        f"after union(0, 1), union(3, 4), union(1, 4), self.parent is {d.parent!r}, expected [0, 0, 2, 0, 3, 5]: "
        "each of the three unions was a tie, so the root of b's group went under the root of a's group"
    )
    got = [d.size_of(x) for x in range(6)]
    assert got == [4, 4, 1, 4, 4, 1], (
        f"after union(0, 1), union(3, 4), union(1, 4), size_of of the items 0 to 5 is {got}, expected [4, 4, 1, 4, 4, 1]: "
        "every item of a group gives the size of the whole group"
    )
    with pytest.raises(IndexError):
        d.size_of(6)


def test_step3_the_root_of_the_smaller_group_goes_under_the_root_of_the_larger():
    d = m.DisjointSets(7)
    d.union(0, 1)
    d.union(0, 2)  # the group 0, 1, 2 with the root 0
    assert d.parent[:3] == [0, 0, 0], f"after union(0, 1), union(0, 2), self.parent starts with {d.parent[:3]}, expected [0, 0, 0]"
    d.union(3, 1)  # 3 is alone, and it is the FIRST argument: it must still go under 0
    assert d.parent[3] == 0 and d.parent[0] == 0, (
        f"union(3, 1): the group of 3 has 1 item and the group of 1 has 3, so the root 3 goes under the root 0, "
        f"but self.parent is {d.parent!r}"
    )
    d.union(4, 5)  # a tie: 5 under 4
    assert d.parent[5] == 4 and d.parent[4] == 4, f"union(4, 5) is a tie, so 5 goes under 4, but self.parent is {d.parent!r}"
    d.union(5, 2)  # roots 4 (2 items) and 0 (4 items)
    assert d.parent[4] == 0 and d.parent[0] == 0, (
        f"union(5, 2): the roots are 4 (2 items) and 0 (4 items), so 4 goes under 0, but self.parent is {d.parent!r}"
    )
    assert d.size_of(5) == 6 and d.size_of(6) == 1, f"size_of(5) is {d.size_of(5)!r} (expected 6), size_of(6) is {d.size_of(6)!r} (expected 1)"


def test_step3_a_union_that_joins_nothing_does_not_change_a_size():
    d = m.DisjointSets(4)
    d.union(0, 1)
    for _ in range(3):
        d.union(1, 0)
        d.union(0, 0)
    assert d.size_of(0) == 2 and d.size_of(1) == 2, (
        f"0 and 1 are a group of 2, also after more unions of the same two: size_of(0) is {d.size_of(0)!r}"
    )
    d.union(2, 3)
    d.union(2, 0)  # a tie of 2 and 2: the root of 0's group goes under the root of 2's group
    assert d.parent[0] == 2, (
        f"union(2, 0) joins two groups of 2 items, a tie, so the root 0 goes under the root 2, but self.parent is {d.parent!r}"
    )


def test_step3_random_unions_follow_the_rule():
    rng = random.Random(22)
    for n in (2, 8, 25, 60):
        d, model, log = m.DisjointSets(n), Search(n), []
        for _ in range(150):
            a, b = rng.randrange(n), rng.randrange(n)
            ra, rb = climb(d.parent, a)[0], climb(d.parent, b)[0]
            sa, sb = len(model.reach(a)), len(model.reach(b))
            log.append(f"union({a}, {b})")
            got, want = d.union(a, b), model.union(a, b)
            assert got is want, f"n = {n}: union({a}, {b}) returned {got!r}, expected {want}; last calls: {log[-6:]}"
            check_forest(d, n, f"the calls {log[-6:]}")
            if want:
                top, under = (ra, rb) if sa >= sb else (rb, ra)
                assert d.parent[under] == top and d.parent[top] == top, (
                    f"n = {n}: union({a}, {b}) joined the group of {a} (root {ra}, {sa} item(s)) and the group of {b} "
                    f"(root {rb}, {sb} item(s)). The root {under} must now be under the root {top}, but "
                    f"self.parent[{under}] is {d.parent[under]} and self.parent[{top}] is {d.parent[top]}"
                )
            x = rng.randrange(n)
            assert d.size_of(x) == len(model.reach(x)), (
                f"n = {n}: size_of({x}) is {d.size_of(x)!r}, expected {len(model.reach(x))}; last calls: {log[-6:]}"
            )


def unions_in_rounds(d, n):
    """Join the roots two by two, again and again: the order that makes the trees of union by size deepest."""
    roots = list(range(n))
    while len(roots) > 1:
        for i in range(0, len(roots) - 1, 2):
            d.union(roots[i], roots[i + 1])
        roots = [x for x in roots if d.parent[x] == x]


@pytest.mark.parametrize("order", ["upwards", "downwards", "backwards", "rounds", "random"])
def test_step3_the_trees_stay_shallow(order):
    n = 64
    d = m.DisjointSets(n)
    if order == "upwards":
        for i in range(n - 1):
            d.union(i, i + 1)
    elif order == "downwards":
        for i in range(n - 1):
            d.union(i + 1, i)
    elif order == "backwards":
        for i in range(n - 1, 0, -1):
            d.union(i - 1, i)
    elif order == "rounds":
        unions_in_rounds(d, n)
    else:
        rng = random.Random(23)
        for _ in range(90):
            d.union(rng.randrange(n), rng.randrange(n))
    check_forest(d, n, f"the unions in the order '{order}'")
    members = {}
    for x in range(n):
        members.setdefault(climb(d.parent, x)[0], []).append(x)
    for root, group in members.items():
        for x in group:
            steps = climb(d.parent, x)[1]
            assert 2**steps <= len(group), (
                f"unions in the order '{order}': item {x} is {steps} parent steps from its root {root}, in a group of "
                f"{len(group)} items. With union by size a group of {len(group)} items is never deeper than "
                f"{len(group).bit_length() - 1} step(s)"
            )


@only_python
def test_step3_find_is_short_in_a_large_structure():
    n = 4096  # 2 ** 12
    for order in ("upwards", "downwards", "rounds"):
        d = m.DisjointSets(n)
        if order == "upwards":
            for i in range(n - 1):
                d.union(i, i + 1)
        elif order == "downwards":
            for i in range(n - 1):
                d.union(i + 1, i)
        else:
            unions_in_rounds(d, n)
        assert d.count() == 1, f"after {n - 1} unions that each join two groups, count() is {d.count()!r}, expected 1"
        deepest = max(range(n), key=lambda x: climb(d.parent, x)[1])
        for x in (0, n - 1, n // 2, deepest):
            used = parent_reads(d, lambda: d.find(x))
            assert used <= 90, (
                f"{n} items joined in the order '{order}': find({x}) read self.parent {used} times. With union by size "
                f"no item is more than 12 steps from its root, so a few dozen reads are enough"
            )


def test_step3_many_questions_in_a_large_structure():
    # Unions in this order build one long chain when the root of b's group always goes under the root of a's group.
    n, calls = (30_000, 10_000) if langs.compiled() else (3000, 200)
    d = m.DisjointSets(n)
    for i in range(n - 1):
        d.union(i + 1, i)
    assert d.count() == 1, f"after {n - 1} unions that each join two groups, count() is {d.count()!r}, expected 1"
    for _ in range(calls):
        assert d.connected(0, 1) is True, f"all {n} items are one group, but connected(0, 1) is not True"


# ----------------------------------------------------------------------------- step 4


@only_python
def test_step4_find_hangs_the_whole_path_under_the_root():
    d = m.DisjointSets(8)
    d.parent = [0, 0, 1, 2, 3, 4, 6, 6]  # 5 -> 4 -> 3 -> 2 -> 1 -> 0, and 7 -> 6
    got = d.find(5)
    assert got == 0, f"with self.parent = [0, 0, 1, 2, 3, 4, 6, 6], find(5) returned {got!r}, expected 0"
    assert d.parent == [0, 0, 0, 0, 0, 0, 6, 6], (
        f"after find(5) on the chain 5 -> 4 -> 3 -> 2 -> 1 -> 0, self.parent is {d.parent!r}, expected "
        "[0, 0, 0, 0, 0, 0, 6, 6]: every item of the walked path points at the root"
    )


@only_python
def test_step4_only_the_walked_path_changes():
    d = m.DisjointSets(8)
    start = [0, 0, 1, 2, 1, 3, 3, 6]  # 3 -> 2 -> 1 -> 0; 4 hangs under 1; 5 and 6 under 3; 7 under 6
    d.parent = list(start)
    assert d.find(3) == 0, "with self.parent = [0, 0, 1, 2, 1, 3, 3, 6], find(3) must return 0"
    assert d.parent == [0, 0, 0, 0, 1, 3, 3, 6], (
        f"after find(3) on self.parent = {start}, self.parent is {d.parent!r}, expected [0, 0, 0, 0, 1, 3, 3, 6]: "
        "2 and 3 were on the path and now point at 0; 4, 5, 6 and 7 were not on it and keep their parents"
    )
    assert d.find(7) == 0, "find(7) must return 0"
    assert d.parent == [0, 0, 0, 0, 1, 3, 0, 0], (
        f"after find(7) as well, self.parent is {d.parent!r}, expected [0, 0, 0, 0, 1, 3, 0, 0]: the path was 7 -> 6 -> 3 -> 0"
    )


@only_python
def test_step4_find_on_a_root_and_on_a_child_of_a_root_changes_nothing():
    d = m.DisjointSets(5)
    d.parent = [0, 0, 0, 2, 4]
    for x, want in [(0, 0), (1, 0), (2, 0), (4, 4)]:
        assert d.find(x) == want, f"with self.parent = [0, 0, 0, 2, 4], find({x}) must return {want}"
        assert d.parent == [0, 0, 0, 2, 4], f"find({x}) changed self.parent to {d.parent!r}, but its path was already as short as it can be"


@only_python
def test_step4_a_long_chain_needs_no_recursion():
    n = 50_000
    d = m.DisjointSets(n)
    d.parent = chain(n)
    try:
        got = d.find(n - 1)
    except RecursionError:
        pytest.fail(
            f"find({n - 1}) on a chain of {n} items raised RecursionError: a find that calls itself goes one call deeper "
            "for every item of the path. Write it with loops"
        )
    assert got == 0, f"find({n - 1}) on the chain {n - 1} -> ... -> 1 -> 0 returned {got!r}, expected 0"
    assert d.parent == [0] * n, "after find on the deepest item of a chain, every item of the chain must point at the root 0"


@only_python
def test_step4_the_second_find_is_one_step():
    n = 3000
    d = m.DisjointSets(n)
    d.parent = chain(n)
    d.find(n - 1)
    for x in (n - 1, n // 2, 1):
        used = parent_reads(d, lambda: d.find(x))
        assert used <= 6, (
            f"a chain of {n} items, after find({n - 1}): find({x}) read self.parent {used} times, but the item now "
            "hangs directly under the root"
        )


def test_step4_compression_inside_trees_that_unions_built():
    n = 32
    d = m.DisjointSets(n)
    unions_in_rounds(d, n)  # only roots are named here, so no path has been compressed yet
    x = max(range(n), key=lambda y: climb(d.parent, y)[1])
    root, steps = climb(d.parent, x)
    assert steps == 5, f"32 items joined two by two in rounds: the deepest item should be 5 steps deep, but it is {steps}"
    path, y = [], x
    while d.parent[y] != y:
        path.append(y)
        y = d.parent[y]
    before = list(d.parent)
    assert d.find(x) == root, f"find({x}) returned something else than the root {root}"
    for y in range(n):
        want = root if y in path else before[y]
        assert d.parent[y] == want, (
            f"after find({x}), whose path was {path} -> {root}: self.parent[{y}] is {d.parent[y]}, expected {want}"
        )


def test_step4_random_operations_against_a_search():
    rng = random.Random(24)
    for n in (3, 12, 40):
        d, model, log = m.DisjointSets(n), Search(n), []
        for _ in range(200):
            a, b = rng.randrange(n), rng.randrange(n)
            roll = rng.random()
            if roll < 0.45:
                log.append(f"union({a}, {b})")
                got, want = d.union(a, b), model.union(a, b)
                assert got is want, f"n = {n}: union({a}, {b}) returned {got!r}, expected {want}; last calls: {log[-6:]}"
            elif roll < 0.75:
                log.append(f"find({a})")
                root = climb(d.parent, a)[0]
                got = d.find(a)
                assert got == root, f"n = {n}: find({a}) returned {got!r}, but following self.parent led to {root}; last calls: {log[-6:]}"
                assert d.parent[a] == root, f"n = {n}: after find({a}), self.parent[{a}] is {d.parent[a]}, expected the root {root}"
            else:
                got, want = d.connected(a, b), model.connected(a, b)
                assert got is want, f"n = {n}: connected({a}, {b}) returned {got!r}, expected {want}; last calls: {log[-6:]}"
            check_forest(d, n, f"the calls {log[-6:]}")
            assert d.count() == model.count(), f"n = {n}: count() is {d.count()!r}, expected {model.count()}; last calls: {log[-6:]}"
            x = rng.randrange(n)
            assert d.size_of(x) == len(model.reach(x)), f"n = {n}: size_of({x}) is {d.size_of(x)!r}, expected {len(model.reach(x))}"


# ----------------------------------------------------------------------------- step 5


def test_step5_groups_example():
    d = m.DisjointSets(6)
    assert d.groups() == [[0], [1], [2], [3], [4], [5]], f"groups() of a new DisjointSets(6) is {d.groups()!r}"
    d.union(0, 1)
    d.union(3, 4)
    d.union(1, 4)
    got = d.groups()
    assert got == [[0, 1, 3, 4], [2], [5]], (
        f"after union(0, 1), union(3, 4), union(1, 4), groups() is {got!r}, expected [[0, 1, 3, 4], [2], [5]]"
    )


def test_step5_groups_are_ordered_by_their_smallest_item_not_by_their_root():
    d = m.DisjointSets(7)
    d.union(6, 5)
    d.union(6, 1)  # the root is 6, the smallest item is 1
    d.union(4, 0)  # the root is 4, the smallest item is 0
    got = d.groups()
    assert got == [[0, 4], [1, 5, 6], [2], [3]], (
        f"after union(6, 5), union(6, 1), union(4, 0), groups() is {got!r}, expected [[0, 4], [1, 5, 6], [2], [3]] "
        f"(self.parent is {d.parent!r})"
    )


def test_step5_groups_of_nothing_and_new_lists_every_time():
    assert m.DisjointSets(0).groups() == [], "groups() of DisjointSets(0) must be []"
    d = m.DisjointSets(3)
    d.union(0, 2)
    first = d.groups()
    first[0].append(99)
    first.append("x")
    assert d.groups() == [[0, 2], [1]], f"changing the list that groups() returned changed the structure: groups() is now {d.groups()!r}"
    assert d.count() == 2 and d.connected(0, 2), "groups() must not change the groups"


def test_step5_random_unions_against_a_search():
    rng = random.Random(25)
    for n in (1, 5, 18, 45):
        d, model = m.DisjointSets(n), Search(n)
        done = []
        for _ in range(n + 5):
            a, b = rng.randrange(n), rng.randrange(n)
            d.union(a, b)
            model.union(a, b)
            done.append((a, b))
            got, want = d.groups(), model.groups()
            assert got == want, f"n = {n}, after the unions {done}: groups() is {got!r}, expected {want}"
            assert len(got) == d.count(), f"groups() has {len(got)} groups but count() is {d.count()}"


@only_python
def test_step5_groups_is_one_pass_over_the_items():
    n = 1000
    d = m.DisjointSets(n)
    for i in range(0, n - 1, 2):
        d.union(i, i + 1)  # 500 groups of two
    result = []
    used = parent_reads(d, lambda: result.append(d.groups()))
    assert result[0] == [[i, i + 1] for i in range(0, n, 2)], "500 pairs expected: [[0, 1], [2, 3], ...]"
    assert used <= 12 * n, (
        f"groups() on {n} items in 500 groups read self.parent {used} times, {used // n} per item. One find per item is "
        "enough; do not search the whole list once per group"
    )


def test_step5_groups_of_a_large_structure():
    n = 20_000 if langs.compiled() else 2000
    d = m.DisjointSets(n)
    for i in range(0, 1000, 2):
        d.union(i, i + 1)
    got = d.groups()
    want = [[i, i + 1] for i in range(0, 1000, 2)] + [[i] for i in range(1000, n)]
    assert got == want, f"{n} items, the first 1000 of them in pairs: expected {len(want)} groups, got {len(got)}"
