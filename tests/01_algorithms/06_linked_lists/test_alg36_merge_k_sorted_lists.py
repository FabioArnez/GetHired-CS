import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def nodes_of(head):
    out = []
    while head is not None:
        out.append(head)
        head = head.next
    return out


def check(value_lists):
    heads = [m.from_list(list(v)) for v in value_lists]
    original_ids = {id(n) for h in heads for n in nodes_of(h)}
    merged = m.merge_k_lists(heads)
    got = m.to_list(merged)
    want = sorted(x for v in value_lists for x in v)
    assert got == want, f"merge_k_lists({value_lists}) gives {got}, expected {want}"
    assert {id(n) for n in nodes_of(merged)} == original_ids, (
        f"merge_k_lists({value_lists}): the result must be made of the input nodes, spliced together "
        "(do not create new ListNode objects for the values)"
    )


def test_examples():
    lists = [m.from_list([1, 4, 5]), m.from_list([1, 3, 4]), m.from_list([2, 6])]
    assert m.to_list(m.merge_k_lists(lists)) == [1, 1, 2, 3, 4, 4, 5, 6]
    assert m.merge_k_lists([]) is None
    assert m.merge_k_lists([None, None]) is None
    assert m.to_list(m.merge_k_lists([None, m.from_list([0])])) == [0]


def test_single_list_and_single_nodes():
    check([[1, 2, 3]])
    check([[5]])
    check([[3], [1], [2]])


def test_equal_values_across_lists():
    # Equal values force the heap to compare the second tuple element: a (val, node) heap raises
    # TypeError here because ListNode objects cannot be compared.
    try:
        check([[1, 1, 2], [1, 2, 2], [1], [2, 2]])
        check([[0] * 5 for _ in range(6)])
    except TypeError as exc:
        raise AssertionError(
            f"TypeError ({exc}): when two heap entries have equal values Python compares the next tuple "
            "element; add a unique tie-breaker such as the list index: (val, i, node)"
        ) from exc


def test_empty_lists_mixed_in():
    check([[], [1, 3], [], [2], []])
    check([[], [], []])


def test_random_against_sorted():
    rng = random.Random(1)
    for _ in range(150):
        k = rng.randint(0, 8)
        lists = [sorted(rng.randint(-5, 5) for _ in range(rng.randint(0, 6))) for _ in range(k)]
        check(lists)


def test_many_lists_is_n_log_k():
    # 2000 lists of 25 nodes: merging one list after another re-walks the growing result (~5e7 node
    # visits, several seconds); a heap needs ~50 000 * log2(2000) comparisons.
    rng = random.Random(2)
    k, per_list = 2_000, 25
    value_lists = [sorted(rng.randint(0, 10**6) for _ in range(per_list)) for _ in range(k)]
    heads = [m.from_list(v) for v in value_lists]
    start = time.perf_counter()
    merged = m.merge_k_lists(heads)
    elapsed = time.perf_counter() - start
    got = m.to_list(merged)
    assert got == sorted(x for v in value_lists for x in v), f"wrong result for {k} lists of {per_list} nodes"
    assert elapsed < 1.0, f"took {elapsed:.2f} s for k = {k} lists, N = {k * per_list} nodes: expected O(N log k)"
