import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def dense_dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def random_sparse(rng, n, density):
    return [rng.randint(-100, 100) if rng.random() < density else 0 for _ in range(n)]


def test_examples():
    a = m.SparseVector([0, 2, 0, 0, 5])
    b = m.SparseVector([1, 3, 0, 0, 4])
    assert a.nz == {1: 2, 4: 5}, f"a.nz = {a.nz}, expected {{1: 2, 4: 5}}"
    assert a.dot(b) == 26
    assert b.dot(a) == 26
    assert m.SparseVector([0, 0]).dot(m.SparseVector([5, 0])) == 0


def test_nz_holds_exactly_the_non_zeros():
    nums = [0, -3, 0, 0, 7, 0, 1, 0]
    v = m.SparseVector(nums)
    assert v.nz == {1: -3, 4: 7, 6: 1}, f"SparseVector({nums}).nz = {v.nz}, expected {{1: -3, 4: 7, 6: 1}}"
    assert m.SparseVector([0, 0, 0]).nz == {}, "an all-zero vector has no non-zeros to store"


def test_all_zero_and_negative_values():
    z = m.SparseVector([0] * 10)
    v = m.SparseVector([-1, 0, 2, 0, 0, 0, 0, 0, 0, -4])
    assert z.dot(v) == 0 and v.dot(z) == 0
    assert v.dot(v) == 1 + 4 + 16, "a vector dotted with itself is its squared norm"


def test_random_against_dense_dot():
    rng = random.Random(33)
    for _ in range(200):
        n = rng.randint(1, 60)
        a = random_sparse(rng, n, rng.choice([0.05, 0.3, 0.8]))
        b = random_sparse(rng, n, rng.choice([0.05, 0.3, 0.8]))
        va, vb = m.SparseVector(a), m.SparseVector(b)
        want = dense_dot(a, b)
        assert va.dot(vb) == want, f"dot of\n  {a}\n  {b}\nis {va.dot(vb)}, expected {want}"
        assert vb.dot(va) == want, "dot must be symmetric: b.dot(a) == a.dot(b)"


def test_stores_only_the_non_zeros():
    n = 200_000
    nums = [0] * n
    nums[5], nums[70_000], nums[n - 1] = 3, -2, 9
    v = m.SparseVector(nums)
    assert v.nz == {5: 3, 70_000: -2, n - 1: 9}
    for name, value in vars(v).items():
        if hasattr(value, "__len__"):
            assert len(value) <= 3, (
                f"attribute {name!r} has {len(value)} items: store only the non-zeros, not the dense list"
            )


def test_dot_iterates_over_the_sparser_vector():
    n = 100_000
    rng = random.Random(34)
    dense_nums = [rng.randint(1, 5) for _ in range(n)]  # every entry non-zero
    sparse_nums = [0] * n
    sparse_nums[10], sparse_nums[50_000], sparse_nums[99_999] = 2, -1, 3
    dense, sparse = m.SparseVector(dense_nums), m.SparseVector(sparse_nums)
    want = dense_dot(dense_nums, sparse_nums)
    start = time.perf_counter()
    for _ in range(500):
        assert dense.dot(sparse) == want
        assert sparse.dot(dense) == want
    elapsed = time.perf_counter() - start
    assert elapsed < 1.0, (
        f"1000 dot products took {elapsed:.1f} s. With 3 non-zeros on one side each should cost O(3): "
        "loop over the smaller dict and look indices up in the larger one."
    )
