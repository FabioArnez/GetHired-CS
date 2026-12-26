import random
import re
import time

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def reference(expr):
    # Inside a term (a chain of * and /) every operand is non-negative, so every intermediate value is
    # non-negative and Python's floor division // equals truncation toward zero. Python's own
    # precedence and left-to-right rules then give exactly the value the problem asks for.
    return eval(expr.replace("/", "//"))


def reference_by_terms(expr):
    """Same semantics without eval (Python's compiler cannot handle 80,000-operator expressions)."""
    tokens = re.findall(r"\d+|[-+*/]", expr)
    total, sign, term = 0, 1, int(tokens[0])
    for op, num in zip(tokens[1::2], tokens[2::2]):
        num = int(num)
        if op == "*":
            term *= num
        elif op == "/":
            term //= num  # term >= 0 inside a term, so floor == truncation
        else:
            total += sign * term
            sign, term = (1 if op == "+" else -1), num
    return total + sign * term


def check(expr, want=None):
    if want is None:
        want = reference(expr)
    got = m.calculate(expr)
    assert got == want, f"calculate({expr!r}) = {got}, expected {want}"


def test_examples():
    assert m.calculate("3+2*2") == 7
    assert m.calculate(" 3/2 ") == 1
    assert m.calculate(" 3+5 / 2 ") == 5
    assert m.calculate("14 - 3/2") == 13
    assert m.calculate("2*3-7/2*4") == -6


def test_single_number_and_spaces():
    check("42", 42)
    check("  7  ", 7)
    check("0", 0)
    check(" 1 + 1 ", 2)


def test_multi_digit_numbers():
    check("100*20/3", 666)
    check("1000000-999999", 1)


def test_precedence_and_left_to_right():
    check("2+3*4-5", 9)
    check("8/2/2", 2)  # (8/2)/2, not 8/(2/2)
    check("2-3-4", -5)  # (2-3)-4, not 2-(3-4)
    check("6/4*4", 4)  # (6/4)*4 = 1*4


def test_division_truncates_toward_zero():
    check("14-3/2", 13)
    check("1-7/2", -2)
    check("0-9/4*2", -4)
    got = m.calculate("1 - 5 / 2")
    assert got == -1, f"calculate('1 - 5 / 2') = {got}, expected -1 (1 - 2; did you floor -5 // 2 = -3?)"


def test_random_expressions():
    rng = random.Random(1)
    for _ in range(400):
        parts = [str(rng.randint(0, 30))]
        for _ in range(rng.randint(0, 6)):
            op = rng.choice("+-*/")
            parts += [op, str(rng.randint(1 if op == "/" else 0, 30))]
        expr = "".join(p + " " * rng.randint(0, 1) for p in parts)
        check(expr)
        assert reference_by_terms(expr) == reference(expr)  # keeps the long-input reference honest


def test_long_expression_is_linear_time():
    rng = random.Random(2)
    parts = [str(rng.randint(0, 99))]
    for _ in range(60_000 if langs.compiled() else 40_000):
        op = rng.choice("+-*/")
        parts += [op, str(rng.randint(1, 99))]
    expr = " ".join(parts)
    want = reference_by_terms(expr)
    start = time.perf_counter()
    got = m.calculate(expr)
    elapsed = time.perf_counter() - start
    assert got == want, f"long expression ({len(expr)} characters): got {got}, expected {want}"
    assert elapsed < 1.0, f"took {elapsed:.2f} s on {len(expr)} characters: expected a single O(n) pass"
