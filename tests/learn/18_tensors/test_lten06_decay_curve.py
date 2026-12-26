import math
import random

import torch

from gymlib.loader import load_for

m = load_for(__file__)


def reference(t, y, a, b, lr, steps):
    losses = []
    n = len(t)
    for _ in range(steps):
        loss = g_a = g_b = 0.0
        for ti, yi in zip(t, y):
            fade = math.exp(-b * ti)
            error = a * fade - yi
            loss += error**2 / n
            g_a += 2 * error * fade / n
            g_b -= 2 * error * a * ti * fade / n
        losses.append(loss)
        a, b = a - lr * g_a, b - lr * g_b
    return a, b, losses


def check(t, y, a, b, lr, steps):
    tt, yy = torch.tensor(t, dtype=torch.float64), torch.tensor(y, dtype=torch.float64)
    out = m.fit_decay(tt, yy, a, b, lr, steps)
    label = f"fit_decay(t={[round(v, 3) for v in t]}, y={[round(v, 3) for v in y]}, a={a}, b={b}, lr={lr}, steps={steps})"
    assert isinstance(out, tuple) and len(out) == 3, f"{label} must return three things, got {out!r}"
    got_a, got_b, losses = out
    want_a, want_b, want_losses = reference(t, y, a, b, lr, steps)
    for name, got, want in (("a", got_a, want_a), ("b", got_b, want_b)):
        assert isinstance(got, float), f"{label}: {name} is a {type(got).__name__}, expected a float"
        assert math.isclose(got, want, rel_tol=1e-8, abs_tol=1e-8), f"{label}: {name} = {got}, expected {want}"
    assert isinstance(losses, list) and len(losses) == steps, f"{label}: expected a list of {steps} losses, got {losses!r}"
    for k, (got, want) in enumerate(zip(losses, want_losses)):
        assert isinstance(got, float), f"{label}: loss {k} is a {type(got).__name__}, expected a float (a tensor keeps its record alive)"
        assert math.isclose(got, want, rel_tol=1e-8, abs_tol=1e-8), f"{label}: loss {k} = {got}, expected {want}"
    assert tt.tolist() == t and yy.tolist() == y, f"{label} changed t or y"
    return got_a, got_b, losses


def test_examples():
    got = check([0.0, 1.0], [2.0, 0.0], 1.0, 0.0, 0.5, 1)
    assert got == (1.0, 0.5, [1.0]), f"one step in the first example gave {got}, expected (1.0, 0.5, [1.0])"
    got = check([0.0, 1.0], [2.0, 0.0], 1.0, 0.0, 0.5, 0)
    assert got == (1.0, 0.0, []), f"no step at all gave {got}, expected (1.0, 0.0, [])"


def test_several_steps():
    # after the first step a wrong update shows: gradients that were not cleared, or a leaf that was lost
    check([0.0, 1.0, 2.0], [3.0, 1.5, 0.5], 1.0, 0.25, 0.1, 5)


def test_finds_the_curve():
    t = [0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0]
    y = [3.0 * math.exp(-0.7 * v) for v in t]
    a, b, losses = check(t, y, 1.0, 0.1, 0.1, 600)
    assert abs(a - 3.0) < 1e-3 and abs(b - 0.7) < 1e-3, f"the data come from a = 3 and b = 0.7, the fit gave a = {a}, b = {b}"
    assert losses[-1] < 1e-6, f"the last loss is {losses[-1]}, expected almost 0"


def test_random_measurements():
    rng = random.Random(1)
    for _ in range(25):
        n = rng.randint(1, 6)
        t = [rng.uniform(0, 3) for _ in range(n)]
        y = [rng.uniform(-0.5, 2) for _ in range(n)]
        check(t, y, rng.uniform(0.5, 2), rng.uniform(0, 1), rng.uniform(0.01, 0.2), rng.randint(1, 10))


def test_keeps_the_dtype_of_t():
    t = torch.tensor([0.0, 1.0, 2.0], dtype=torch.float32)
    y = torch.tensor([1.0, 0.5, 0.2], dtype=torch.float32)
    a, b, _ = m.fit_decay(t, y, 0.7, 0.3, 0.1, 3)
    want_a, want_b, _ = reference(t.tolist(), y.tolist(), 0.7, 0.3, 0.1, 3)
    assert abs(a - want_a) < 1e-5 and abs(b - want_b) < 1e-5, f"float32 input: got a = {a}, b = {b}, expected about {want_a}, {want_b}"
