import numpy as np
import pytest

from gymlib.loader import load_for

m = load_for(__file__)

# References, saved before the fixture below switches np.linalg.inv / solve / det off.
REF_INV, REF_SOLVE, REF_DET = np.linalg.inv, np.linalg.solve, np.linalg.det


@pytest.fixture(autouse=True)
def no_linalg_shortcuts(monkeypatch):
    """The exercise is to write the elimination yourself: np.linalg.inv, solve, det, ... are switched off."""

    def forbidden(name):
        def f(*args, **kwargs):
            raise AssertionError(f"np.linalg.{name} is not allowed in this exercise: write the elimination yourself")

        return f

    for name in ("inv", "solve", "det", "slogdet", "pinv", "lstsq", "tensorinv", "tensorsolve"):
        monkeypatch.setattr(np.linalg, name, forbidden(name))


def random_matrix(rng, n, max_cond=1e3):
    """A dense Gaussian matrix (so pivoting really happens) with a moderate condition number."""
    while True:
        A = rng.normal(size=(n, n))
        if np.linalg.cond(A) < max_cond:
            return A


def hilbert(n):
    i = np.arange(n)
    return 1.0 / (i[:, None] + i[None, :] + 1.0)


# Matrices that need a row swap: a zero or a tiny leading pivot.
NEEDS_PIVOTING = [
    np.array([[0.0, 1.0], [1.0, 0.0]]),
    np.array([[1e-20, 1.0], [1.0, 1.0]]),
    np.array([[1e-20, 1.0], [-1.0, 1.0]]),  # largest |entry|, not largest entry
    np.array([[0.0, 0.0, 1.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]]),
    np.array([[1e-18, 2.0, 1.0], [1.0, 1.0, 1.0], [2.0, 1.0, 3.0]]),
    np.array([[0.0, 2.0, 1.0, 0.0], [1.0, 0.0, 0.0, 3.0], [0.0, 0.0, 4.0, 1.0], [2.0, 1.0, 0.0, 0.0]]),
]


def _rank3_6x6():
    rng = np.random.default_rng(0)
    return rng.normal(size=(6, 3)) @ rng.normal(size=(3, 6))


# Singular matrices: exactly, or up to rounding (the last pivot is ~1e-16, not 0).
SINGULAR = {
    "zeros": np.zeros((3, 3)),
    "[[1, 2], [2, 4]]": np.array([[1.0, 2.0], [2.0, 4.0]]),
    "[[1, 2, 3], [4, 5, 6], [7, 8, 9]]": np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]]),
    "1e20 * [[1, 2, 3], [4, 5, 6], [7, 8, 9]]": 1e20 * np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]]),
    "row 2 = row 0 + row 1": np.array([[2.0, 1, 3, 0], [1, 4, 1, 2], [3, 5, 4, 2], [0, 1, 1, 1]]),
    "rank-3 6x6 product": _rank3_6x6(),
}


# ---------------------------------------------------------------- docstring examples


def test_docstring_examples():
    got = m.invert(np.array([[2, 1], [1, 1]]))
    np.testing.assert_allclose(got, [[1.0, -1.0], [-1.0, 2.0]], atol=1e-15, err_msg="invert([[2, 1], [1, 1]])")
    got = m.invert(np.array([[0.0, 1.0], [1.0, 0.0]]))
    np.testing.assert_allclose(got, [[0.0, 1.0], [1.0, 0.0]], err_msg="invert([[0, 1], [1, 0]]): swap rows first")
    got = m.invert(np.array([[1e-20, 1.0], [1.0, 1.0]]))
    np.testing.assert_allclose(
        got, [[-1.0, 1.0], [1.0, -1e-20]], rtol=1e-12, err_msg="invert([[1e-20, 1], [1, 1]]): pivot on the largest entry"
    )
    with pytest.raises(m.SingularMatrixError):
        m.invert(np.array([[1.0, 2.0], [2.0, 4.0]]))

    P, L, U = m.lu(np.array([[1.0, 2.0], [3.0, 4.0]]))
    np.testing.assert_allclose(P, [[0, 1], [1, 0]], err_msg="lu([[1, 2], [3, 4]]): P")
    np.testing.assert_allclose(L, [[1, 0], [1 / 3, 1]], rtol=1e-15, err_msg="lu([[1, 2], [3, 4]]): L")
    np.testing.assert_allclose(U, [[3, 4], [0, 2 / 3]], rtol=1e-15, atol=1e-15, err_msg="lu([[1, 2], [3, 4]]): U")

    got = m.solve(np.array([[2.0, 1.0], [1.0, 3.0]]), np.array([3.0, 5.0]))
    np.testing.assert_allclose(got, [0.8, 1.4], rtol=1e-14, err_msg="solve([[2, 1], [1, 3]], [3, 5])")

    assert m.det(np.array([[0.0, 1.0], [1.0, 0.0]])) == pytest.approx(-1.0), "det([[0, 1], [1, 0]]) should be -1"
    assert m.det(np.array([[1.0, 2.0], [2.0, 4.0]])) == 0.0, "det of a singular matrix should be 0.0"


# ---------------------------------------------------------------- invert


def test_invert_matches_numpy_on_random_matrices():
    rng = np.random.default_rng(1)
    for n in (1, 2, 3, 4, 5, 8, 12):
        for _ in range(3):
            A = random_matrix(rng, n)
            A_before = A.copy()
            got = m.invert(A)
            assert got.shape == (n, n), f"invert of an ({n}, {n}) matrix returned shape {got.shape}"
            np.testing.assert_allclose(got, REF_INV(A_before), rtol=1e-9, atol=1e-11, err_msg=f"invert, n={n}")
            np.testing.assert_allclose(A @ got, np.eye(n), atol=1e-10, err_msg=f"A @ invert(A) != I, n={n}")
            np.testing.assert_array_equal(A, A_before, err_msg="invert must not modify its input")


def test_invert_larger_matrix():
    A = random_matrix(np.random.default_rng(2), 40, max_cond=1e4)
    np.testing.assert_allclose(A @ m.invert(A), np.eye(40), atol=1e-9)


@pytest.mark.parametrize("i", range(len(NEEDS_PIVOTING)))
def test_invert_needs_pivoting(i):
    A = NEEDS_PIVOTING[i]
    got = m.invert(A)
    assert np.all(np.isfinite(got)), f"invert({A.tolist()}) has inf/nan: {got}. Did you swap rows before dividing?"
    np.testing.assert_allclose(
        got, REF_INV(A), rtol=1e-12, atol=1e-14,
        err_msg=f"invert({A.tolist()}): choose the LARGEST |entry| in the column as pivot, not just a non-zero one",
    )


def test_invert_integer_input():
    A = np.array([[4, 7, 2], [3, 6, 1], [2, 5, 3]])  # det = 9
    np.testing.assert_allclose(m.invert(A), REF_INV(A.astype(float)), rtol=1e-12, atol=1e-14)
    np.testing.assert_allclose(m.invert([[2, 0], [0, 4]]), [[0.5, 0.0], [0.0, 0.25]])


@pytest.mark.parametrize("name", list(SINGULAR))
def test_singular_matrices_raise(name):
    A = SINGULAR[name]
    for fn in (m.invert, m.lu):
        with pytest.raises(m.SingularMatrixError):
            fn(A)
            pytest.fail(
                f"{fn.__name__}({name}) did not raise SingularMatrixError. A pivot is zero when its |value| <= "
                f"pivot_tolerance(A) = {m.pivot_tolerance(A):.3g}; rounding leaves ~1e-16 instead of an exact 0."
            )
    with pytest.raises(m.SingularMatrixError):
        m.solve(A, np.ones(A.shape[0]))


def test_tolerance_is_relative_to_scale():
    rng = np.random.default_rng(3)
    A = random_matrix(rng, 4)
    tiny = 1e-20 * A  # perfectly conditioned, just small numbers
    np.testing.assert_allclose(
        m.invert(tiny), 1e20 * REF_INV(A), rtol=1e-9,
        err_msg="1e-20 * A is invertible: compare pivots with pivot_tolerance(A), not an absolute threshold",
    )
    D = np.diag([1.0, 1e-13])  # badly conditioned (1e13) but not singular: 1e-13 >> 2 * eps
    np.testing.assert_allclose(m.invert(D), np.diag([1.0, 1e13]), rtol=1e-12)
    P, L, U = m.lu(tiny)
    np.testing.assert_allclose(P @ tiny, L @ U, rtol=1e-12, atol=1e-32)


# ---------------------------------------------------------------- lu


def check_lu(A, P, L, U, where):
    n = A.shape[0]
    P, L, U = (np.asarray(X, dtype=float) for X in (P, L, U))
    for name, X in (("P", P), ("L", L), ("U", U)):
        assert X.shape == (n, n), f"{where}: {name} has shape {X.shape}, expected {(n, n)}"
    assert np.all((P == 0) | (P == 1)), f"{where}: P must contain only 0s and 1s, got\n{P}"
    assert np.all(P.sum(axis=0) == 1) and np.all(P.sum(axis=1) == 1), f"{where}: P is not a permutation matrix\n{P}"
    np.testing.assert_allclose(np.diag(L), 1.0, err_msg=f"{where}: L must have ones on its diagonal")
    assert np.all(np.triu(L, 1) == 0), f"{where}: L must be lower triangular\n{L}"
    scale = np.abs(A).max()
    np.testing.assert_allclose(np.tril(U, -1), 0.0, atol=1e-13 * scale, err_msg=f"{where}: U must be upper triangular")
    assert np.abs(L).max() <= 1 + 1e-12, (
        f"{where}: max |L_ij| = {np.abs(L).max():.3g} > 1. With partial pivoting every multiplier is <= 1 "
        "in absolute value: pick the LARGEST |entry| at or below the diagonal as pivot."
    )
    np.testing.assert_allclose(P @ A, L @ U, atol=1e-12 * scale, err_msg=f"{where}: P @ A != L @ U")


def test_lu_factors_random():
    rng = np.random.default_rng(4)
    for n in (1, 2, 3, 5, 7, 10):
        for _ in range(3):
            A = random_matrix(rng, n)
            A_before = A.copy()
            P, L, U = m.lu(A)
            np.testing.assert_array_equal(A, A_before, err_msg="lu must not modify its input (copy before editing)")
            check_lu(A, P, L, U, f"lu of a random {n}x{n} matrix")


@pytest.mark.parametrize("i", range(len(NEEDS_PIVOTING)))
def test_lu_needs_pivoting(i):
    A = NEEDS_PIVOTING[i]
    P, L, U = m.lu(A)
    check_lu(A, P, L, U, f"lu({A.tolist()})")


def test_lu_integer_input():
    A = np.array([[1, 2, 0], [3, 1, 4], [5, 2, 1]])
    P, L, U = m.lu(A)
    check_lu(A.astype(float), P, L, U, f"lu({A.tolist()}) (integer input: convert to float64)")


# ---------------------------------------------------------------- solve


def test_solve_matches_numpy():
    rng = np.random.default_rng(5)
    for n in (1, 2, 3, 6, 10):
        A = random_matrix(rng, n)
        b = rng.normal(size=n)
        B = rng.normal(size=(n, 3))
        A0, b0, B0 = A.copy(), b.copy(), B.copy()
        x = m.solve(A, b)
        assert x.shape == (n,), f"solve with b of shape ({n},) returned shape {x.shape}"
        np.testing.assert_allclose(x, REF_SOLVE(A0, b0), rtol=1e-9, atol=1e-11, err_msg=f"solve, n={n}, b (n,)")
        X = m.solve(A, B)
        assert X.shape == (n, 3), f"solve with b of shape ({n}, 3) returned shape {X.shape}"
        np.testing.assert_allclose(X, REF_SOLVE(A0, B0), rtol=1e-9, atol=1e-11, err_msg=f"solve, n={n}, b (n, 3)")
        np.testing.assert_array_equal(A, A0, err_msg="solve must not modify A")
        np.testing.assert_array_equal(b, b0, err_msg="solve must not modify b")
        np.testing.assert_array_equal(B, B0, err_msg="solve must not modify b")


@pytest.mark.parametrize("i", range(len(NEEDS_PIVOTING)))
def test_solve_needs_pivoting(i):
    A = NEEDS_PIVOTING[i]
    b = np.arange(1.0, A.shape[0] + 1)
    np.testing.assert_allclose(
        m.solve(A, b), REF_SOLVE(A, b), rtol=1e-12, atol=1e-14,
        err_msg=f"solve({A.tolist()}, {b.tolist()}): did you apply the permutation to b (P @ b)?",
    )


def test_solve_does_not_form_the_inverse(monkeypatch):
    def no_invert(A):
        raise AssertionError("solve must not call invert: factorize with lu, then substitute")

    monkeypatch.setattr(m, "invert", no_invert)
    A = np.array([[4.0, 1.0, 2.0], [1.0, 5.0, 3.0], [2.0, 3.0, 6.0]])
    b = np.array([1.0, 2.0, 3.0])
    np.testing.assert_allclose(m.solve(A, b), REF_SOLVE(A, b), rtol=1e-12)


def test_solve_is_backward_stable_on_an_ill_conditioned_matrix():
    # cond(H_8) ~ 1.5e10. LU + substitution leaves a residual ~1e-16 (backward stable);
    # invert(A) @ b leaves ~1e-8. The forward error of x is large either way (that is conditioning).
    H = hilbert(8)
    b = H @ np.ones(8)
    x = m.solve(H, b)
    rel_residual = np.linalg.norm(H @ x - b) / (np.linalg.norm(H, 2) * np.linalg.norm(x))
    assert rel_residual < 1e-13, (
        f"relative residual |Hx - b| / (|H| |x|) = {rel_residual:.2e} on the 8x8 Hilbert matrix; LU with partial "
        "pivoting and triangular solves gives ~1e-16. Are you multiplying by an inverse?"
    )


# ---------------------------------------------------------------- det


def test_det_matches_numpy_random():
    rng = np.random.default_rng(6)
    for n in (1, 2, 3, 4, 5, 7):
        for _ in range(4):
            A = random_matrix(rng, n)
            got = m.det(A)
            want = REF_DET(A)
            assert np.isscalar(got) or np.ndim(got) == 0, f"det must return a scalar, got {got!r}"
            assert float(got) == pytest.approx(want, rel=1e-9), f"det of a random {n}x{n} matrix: got {got}, expected {want}"


def test_det_sign_of_permutations():
    cases = {
        "one swap": ([1, 0, 2], -1.0),
        "3-cycle (two swaps)": ([1, 2, 0], 1.0),
        "4-cycle (three swaps)": ([1, 2, 3, 0], -1.0),
        "two disjoint swaps": ([1, 0, 3, 2], 1.0),
        "identity": ([0, 1, 2, 3], 1.0),
    }
    for name, (perm, want) in cases.items():
        A = np.eye(len(perm))[perm]
        got = m.det(A)
        assert float(got) == pytest.approx(want), (
            f"det of the permutation matrix {name} {perm} = {got}, expected {want}: the sign is "
            "(-1)^(number of row swaps), not (-1)^(number of rows that moved)"
        )
    A = np.array([[0.0, 2.0, 1.0], [3.0, 0.0, 1.0], [1.0, 1.0, 0.0]])
    assert float(m.det(A)) == pytest.approx(REF_DET(A)), f"det({A.tolist()})"


def test_det_scaled_and_integer():
    assert float(m.det(np.array([[2, 1], [1, 1]]))) == pytest.approx(1.0)
    assert float(m.det([[3]])) == pytest.approx(3.0)
    A = random_matrix(np.random.default_rng(7), 5)
    assert float(m.det(1e-3 * A)) == pytest.approx(1e-15 * REF_DET(A), rel=1e-9)


@pytest.mark.parametrize("name", list(SINGULAR))
def test_det_of_singular_is_zero(name):
    got = m.det(SINGULAR[name])
    assert got == 0.0, f"det({name}) = {got}, expected 0.0 (catch SingularMatrixError from lu and return 0.0)"
