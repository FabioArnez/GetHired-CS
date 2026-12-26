import random

import pytest

from gymlib.loader import load_for

m = load_for(__file__)
Matrix = m.Matrix


def ref_matmul(a, b):
    n, k, p = len(a), len(b), len(b[0])
    out = [[0] * p for _ in range(n)]
    for i in range(n):
        for j in range(p):
            for t in range(k):
                out[i][j] += a[i][t] * b[t][j]
    return out


def rand_rows(rng, n, k):
    return [[rng.randint(-5, 5) for _ in range(k)] for _ in range(n)]


def test_examples():
    A = Matrix([[1, 2], [3, 4]])
    assert A.shape == (2, 2), f"shape must be a property returning a tuple, got {A.shape!r}"
    assert repr(A) == "Matrix([[1, 2], [3, 4]])", f"got {repr(A)}"
    assert A + A == Matrix([[2, 4], [6, 8]])
    assert A @ Matrix([[5], [6]]) == Matrix([[17], [39]])
    assert Matrix([[1, 2, 3]]).transpose() == Matrix([[1], [2], [3]])
    assert Matrix.identity(2) == Matrix([[1, 0], [0, 1]])


def test_validation():
    for bad in ([], [[]], [[1, 2], [3]], [[1], [2, 3]]):
        with pytest.raises(ValueError):
            Matrix(bad)


def test_stores_a_copy():
    data = [[1, 2], [3, 4]]
    A = Matrix(data)
    data[0][0] = 99
    data.append([5, 6])
    assert A.rows == [[1, 2], [3, 4]], f"changing the input lists changed the matrix: {A.rows} (copy each row)"
    assert A.shape == (2, 2)


def test_shape_non_square():
    assert Matrix([[1, 2, 3]]).shape == (1, 3)
    assert Matrix([[1], [2], [3], [4]]).shape == (4, 1)


def test_repr_round_trip():
    A = Matrix([[1.5, -2], [0, 7]])
    assert repr(A) == "Matrix([[1.5, -2], [0, 7]])", f"got {repr(A)}"
    assert eval(repr(A), {"Matrix": Matrix}) == A


def test_equality():
    assert Matrix([[1, 2]]) == Matrix([[1, 2]])
    assert Matrix([[1, 2]]) != Matrix([[1, 3]])
    assert Matrix([[1, 2]]) != Matrix([[1], [2]]), "different shapes are never equal"
    assert (Matrix([[1]]) == [[1]]) is False, "comparing with a non-Matrix should give False (return NotImplemented)"
    assert Matrix([[1]]) != "x"


def test_add_errors_and_purity():
    A, B = Matrix([[1, 2]]), Matrix([[10, 20]])
    C = A + B
    assert C == Matrix([[11, 22]])
    assert A == Matrix([[1, 2]]) and B == Matrix([[10, 20]]), "+ must not modify its operands"
    with pytest.raises(ValueError):
        A + Matrix([[1], [2]])
    with pytest.raises(TypeError):
        A + 1  # __add__ should return NotImplemented, which makes Python raise TypeError


def test_matmul_errors():
    with pytest.raises(ValueError):
        Matrix([[1, 2]]) @ Matrix([[1, 2]])  # (1, 2) @ (1, 2): inner dims 2 != 1
    with pytest.raises(TypeError):
        Matrix([[1]]) @ 3


def test_identity():
    for n in (1, 3, 5):
        eye = Matrix.identity(n)
        assert isinstance(eye, Matrix)
        assert eye.shape == (n, n)
        assert eye.rows == [[int(i == j) for j in range(n)] for i in range(n)]


def test_random_against_reference():
    rng = random.Random(1)
    for _ in range(100):
        n, k, p = rng.randint(1, 5), rng.randint(1, 5), rng.randint(1, 5)
        a, b, c = rand_rows(rng, n, k), rand_rows(rng, k, p), rand_rows(rng, n, k)
        A, B, C = Matrix(a), Matrix(b), Matrix(c)
        got = A @ B
        assert got.shape == (n, p), f"({n}, {k}) @ ({k}, {p}) must have shape ({n}, {p}), got {got.shape}"
        assert got.rows == ref_matmul(a, b), f"{A} @ {B} = {got}, expected {ref_matmul(a, b)}"
        assert (A + C).rows == [[x + y for x, y in zip(r, s)] for r, s in zip(a, c)]
        assert A.transpose().rows == [[a[i][j] for i in range(n)] for j in range(k)]
        assert (A @ B).transpose() == B.transpose() @ A.transpose(), "(AB)^T must equal B^T A^T"
        assert A @ Matrix.identity(k) == A and Matrix.identity(n) @ A == A
        assert A.rows == a and B.rows == b, "operations must not modify their operands"
