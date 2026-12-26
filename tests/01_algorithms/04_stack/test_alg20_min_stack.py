import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def test_example():
    s = m.MinStack()
    s.push(5)
    s.push(2)
    s.push(7)
    assert s.get_min() == 2
    assert s.pop() == 7, "pop() must return the element it removes"
    s.push(1)
    assert s.get_min() == 1
    assert s.pop() == 1
    assert s.top() == 2
    assert s.get_min() == 2


def test_single_element_and_negatives():
    s = m.MinStack()
    s.push(-3)
    assert s.top() == -3 and s.get_min() == -3
    s.push(4)
    assert s.get_min() == -3
    assert s.pop() == 4
    assert s.pop() == -3
    s.push(10)  # the stack was empty: the minimum starts over
    assert s.get_min() == 10, "after emptying the stack and pushing 10, get_min() must be 10"


def test_repeated_minimum():
    # With a separate stack of minima that is pushed only on a STRICTLY smaller value, popping one
    # of the two 0s would forget that another 0 is still there.
    s = m.MinStack()
    for x in [0, 1, 0]:
        s.push(x)
    assert s.pop() == 0
    assert s.get_min() == 0, "push 0, 1, 0 then pop: the remaining [0, 1] still has minimum 0"
    assert s.pop() == 1
    assert s.get_min() == 0


def test_random_operations_against_a_list():
    rng = random.Random(1)
    for _ in range(50):
        s, ref = m.MinStack(), []
        for step in range(200):
            op = rng.random()
            if not ref or op < 0.5:
                x = rng.randint(-5, 5)
                s.push(x)
                ref.append(x)
                continue
            if op < 0.7:
                got, want, name = s.pop(), ref.pop(), "pop()"
            elif op < 0.85:
                got, want, name = s.top(), ref[-1], "top()"
            else:
                got, want, name = s.get_min(), min(ref), "get_min()"
            assert got == want, f"step {step}: {name} = {got}, expected {want} (stack bottom->top: {ref})"


def test_operations_are_constant_time():
    rng = random.Random(3)
    n = 50_000
    s = m.MinStack()
    lowest = float("inf")
    start = time.perf_counter()
    for i in range(n):
        x = rng.randint(-10**9, 10**9)
        lowest = min(lowest, x)
        s.push(x)
        got = s.get_min()
        assert got == lowest, f"after {i + 1} random pushes: get_min() = {got}, expected {lowest}"
        if time.perf_counter() - start > 1.5:
            raise AssertionError(f"too slow: only {i + 1} of {n} push+get_min pairs in 1.5 s; each must be O(1)")
