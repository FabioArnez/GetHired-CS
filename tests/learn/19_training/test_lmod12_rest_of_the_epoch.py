import random
import time

import torch

from gymlib.loader import load_for

m = load_for(__file__)


def ask(n_items, batch_size, seed, epoch, done):
    got = m.rest_of_epoch(n_items, batch_size, seed, epoch, done)
    label = f"rest_of_epoch({n_items}, {batch_size}, seed={seed}, epoch={epoch}, done={done})"
    assert isinstance(got, list) and all(isinstance(b, list) for b in got), f"{label} returned {got!r}, expected a list of lists"
    assert all(type(i) is int for b in got for i in b), f"{label} returned {got!r}: the items must be plain ints"
    return got, label


def flat(batches):
    return [i for b in batches for i in b]


def cases(count, start):
    rng = random.Random(start)
    for _ in range(count):
        yield rng.randint(1, 30), rng.randint(1, 8), rng.randint(0, 1000), rng.randint(0, 20)


def test_a_whole_epoch_holds_every_item_once():
    for n, size, seed, epoch in cases(60, 1):
        got, label = ask(n, size, seed, epoch, 0)
        assert sorted(flat(got)) == list(range(n)), f"{label} returned {got}, expected every item from 0 to {n - 1} exactly once"
        sizes = [len(b) for b in got]
        want = [size] * (n // size) + ([n % size] if n % size else [])
        assert sizes == want, f"{label} has batches of the sizes {sizes}, expected {want}"


def test_a_resumed_run_sees_what_is_left():
    for n, size, seed, epoch in cases(40, 2):
        whole, _ = ask(n, size, seed, epoch, 0)
        for done in range(len(whole) + 1):
            got, label = ask(n, size, seed, epoch, done)
            assert got == whole[done:], f"{label} returned {got}, but the uninterrupted run has {whole[done:]} left"


def test_everything_done_and_no_items():
    got, label = ask(6, 2, 3, 1, 3)
    assert got == [], f"{label} returned {got}, expected []: all three batches are done"
    got, label = ask(0, 2, 3, 1, 0)
    assert got == [], f"{label} returned {got}, expected []: there are no items"


def test_epochs_and_seeds_have_different_orders():
    orders = {}
    for seed in range(3):
        for epoch in range(3):
            order = tuple(flat(ask(50, 7, seed, epoch, 0)[0]))
            assert order != tuple(range(50)), f"seed={seed}, epoch={epoch}: the 50 items come in ascending order, they are not shuffled"
            orders[seed, epoch] = order
    for seed in range(3):
        assert len({orders[seed, e] for e in range(3)}) == 3, f"seed={seed}: two of the epochs 0, 1, 2 have the same order"
    for epoch in range(3):
        assert len({orders[s, epoch] for s in range(3)}) == 3, f"epoch={epoch}: two of the seeds 0, 1, 2 give the same order"


def test_does_not_depend_on_the_global_generators():
    torch.manual_seed(1)
    random.seed(1)
    first, label = ask(20, 4, 5, 2, 1)
    torch.manual_seed(2)
    random.seed(2)
    torch.rand(3)
    second, _ = ask(20, 4, 5, 2, 1)
    assert first == second, f"{label} returned {first}, and later {second}: other random numbers drawn in the program must not matter"


def test_leaves_the_global_generator_alone():
    torch.manual_seed(7)
    want = torch.rand(4).tolist()
    torch.manual_seed(7)
    ask(20, 4, 5, 2, 1)
    got = torch.rand(4).tolist()
    assert got == want, "after the call, torch.rand gives other numbers than without it: dropout would change. Use a generator of your own"


def test_a_late_epoch_is_as_quick_as_the_first():
    start = time.perf_counter()
    got, label = ask(1000, 100, 1, 400_000, 0)
    seconds = time.perf_counter() - start
    assert sorted(flat(got)) == list(range(1000)), f"{label} must hold every item from 0 to 999 once"
    assert seconds < 0.5, f"{label} took {seconds:.1f} s: do not shuffle once for every earlier epoch, seed a generator for this one"
