import math
import random

import pytest
import torch

from gymlib.loader import load_for

m = load_for(__file__)
Num = m.Num


def close(got, want, what):
    assert isinstance(got, (int, float)), f"{what} is {got!r}, a {type(got).__name__}; expected the float {want:g}"
    assert math.isclose(got, want, rel_tol=1e-7, abs_tol=1e-9), f"{what} is {got!r}, expected {want!r}"


def check_result(d, value, what):
    assert isinstance(d, Num), f"{what} gave {d!r}, a {type(d).__name__}; every operation must return a new Num"
    close(d.value, value, f"the value of {what}")


def check_parents(d, wanted, what):
    """`d.parents` holds exactly the numbers in `wanted` (in any order); a plain float stands for a leaf made from it."""
    assert isinstance(d.parents, list), f"the parents of {what} must be a list, not {d.parents!r}"
    assert len(d.parents) == len(wanted), f"{what} has the parents {d.parents}, expected {len(wanted)} of them: both operands"
    left = list(d.parents)
    for w in wanted:
        hit = next((p for p in left if (p is w if isinstance(w, Num) else isinstance(p, Num) and p.value == w)), None)
        assert hit is not None, f"{what} has the parents {d.parents}; {w} should be one of them (the object itself, not a copy)"
        left = [p for p in left if p is not hit] + [p for p in left if p is hit][1:]


# ----------------------------------------------------------------------------- step 1


def test_step1_add_and_multiply():
    a, b = Num(3), Num(-4)
    check_result(a + b, -1.0, "Num(3) + Num(-4)")
    check_result(a * b, -12.0, "Num(3) * Num(-4)")
    check_result(a * b + a, -9.0, "Num(3) * Num(-4) + Num(3)")
    assert (a.value, b.value) == (3.0, -4.0), f"an operation must not change its operands, but they are now {a}, {b}"


def test_step1_results_remember_their_parents():
    a, b = Num(3), Num(-4)
    s, p = a + b, a * b
    check_parents(s, [a, b], "a + b")
    check_parents(p, [a, b], "a * b")
    check_parents(s * p, [s, p], "(a + b) * (a * b)")
    assert a.parents == [] and b.parents == [], f"a number you typed in is a leaf, but a.parents is now {a.parents}"


def test_step1_a_number_used_twice_in_one_operation():
    a = Num(5)
    check_result(a * a, 25.0, "a * a with a = 5")
    check_parents(a * a, [a, a], "a * a")
    check_parents(a + a, [a, a], "a + a")


def test_step1_plain_numbers_on_either_side():
    a = Num(3)
    for what, d, value, plain in [
        ("a + 2", lambda: a + 2, 5.0, 2.0),
        ("2 + a", lambda: 2 + a, 5.0, 2.0),
        ("a * 0.5", lambda: a * 0.5, 1.5, 0.5),
        ("0.5 * a", lambda: 0.5 * a, 1.5, 0.5),
    ]:
        got = d()
        check_result(got, value, f"{what} with a = 3")
        check_parents(got, [a, plain], what)


# ----------------------------------------------------------------------------- step 2


def slope_of(d, parent):
    assert len(d.slopes) == len(d.parents), f"slopes {d.slopes} must be as long as parents {d.parents}"
    return next(s for p, s in zip(d.parents, d.slopes) if p is parent)


def test_step2_slopes():
    a, b = Num(3), Num(-4)
    s, p = a + b, a * b
    close(slope_of(s, a), 1.0, "the slope of a in a + b")
    close(slope_of(s, b), 1.0, "the slope of b in a + b")
    close(slope_of(p, a), -4.0, "the slope of a in a * b with a = 3, b = -4")
    close(slope_of(p, b), 3.0, "the slope of b in a * b with a = 3, b = -4")
    close(slope_of(2 * a, a), 2.0, "the slope of a in 2 * a")


def test_step2_slopes_agree_with_a_measurement():
    rng = random.Random(1)
    h = 1e-6
    for _ in range(40):
        x, y = rng.uniform(-3, 3), rng.uniform(-3, 3)
        for name, f in (("+", lambda u, v: u + v), ("*", lambda u, v: u * v)):
            a, b = Num(x), Num(y)
            d = f(a, b)
            for number, measured in ((a, (f(x + h, y) - f(x - h, y)) / (2 * h)), (b, (f(x, y + h) - f(x, y - h)) / (2 * h))):
                got = slope_of(d, number)
                assert abs(got - measured) < 1e-6, f"{x:.3f} {name} {y:.3f}: slope {got}, but measuring gives {measured:.6f}"


def test_step2_pass_back_multiplies_and_adds():
    a, b = Num(3), Num(4)
    p = a * b
    p.grad = 10.0
    a.grad = 0.5  # a has received something from elsewhere already
    result = p.pass_back()
    assert result is None, f"pass_back() returned {result!r}, expected None"
    close(a.grad, 40.5, "a.grad after p = a * b passed back 10 (a = 3, b = 4, and a.grad was 0.5 before)")
    close(b.grad, 30.0, "b.grad after p = a * b passed back 10 (a = 3, b = 4)")
    close(p.grad, 10.0, "p.grad after p.pass_back(), which must not change it")


def test_step2_pass_back_reaches_only_the_parents():
    a, b = Num(3), Num(4)
    s = a + b
    top = s * 2
    top.grad = 1.0
    top.pass_back()
    close(s.grad, 2.0, "s.grad after top = s * 2 passed back 1")
    assert (a.grad, b.grad) == (0.0, 0.0), f"pass_back goes one step only, but a and b, two steps away, are now {a}, {b}"
    s.pass_back()
    close(a.grad, 2.0, "a.grad after s = a + b passed back 2")


def test_step2_both_factors_are_the_same_number():
    a = Num(3)
    square = a * a
    square.grad = 1.0
    square.pass_back()
    close(a.grad, 6.0, "a.grad after a * a passed back 1 (a = 3, and a is both factors)")


# ----------------------------------------------------------------------------- step 3


def test_step3_a_chain():
    a = Num(3)
    c = a * 2
    d = c + 1
    e = d * -5
    result = e.backward()
    assert result is None, f"backward() returned {result!r}, expected None"
    close(e.grad, 1.0, "the gradient of the result itself")
    close(d.grad, -5.0, "d.grad with e = d * -5")
    close(c.grad, -5.0, "c.grad with d = c + 1 and e = d * -5")
    close(a.grad, -10.0, "a.grad with e = (a * 2 + 1) * -5")


def test_step3_a_tree():
    a, b, c, d = Num(2), Num(3), Num(-1), Num(5)
    ((a * b) + (c * d)).backward()
    got = [x.grad for x in (a, b, c, d)]
    assert got == [3.0, 2.0, 5.0, -1.0], f"a * b + c * d with 2, 3, -1, 5: gradients {got}, expected [3.0, 2.0, 5.0, -1.0]"


def test_step3_a_product_of_sums():
    a, b, c = Num(2), Num(3), Num(4)
    ((a + b) * (c + 10)).backward()
    got = [x.grad for x in (a, b, c)]
    assert got == [14.0, 14.0, 5.0], f"(a + b) * (c + 10) with 2, 3, 4: gradients {got}, expected [14.0, 14.0, 5.0]"


def test_step3_numbers_outside_the_result_are_left_alone():
    a, b = Num(2), Num(3)
    unused = a * 100
    result = a * b
    result.backward()
    close(a.grad, 3.0, "a.grad with result = a * b (and another number made from a, which result does not use)")
    close(unused.grad, 0.0, "the gradient of a number that the result was not made from")


# ----------------------------------------------------------------------------- step 4


def test_step4_used_twice():
    for what, f, want in [
        ("x * x", lambda x: x * x, 6.0),
        ("x + x", lambda x: x + x, 2.0),
        ("x * x + x", lambda x: x * x + x, 7.0),
        ("x * x * x", lambda x: x * x * x, 27.0),
        ("x * (x * x)", lambda x: x * (x * x), 27.0),
    ]:
        x = Num(3)
        f(x).backward()
        close(x.grad, want, f"x.grad for {what} at x = 3")


@pytest.mark.parametrize("swapped", [False, True])
def test_step4_the_diamond(swapped):
    # b is used twice, and one of its users, c, was itself made from b
    a = Num(4)
    b = a + 1
    c = b * 2
    top = c * b if swapped else b * c
    top.backward()
    close(c.grad, 5.0, "c.grad with b = a + 1, c = b * 2, top = b * c at a = 4")
    close(b.grad, 20.0, "b.grad with b = a + 1, c = b * 2, top = b * c at a = 4 (10 directly and 5 * 2 through c)")
    assert math.isclose(a.grad, 20.0), (
        f"a.grad is {a.grad}, expected 20.0, with b = a + 1, c = b * 2, top = b * c at a = 4. "
        "b may pass back only once, and only when both top and c have passed back to it"
    )


def test_step4_the_graph_from_the_lesson():
    a, b = Num(2), Num(3)
    c = a * b
    d = b + c
    e = c * d
    f = d + a
    (e + f).backward()
    got = [x.grad for x in (e, f, d, c, a, b)]
    assert got == [1.0, 1.0, 7.0, 16.0, 49.0, 39.0], (
        f"c = a * b, d = b + c, e = c * d, f = d + a, result e + f at a = 2, b = 3: the gradients of e, f, d, c, a, b are "
        f"{got}, expected [1.0, 1.0, 7.0, 16.0, 49.0, 39.0]"
    )


def random_graph(rng, leaves, n_ops):
    """The same random sums and products, computed with whatever kind of number `leaves` holds."""
    nums = list(leaves)
    text = []
    for _ in range(n_ops):
        i, j = rng.randrange(len(nums)), rng.randrange(len(nums))
        if rng.random() < 0.5:
            i = len(nums) - 1  # use the newest number often, so that most of the graph is connected
        op = rng.choice("+*")
        text.append(f"n{len(nums)} = n{i} {op} n{j}")
        nums.append(nums[i] + nums[j] if op == "+" else nums[i] * nums[j])
    return nums, "; ".join(text)


def test_step4_random_graphs_against_pytorch():
    rng = random.Random(7)
    for seed in range(60):
        start = [rng.uniform(-1.3, 1.3) for _ in range(3)]
        mine, text = random_graph(random.Random(seed), [Num(v) for v in start], 8)
        ref, _ = random_graph(random.Random(seed), [torch.tensor(v, dtype=torch.float64, requires_grad=True) for v in start], 8)
        mine[-1].backward()
        ref[-1].backward()
        for k in range(3):
            want = 0.0 if ref[k].grad is None else ref[k].grad.item()
            close(mine[k].grad, want, f"the gradient of n{k} (n0, n1, n2 = {[round(v, 3) for v in start]}; {text})")


def test_step4_every_number_passes_back_once_and_in_time(monkeypatch):
    original = Num.pass_back
    calls = []

    def recorded(self):
        calls.append(self)
        assert len(calls) <= 200, "more than 200 calls of pass_back for 20 operations: go back once per number, not once per path"
        return original(self)

    monkeypatch.setattr(Num, "pass_back", recorded)
    x = Num(1)
    made = [x]
    for _ in range(20):
        made.append(made[-1] + made[-1])  # 20 operations, 2 ** 20 paths from the result to x
    made[-1].backward()
    close(x.grad, 2.0**20, "x.grad after doubling x 20 times with y = y + y")
    for n, num in enumerate(made[1:], start=1):
        times = sum(c is num for c in calls)
        assert times == 1, f"y = y + y, 20 times: pass_back ran {times} times on the number made by operation {n}, expected once"


def test_step4_calls_add_up_in_leaves_only():
    x = Num(3)
    y = x * x + x
    y.backward()
    close(x.grad, 7.0, "x.grad for y = x * x + x at x = 3")
    y.backward()
    close(x.grad, 14.0, "x.grad after a second y.backward(): a leaf adds up over calls, the numbers in between start from 0")
    x.grad = 0.0
    y.backward()
    close(x.grad, 7.0, "x.grad after setting it to 0 and calling y.backward() again")


def test_step4_two_results_share_a_leaf_and_a_middle():
    x = Num(2)
    shared = x * 5
    first, second = shared * 3, shared * shared
    first.backward()
    close(x.grad, 15.0, "x.grad after first.backward(), with shared = x * 5 and first = shared * 3")
    second.backward()
    close(shared.grad, 20.0, "shared.grad after second.backward(), with second = shared * shared: it starts from 0 in every call")
    close(x.grad, 115.0, "x.grad after first.backward() and second.backward(): 15 + 100")


# ----------------------------------------------------------------------------- step 5


def compare(what, f, *values):
    """f computed with Num and with PyTorch: the same value and the same gradients."""
    mine = [Num(v) for v in values]
    ref = [torch.tensor(float(v), dtype=torch.float64, requires_grad=True) for v in values]
    got, want = f(*mine), f(*ref)
    label = f"{what} at {', '.join(f'{v:g}' for v in values)}"
    check_result(got, want.item(), label)
    got.backward()
    want.backward()
    for k, (a, r) in enumerate(zip(mine, ref)):
        close(a.grad, r.grad.item(), f"the gradient of {'ab'[k]} in {label}")


def test_step5_minus():
    for a, b in [(3, 5), (-2, 0.5), (0, 4)]:
        compare("-a", lambda x: -x, a)
        compare("a - b", lambda x, y: x - y, a, b)
        compare("a - 2", lambda x: x - 2, a)
        compare("5 - a", lambda x: 5 - x, a)


def test_step5_division():
    for a, b in [(3, 4), (-2, 0.5), (0, -8)]:
        compare("a / b", lambda x, y: x / y, a, b)
        compare("a / 4", lambda x: x / 4, a)
        compare("6 / b", lambda y: 6 / y, b)


def test_step5_powers():
    for a in (3, 0.25, 7.5):
        for n in (2, 3, 1, 0.5, -1, -2):
            compare(f"a ** {n}", lambda x, n=n: x**n, a)
    compare("a ** 2", lambda x: x**2, -3)
    compare("a ** 2", lambda x: x**2, 0)


def test_step5_exp_and_tanh():
    for a in (0, 1, -2.5, 0.3):
        compare("a.exp()", lambda x: x.exp(), a)
        compare("a.tanh()", lambda x: x.tanh(), a)
    big = Num(800)
    t = big.tanh()
    close(t.value, 1.0, "the value of Num(800).tanh()")
    t.backward()
    close(big.grad, 0.0, "the gradient of a in a.tanh() at a = 800")


def test_step5_a_number_minus_and_divided_by_itself():
    compare("a - a", lambda x: x - x, 4)
    compare("a / a", lambda x: x / x, 4)


def test_step5_everything_together():
    rng = random.Random(5)
    for _ in range(40):
        a, b = rng.uniform(-2, 2), rng.uniform(0.5, 3)
        compare("(a - b) / (1 + a ** 2) + b.exp() * a.tanh()", lambda x, y: (x - y) / (1 + x**2) + y.exp() * x.tanh(), a, b)
        compare("3 - a / b ** 0.5 + (-a * b).tanh()", lambda x, y: 3 - x / y**0.5 + (-x * y).tanh(), a, b)


# ----------------------------------------------------------------------------- step 6


def reference_fit(xs, ys, steps, lr):
    w = b = 0.0
    losses = []
    for _ in range(steps):
        errors = [w * x + b - y for x, y in zip(xs, ys)]
        losses.append(sum(e * e for e in errors) / len(xs))
        gw = sum(2 * e * x for e, x in zip(errors, xs)) / len(xs)
        gb = sum(2 * e for e in errors) / len(xs)
        w, b = w - lr * gw, b - lr * gb
    return w, b, losses


def check_fit(xs, ys, steps, lr, show=True):
    got = m.fit_line(list(xs), list(ys), steps, lr)
    want = reference_fit(xs, ys, steps, lr)
    label = f"fit_line({xs}, {ys}, steps={steps}, lr={lr})" if show else f"fit_line on {len(xs)} points, steps={steps}, lr={lr}"
    assert isinstance(got, tuple) and len(got) == 3, f"{label} returned {got!r}, expected the tuple (w, b, losses)"
    close(got[0], want[0], f"w from {label}")
    close(got[1], want[1], f"b from {label}")
    assert len(got[2]) == steps, f"{label} returned {len(got[2])} losses, expected one per step"
    for k in range(steps):
        close(got[2][k], want[2][k], f"losses[{k}] from {label}")
    return got


def test_step6_fit_line_first_steps():
    check_fit([1.0], [2.0], 1, 0.5)
    check_fit([0.0, 1.0, 2.0], [1.0, 3.0, 5.0], 3, 0.1)


def test_step6_fit_line_random_points():
    rng = random.Random(2)
    for _ in range(15):
        n = rng.randint(2, 8)
        xs = [round(rng.uniform(-2, 2), 2) for _ in range(n)]
        ys = [round(3 * x - 1 + rng.uniform(-0.5, 0.5), 2) for x in xs]
        check_fit(xs, ys, rng.randint(1, 12), 0.05)


def test_step6_fit_line_finds_the_line():
    w, b, losses = check_fit([0.0, 1.0, 2.0], [1.0, 3.0, 5.0], 500, 0.1)
    assert abs(w - 2) < 1e-3 and abs(b - 1) < 1e-3, f"the points lie on y = 2 * x + 1, but the fit is w = {w}, b = {b}"
    assert losses[-1] < 1e-6, f"the last loss is {losses[-1]}, expected almost 0"


def test_step6_fit_line_uses_backward(monkeypatch):
    original = Num.backward
    calls = []

    def recorded(self):
        calls.append(self)
        return original(self)

    monkeypatch.setattr(Num, "backward", recorded)
    m.fit_line([1.0, 2.0], [2.0, 1.0], 4, 0.05)
    assert len(calls) == 4, f"fit_line with 4 steps called backward {len(calls)} times, expected once per step"


def test_step6_backward_over_a_long_chain():
    n = 20_000
    x = Num(2)
    y = x
    for _ in range(n):
        y = y + 1
    try:
        (y * 3).backward()
    except RecursionError:
        pytest.fail(f"backward() over a chain of {n} operations hit Python's recursion limit: it must not call itself, use a loop")
    close(x.grad, 3.0, f"x.grad after x + 1 + 1 + ... ({n} times), times 3")


def test_step6_a_mean_over_many_points():
    xs = [k / 1500 for k in range(1500)]
    try:
        check_fit(xs, [2 * x + 1 for x in xs], 2, 0.1, show=False)
    except RecursionError:
        pytest.fail("a sum over 1500 points is a chain of 1500 additions: backward() must not call itself, use a loop")
