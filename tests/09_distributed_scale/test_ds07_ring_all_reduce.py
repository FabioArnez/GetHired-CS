import itertools

import numpy as np
import pytest

from gymlib.loader import load_for

m = load_for(__file__)

# (N workers, vector length L): N = 1, divisible and uneven lengths, and L < N (some chunks empty).
CASES = [(1, 4), (2, 6), (2, 7), (3, 5), (4, 8), (5, 10), (5, 13), (5, 2)]

EXAMPLE = [
    np.array([1.0, 2, 3, 4, 5]),
    np.array([10.0, 20, 30, 40, 50]),
    np.array([100.0, 200, 300, 400, 500]),
]


def _buffers(n, length, seed=0):
    rng = np.random.default_rng(seed)
    return [rng.normal(size=length) for _ in range(n)]


def _chunk_sizes(length, n):
    return [len(c) for c in np.array_split(np.zeros(length), n)]


def _messages(log, what):
    assert isinstance(log, list), f"{what}: the log must be a list of Message, got {type(log).__name__}"
    return [m.Message(*msg) for msg in log]  # accepts Message or plain (step, src, dst, chunk, numel) tuples


def check_ring_phase(log, n, sizes, what, first_step=0):
    """Properties of one ring phase (reduce-scatter or all-gather) of N - 1 steps."""
    log = _messages(log, what)
    want = n * (n - 1)
    assert len(log) == want, (
        f"{what}, N={n}: expected N (N - 1) = {want} messages (N - 1 steps, one message per worker per step), "
        f"got {len(log)}"
    )
    for msg in log:
        assert msg.dst == (msg.src + 1) % n, (
            f"{what}, N={n}: {msg} goes from worker {msg.src} to worker {msg.dst}; in a ring, worker w only "
            f"sends to its right neighbour (w + 1) % N"
        )
        assert 0 <= msg.chunk < n, f"{what}, N={n}: {msg} has chunk index outside 0..N-1"
        assert msg.numel == sizes[msg.chunk], (
            f"{what}, N={n}: {msg} should carry numel = len(chunk {msg.chunk}) = {sizes[msg.chunk]} "
            f"(chunk sizes {sizes}; do not assume L // N elements per chunk)"
        )
    steps = sorted({msg.step for msg in log})
    want_steps = list(range(first_step, first_step + n - 1))
    assert steps == want_steps, f"{what}, N={n}: expected steps {want_steps}, got {steps}"
    for s in steps:
        senders = sorted(msg.src for msg in log if msg.step == s)
        assert senders == list(range(n)), (
            f"{what}, N={n}: in step {s} every worker must send exactly one message; senders were {senders}"
        )
    sent = {(msg.step, msg.src): msg.chunk for msg in log}
    for s in steps[1:]:
        for w in range(n):
            received = sent[(s - 1, (w - 1) % n)]
            assert sent[(s, w)] == received, (
                f"{what}, N={n}: at step {s} worker {w} sent chunk {sent[(s, w)]}, but in the previous step it "
                f"received chunk {received}. In a ring, each worker forwards the chunk that has just arrived "
                f"(in reduce-scatter: after adding its own contribution to it)."
            )
    return log


# ---------------------------------------------------------------- reduce-scatter


def test_reduce_scatter_example():
    shards, log = m.reduce_scatter_ring([b.copy() for b in EXAMPLE])
    assert len(shards) == 3, f"expected one shard per worker (3), got {len(shards)}"
    for got, want in zip(shards, [[111.0, 222.0], [333.0, 444.0], [555.0]]):
        np.testing.assert_allclose(got, want)
    want_log = [
        (0, 0, 1, 2, 1), (0, 1, 2, 0, 2), (0, 2, 0, 1, 2),
        (1, 0, 1, 1, 2), (1, 1, 2, 2, 1), (1, 2, 0, 0, 2),
    ]
    got_log = sorted(tuple(msg) for msg in _messages(log, "reduce_scatter_ring"))
    assert got_log == want_log, f"reduce_scatter_ring(example) log:\n{got_log}\nexpected (sorted):\n{want_log}"


@pytest.mark.parametrize("n, length", CASES)
def test_reduce_scatter_worker_i_owns_reduced_chunk_i(n, length):
    buffers = _buffers(n, length, seed=n * 100 + length)
    shards, _ = m.reduce_scatter_ring([b.copy() for b in buffers])
    assert len(shards) == n, f"N={n}: expected {n} shards, got {len(shards)}"
    want = np.array_split(np.sum(buffers, axis=0), n)
    for i in range(n):
        got = np.asarray(shards[i])
        assert got.shape == want[i].shape, (
            f"N={n}, L={length}: worker {i} should hold chunk {i} of shape {want[i].shape}, got {got.shape}"
        )
        np.testing.assert_allclose(
            got, want[i], rtol=1e-12, atol=1e-12,
            err_msg=f"N={n}, L={length}: worker {i} must hold chunk {i} summed over all {n} workers",
        )


@pytest.mark.parametrize("n, length", CASES)
def test_reduce_scatter_log_is_a_ring_schedule(n, length):
    _, log = m.reduce_scatter_ring(_buffers(n, length))
    log = check_ring_phase(log, n, _chunk_sizes(length, n), "reduce_scatter_ring")
    for msg in log:
        if msg.step == n - 2:
            assert msg.chunk == msg.dst, (
                f"reduce_scatter_ring, N={n}: the last step should deliver chunk c to worker c (its owner), got {msg}"
            )


# ---------------------------------------------------------------- all-gather


@pytest.mark.parametrize("n, length", CASES)
def test_all_gather_every_worker_gets_everything(n, length):
    vec = np.random.default_rng(length).normal(size=length)
    shards = [c.copy() for c in np.array_split(vec, n)]
    full, log = m.all_gather_ring(shards)
    assert len(full) == n, f"N={n}: expected one full vector per worker, got {len(full)}"
    for w in range(n):
        np.testing.assert_array_equal(
            full[w], vec, err_msg=f"N={n}, L={length}: worker {w} should hold np.concatenate(shards)"
        )
    log = check_ring_phase(log, n, [len(s) for s in shards], "all_gather_ring")
    for msg in log:
        if msg.step == 0:
            assert msg.chunk == msg.src, f"all_gather_ring: at step 0 worker w can only send its own shard w, got {msg}"


def test_all_gather_arbitrary_shard_lengths():
    shards = [np.arange(3.0), np.array([]), np.arange(10.0, 15.0), np.array([7.0])]
    full, log = m.all_gather_ring([s.copy() for s in shards])
    for w in range(4):
        np.testing.assert_array_equal(full[w], np.concatenate(shards), err_msg=f"worker {w} after all_gather_ring")
    check_ring_phase(log, 4, [3, 0, 5, 1], "all_gather_ring(shards of lengths 3, 0, 5, 1)")


# ---------------------------------------------------------------- all-reduce


def test_all_reduce_example():
    full, log = m.all_reduce_ring([b.copy() for b in EXAMPLE])
    assert len(full) == 3
    for w in range(3):
        np.testing.assert_allclose(full[w], [111.0, 222.0, 333.0, 444.0, 555.0], err_msg=f"worker {w}")
    assert len(log) == 12, f"all_reduce_ring(example): expected 2 N (N - 1) = 12 messages, got {len(log)}"


@pytest.mark.parametrize("n, length", CASES)
def test_all_reduce_sum_on_every_worker(n, length):
    buffers = _buffers(n, length, seed=7 * n + length)
    full, _ = m.all_reduce_ring([b.copy() for b in buffers])
    assert len(full) == n, f"N={n}: expected one result per worker, got {len(full)}"
    want = np.sum(buffers, axis=0)
    for w in range(n):
        np.testing.assert_allclose(
            full[w], want, rtol=1e-12, atol=1e-12, err_msg=f"N={n}, L={length}: worker {w} after all_reduce_ring"
        )


@pytest.mark.parametrize("n, length", CASES)
def test_all_reduce_log_and_traffic(n, length):
    _, log = m.all_reduce_ring(_buffers(n, length))
    log = _messages(log, "all_reduce_ring")
    steps = sorted({msg.step for msg in log})
    assert steps == list(range(2 * (n - 1))), (
        f"all_reduce_ring, N={n}: expected steps 0..{2 * n - 3} (the all-gather steps continue after the "
        f"reduce-scatter ones, renumbered from N - 1), got {steps}"
    )
    sizes = _chunk_sizes(length, n)
    check_ring_phase([x for x in log if x.step < n - 1], n, sizes, "all_reduce_ring (reduce-scatter part)")
    check_ring_phase([x for x in log if x.step >= n - 1], n, sizes, "all_reduce_ring (all-gather part)", n - 1)
    ideal = 2 * (n - 1) / n * length
    for w in range(n):
        mine = [x for x in log if x.src == w]
        assert len(mine) == 2 * (n - 1), f"N={n}: worker {w} should send 2 (N - 1) = {2 * (n - 1)} messages"
        sent = sum(x.numel for x in mine)
        assert abs(sent - ideal) < 2, (
            f"N={n}, L={length}: worker {w} sent {sent} elements; a ring all-reduce sends about "
            f"2 (N - 1) / N * L = {ideal:.2f} per worker"
        )
        if length % n == 0:
            assert sent == round(ideal), f"N={n}, L={length}: worker {w} should send exactly {round(ideal)} elements"


def test_integer_buffers_are_exact():
    buffers = [np.arange(11) * (w + 1) for w in range(4)]
    full, _ = m.all_reduce_ring([b.copy() for b in buffers])
    for w in range(4):
        np.testing.assert_array_equal(full[w], np.arange(11) * 10, err_msg=f"worker {w}")


# ---------------------------------------------------------------- memory hygiene and N = 1


def test_single_worker_sends_nothing():
    buf = np.array([1.0, 2.0, 3.0])
    shards, log = m.reduce_scatter_ring([buf])
    assert list(log) == [], f"N=1: nothing to send, expected an empty log, got {log}"
    np.testing.assert_array_equal(shards[0], buf)
    full, log = m.all_gather_ring([buf])
    assert list(log) == [], f"N=1: nothing to send, expected an empty log, got {log}"
    np.testing.assert_array_equal(full[0], buf)
    full, log = m.all_reduce_ring([buf])
    assert list(log) == [], f"N=1: nothing to send, expected an empty log, got {log}"
    np.testing.assert_array_equal(full[0], buf)


@pytest.mark.parametrize("fn", ["reduce_scatter_ring", "all_gather_ring", "all_reduce_ring"])
def test_inputs_are_not_modified(fn):
    for n, length in [(3, 7), (4, 8)]:
        inputs = _buffers(n, length, seed=3)
        before = [x.copy() for x in inputs]
        getattr(m, fn)(inputs)
        for w in range(n):
            np.testing.assert_array_equal(
                inputs[w], before[w],
                err_msg=f"{fn} modified the caller's array {w} (np.array_split returns views: copy before '+=')",
            )


@pytest.mark.parametrize("fn", ["reduce_scatter_ring", "all_gather_ring", "all_reduce_ring"])
@pytest.mark.parametrize("n", [1, 3])
def test_workers_hold_their_own_memory(fn, n):
    inputs = _buffers(n, 6, seed=5)
    outputs, _ = getattr(m, fn)(inputs)
    for (i, a), (j, b) in itertools.combinations(enumerate(outputs), 2):
        assert not np.shares_memory(a, b), (
            f"{fn}, N={n}: workers {i} and {j} share one array; each worker must hold its own copy"
        )
    for i, a in enumerate(outputs):
        for j, x in enumerate(inputs):
            assert not np.shares_memory(a, x), (
                f"{fn}, N={n}: the result of worker {i} is a view of the caller's input {j}; return copies"
            )
