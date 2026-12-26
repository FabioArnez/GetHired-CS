import ast
import inspect
import random
import re
import textwrap

from gymlib.loader import load_for

m = load_for(__file__)

INT_MIN, INT_MAX = -(2**31), 2**31 - 1


def reversed_bits(n):
    """Reference: reverse the 32-character binary string."""
    return int(f"{n:032b}"[::-1], 2)


def check_reverse(n):
    want = reversed_bits(n)
    got = m.reverse_bits(n)
    detail = f"\n  n        = {n:032b}\n  expected = {want:032b}"
    if isinstance(got, int) and 0 <= got < 2**32:
        detail += f"\n  got      = {got:032b}"
    assert got == want, f"reverse_bits({n}) = {got!r}, expected {want}{detail}"


def check_add(a, b):
    want = a + b
    got = m.add(a, b)
    assert got == want, f"add({a}, {b}) = {got!r}, expected {want}"


def test_reverse_examples():
    for n, want in [(1, 2147483648), (6, 1610612736), (4294967295, 4294967295)]:
        got = m.reverse_bits(n)
        assert got == want, f"reverse_bits({n}) = {got!r}, expected {want}"


def test_reverse_edge_values():
    for n in [0, 1, 2, 3, 2**31, 2**32 - 1, 2**31 - 1, 2**31 + 1, 0x55555555, 0xAAAAAAAA, 0x0000FFFF, 0xFFFF0000,
              0x00FF00FF, 0x0F0F0F0F, 0x80000001, 0x12345678]:
        check_reverse(n)


def test_reverse_powers_of_two():
    for k in range(32):
        check_reverse(1 << k)  # bit k moves to bit 31 - k; leading zeros must count


def test_reverse_random():
    rng = random.Random(93)
    for _ in range(1000):
        check_reverse(rng.getrandbits(32))


def test_reverse_twice_is_identity():
    rng = random.Random(94)
    for _ in range(200):
        n = rng.getrandbits(32)
        got = m.reverse_bits(m.reverse_bits(n))
        assert got == n, f"reverse_bits(reverse_bits({n})) = {got}, expected {n}"


def test_add_examples():
    check_add(2, 3)
    check_add(-7, 4)
    check_add(-1, -1)
    check_add(2147483647, -2147483648)


def test_add_edge_values():
    pairs = [
        (0, 0), (0, -1), (-1, 0), (-1, 1), (1, -1), (5, -7), (-5, 7),
        (INT_MIN, 0), (0, INT_MIN), (INT_MAX, 0), (0, INT_MAX),
        (INT_MAX, INT_MIN), (INT_MIN, INT_MAX),
        (INT_MAX - 1, 1), (2**30, 2**30 - 1),  # sums that reach INT_MAX exactly
        (INT_MIN + 1, -1), (-(2**30), -(2**30)),  # sums that reach INT_MIN exactly
        (123456789, -987654321), (-123456789, 987654321),
    ]
    for a, b in pairs:
        check_add(a, b)


def test_add_small_range_exhaustive():
    for a in range(-20, 21):
        for b in range(-20, 21):
            check_add(a, b)


def test_add_random():
    rng = random.Random(95)
    done = 0
    while done < 1000:
        a, b = rng.randint(INT_MIN, INT_MAX), rng.randint(INT_MIN, INT_MAX)
        if INT_MIN <= a + b <= INT_MAX:  # the sum must be a signed 32-bit integer too
            check_add(a, b)
            done += 1


def test_add_does_not_use_plus_or_minus():
    got = m.add(2, 3)  # a real result first: an empty stub must not pass this test
    assert got == 5, f"add(2, 3) = {got!r}, expected 5"
    answer = getattr(m, "_gym_answer", None)
    if answer is not None:  # C++ or Rust: search the text of the function (a minus sign may only negate)
        arithmetic = re.compile(r"\+|[\w)\]]\s*-(?![>])|-=|--|\b(?:accumulate|plus|minus|sum|\w+_(?:add|sub))\b")
        found = [f"line {n}: {code.strip()}" for n, code in answer.body_of("add") if arithmetic.search(code.replace("return -", "return ~"))]
        assert not found, "add must not use + or - or a function that adds. Found:\n  " + "\n  ".join(found)
        return
    lines, start = inspect.getsourcelines(m.add)
    tree = ast.parse(textwrap.dedent("".join(lines)))
    found = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.BinOp, ast.AugAssign)) and isinstance(node.op, (ast.Add, ast.Sub)):
            found.append(f"line {start + node.lineno - 1}: {ast.unparse(node)}")
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "sum":
            found.append(f"line {start + node.lineno - 1}: {ast.unparse(node)}")
    assert not found, (
        "add must not use the + or - operators (a + b, a - b, +=, -=) or sum(); build the sum from "
        "&, |, ^, ~, << and >>. Found:\n  " + "\n  ".join(found)
    )
