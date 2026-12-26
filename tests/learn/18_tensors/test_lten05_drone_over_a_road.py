import math
import random

import torch

from gymlib.loader import load_for

m = load_for(__file__)


def reference(posts, distances, height, start, lr, steps):
    x = start
    for _ in range(steps):
        slope = 0.0
        for p, d in zip(posts, distances):
            reach = math.sqrt((x - p) ** 2 + height**2)
            slope += 2 * (reach - d) * (x - p) / reach / len(posts)
        x -= lr * slope
    return x


def check(posts, distances, height, start, lr, steps):
    posts_t = torch.tensor(posts, dtype=torch.float64)
    distances_t = torch.tensor(distances, dtype=torch.float64)
    got = m.locate(posts_t, distances_t, height, start, lr, steps)
    want = reference(posts, distances, height, start, lr, steps)
    label = f"locate(posts={posts}, distances={distances}, height={height}, start={start}, lr={lr}, steps={steps})"
    assert isinstance(got, float), f"{label} returned {type(got).__name__}, expected a float"
    assert math.isclose(got, want, rel_tol=1e-9, abs_tol=1e-9), f"{label} returned {got}, expected {want}"
    assert posts_t.tolist() == posts and distances_t.tolist() == distances, f"{label} changed an input"
    return got


def test_one_step():
    got = check([0.0, 4.0], [5.0, 3.0], 3.0, 0.0, 0.5, 1)
    assert math.isclose(got, 0.8, abs_tol=1e-9), f"one step from 0 must lead to 0.8, got {got}"


def test_two_steps_use_two_separate_gradients():
    # wrong here and right in test_one_step: the gradient of the first step is still in x.grad
    check([0.0, 4.0], [5.0, 3.0], 3.0, 0.0, 0.5, 2)


def test_finds_the_drone():
    got = check([0.0, 4.0], [5.0, 3.0], 3.0, 0.0, 0.5, 200)
    assert math.isclose(got, 4.0, abs_tol=1e-6), f"the drone is at 4.0, after 200 steps got {got}"


def test_random_posts():
    rng = random.Random(0)
    for _ in range(25):
        n = rng.randint(1, 5)
        posts = [rng.uniform(-5, 5) for _ in range(n)]
        distances = [rng.uniform(1, 8) for _ in range(n)]
        check(posts, distances, rng.uniform(0.5, 3), rng.uniform(-4, 4), rng.uniform(0.05, 0.3), rng.randint(1, 12))
