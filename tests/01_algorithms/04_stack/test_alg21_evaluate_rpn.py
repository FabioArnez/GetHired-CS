import random

import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def trunc_div(a, b):
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def random_expr(rng, depth):
    """Return (rpn tokens, value) of a random expression tree with truncating division."""
    if depth == 0 or rng.random() < 0.3:
        v = rng.randint(-20, 20)
        return [str(v)], v
    lt, lv = random_expr(rng, depth - 1)
    rt, rv = random_expr(rng, depth - 1)
    op = rng.choice("+-*/")
    if op == "/" and rv == 0:
        op = "*"
    value = {"+": lv + rv, "-": lv - rv, "*": lv * rv}.get(op) if op != "/" else trunc_div(lv, rv)
    return lt + rt + [op], value


def check(tokens, want):
    got = m.eval_rpn(list(tokens))
    assert got == want, f"eval_rpn({tokens}) = {got}, expected {want}"


def test_examples():
    assert m.eval_rpn(["2", "1", "+", "3", "*"]) == 9
    assert m.eval_rpn(["4", "13", "5", "/", "+"]) == 6
    assert m.eval_rpn(["3", "5", "-"]) == -2
    assert m.eval_rpn(["7", "-2", "/"]) == -3
    assert m.eval_rpn(["42"]) == 42


def test_single_negative_number():
    check(["-5"], -5)
    check(["-11", "2", "*"], -22)


def test_operand_order():
    check(["3", "5", "-"], -2)
    check(["20", "4", "/"], 5)
    check(["4", "20", "/"], 0)


def test_division_truncates_toward_zero():
    for a, b, want in [(7, 2, 3), (7, -2, -3), (-7, 2, -3), (-7, -2, 3), (-1, 3, 0), (1, -3, 0), (6, -3, -2)]:
        got = m.eval_rpn([str(a), str(b), "/"])
        assert got == want, (
            f"eval_rpn(['{a}', '{b}', '/']) = {got}, expected {want} (truncate toward zero; Python's // floors)"
        )


def test_longer_expression():
    tokens = ["8", "3", "-4", "*", "/", "5", "+", "2", "-"]
    check(tokens, 3)  # 8 / (3 * -4) + 5 - 2 = 0 + 3   (flooring would give -1 + 3 = 2)


def test_values_beyond_the_precision_of_a_float():
    big = 2**53 + 1  # as a float this is 2**53
    check([str(big), "1", "/"], big)
    check([str(-big), "-1", "/"], big)
    check([str(3 * big), "3", "/"], big)


@pytest.mark.not_for("cpp", "rust", reason="the numbers have more than 64 bits")
def test_large_values_are_exact():
    big = 12345678901234567890123
    check([str(big), "7", "/"], big // 7)
    check([str(-big), "7", "/"], -(big // 7))
    got = m.eval_rpn([str(big), "3", "/"])
    assert got == big // 3, (
        f"eval_rpn(['{big}', '3', '/']) = {got}, expected {big // 3}: int(a / b) goes through a float "
        "and loses precision above 2**53; stay in integer arithmetic"
    )


def test_random_expressions():
    rng = random.Random(1)
    for _ in range(300):
        tokens, value = random_expr(rng, rng.randint(0, 5))
        check(tokens, value)
