import random

from gymlib.loader import load_for

m = load_for(__file__)


class Clock:
    def __init__(self, t=0.0):
        self.t = t

    def __call__(self):
        return self.t


def seq(limiter, times, clock, *args):
    out = []
    for t in times:
        clock.t = t
        out.append(limiter.allow(*args))
    return out


# ---------- Level 1: token bucket ----------

def test_level1_burst_then_deny():
    c = Clock()
    b = m.TokenBucket(3, 1, c)
    assert [b.allow() for _ in range(4)] == [True, True, True, False]


def test_level1_refill_and_cost_example():
    c = Clock()
    b = m.TokenBucket(3, 1, c)
    [b.allow() for _ in range(4)]
    c.t = 2.0
    assert b.allow(2) is True
    assert b.allow() is False


def test_level1_scripted_sequence():
    c = Clock()
    b = m.TokenBucket(2, 2, c)  # 2 tokens/sec
    got = seq(b, [0, 0, 0, 0.25, 0.5, 0.5, 1.0, 1.0, 1.0], c)
    # t=0: T,T,F ; t=.25: 0.5 tokens F ; t=.5: 1 token T, then F ; t=1: 1 token T, F, F
    assert got == [True, True, False, False, True, False, True, False, False]


def test_level1_denied_call_consumes_nothing():
    c = Clock()
    b = m.TokenBucket(5, 1, c)
    assert b.allow(4) is True  # 1 left
    assert b.allow(2) is False  # denied, must not take the 1 token
    assert b.available() == 1.0
    assert b.allow(1) is True


def test_level1_denied_call_still_advances_time():
    c = Clock()
    b = m.TokenBucket(4, 1, c)
    assert b.allow(4) is True
    c.t = 2.0
    assert b.allow(3) is False  # 2 tokens
    c.t = 3.0
    assert b.allow(3) is True  # 3 tokens; would be 5 if the 2 s had been credited twice
    assert b.available() == 0.0


def test_level1_capped_at_capacity():
    c = Clock()
    b = m.TokenBucket(3, 1, c)
    c.t = 1000.0
    assert b.available() == 3.0
    assert [b.allow() for _ in range(4)] == [True, True, True, False]


def test_level1_cost_larger_than_capacity_never_allowed():
    c = Clock()
    b = m.TokenBucket(3, 1, c)
    assert b.allow(4) is False
    c.t = 100.0
    assert b.allow(4) is False
    assert b.allow(3) is True


def test_level1_fractional_refill_and_available():
    c = Clock()
    b = m.TokenBucket(10, 0.5, c)
    assert b.allow(10) is True
    c.t = 3.0
    assert b.available() == 1.5
    assert b.allow(1.5) is True
    assert b.available() == 0.0


def test_level1_starts_full_at_nonzero_start_time():
    c = Clock(1000.0)
    b = m.TokenBucket(2, 1, c)
    assert b.allow(2) is True  # must not have been "refilled" from t=0 or start empty
    assert b.allow() is False


# ---------- Level 2: sliding window log ----------

def test_level2_example():
    c = Clock(2.0)
    w = m.SlidingWindowLog(2, 10, c)
    assert [w.allow(), w.allow(), w.allow()] == [True, True, False]
    c.t = 12.0
    assert w.allow() is True


def test_level2_scripted_boundaries():
    c = Clock()
    w = m.SlidingWindowLog(3, 10, c)
    got = seq(w, [0, 1, 2, 3, 9.5, 10, 10.5, 11, 11.5, 12, 12.5], c)
    # accepted: 0,1,2 ; denied 3, 9.5 ; at 10 the t=0 entry expires exactly -> T (log 1,2,10)
    # 10.5 F ; 11 t=1 expires -> T (2,10,11) ; 11.5 F ; 12 t=2 expires -> T (10,11,12) ; 12.5 F
    assert got == [True, True, True, False, False, True, False, True, False, True, False]


def test_level2_denied_not_recorded():
    c = Clock()
    w = m.SlidingWindowLog(1, 10, c)
    assert seq(w, [0, 5, 9], c) == [True, False, False]
    c.t = 10.0
    assert w.allow() is True  # would be False if the denied calls at 5, 9 had been logged


def test_level2_no_double_burst_at_window_boundary():
    # A fixed-window counter would let 2*limit through around t = window.
    c = Clock()
    w = m.SlidingWindowLog(3, 10, c)
    first = seq(w, [8, 8.5, 9], c)
    second = seq(w, [10, 10.5, 11], c)
    assert first == [True, True, True]
    assert second == [False, False, False]


def test_level2_random_against_brute_force():
    rng = random.Random(3)
    c = Clock()
    w = m.SlidingWindowLog(4, 5, c)
    accepted = []
    t = 0.0
    for _ in range(400):
        t += rng.choice([0, 0.25, 0.5, 1, 2])
        c.t = t
        want = sum(1 for a in accepted if t - 5 < a) < 4
        got = w.allow()
        assert got == want, f"t={t}: got {got}, expected {want}"
        if want:
            accepted.append(t)


def test_level2_large_stream_is_fast():
    c = Clock()
    w = m.SlidingWindowLog(100, 1.0, c)
    n = 0
    for i in range(100_000):
        c.t = i * 0.001
        n += w.allow()
    assert n > 0


# ---------- Level 3: sliding window counter ----------

def test_level3_scripted_estimate():
    c = Clock()
    w = m.SlidingWindowCounter(4, 10, c)
    assert seq(w, [1, 1, 1, 1, 1], c) == [True, True, True, True, False]
    # t=12: frac .2, est = 4*.8 = 3.2 -> 4.2 > 4 deny
    assert seq(w, [12], c) == [False]
    # t=15: est = 2.0. accept (curr 1), est 3 -> accept (curr 2), est 4 -> deny
    assert seq(w, [15, 15, 15], c) == [True, True, False]
    # t=20: new window, prev = 2, frac 0 -> est 2 -> accept, 3 -> accept, 4 -> deny
    assert seq(w, [20, 20, 20], c) == [True, True, False]


def test_level3_previous_window_fully_weighted_at_start():
    c = Clock()
    w = m.SlidingWindowCounter(2, 10, c)
    assert seq(w, [5, 6], c) == [True, True]
    assert seq(w, [10], c) == [False]  # frac 0: estimate = prev = 2, +1 > 2
    assert seq(w, [15], c) == [True]  # frac .5: estimate = 1
    assert seq(w, [15], c) == [False]  # estimate = 1 + 1 = 2


def test_level3_denied_not_counted():
    c = Clock()
    w = m.SlidingWindowCounter(2, 10, c)
    assert seq(w, [0, 1, 2, 3], c) == [True, True, False, False]
    # prev = 2 (not 4). At t=15 (frac .5): estimate = 1.0 -> allowed
    assert seq(w, [15], c) == [True]


def test_level3_idle_window_forgets_history():
    c = Clock()
    w = m.SlidingWindowCounter(2, 10, c)
    assert seq(w, [1, 2], c) == [True, True]
    # window 1 skipped entirely: at t=20 previous window (index 1) has 0 requests
    assert seq(w, [20, 20, 20], c) == [True, True, False]


def test_level3_close_to_exact_log():
    # Approximation should never wildly disagree: its count in any 1-window span is bounded.
    rng = random.Random(5)
    c = Clock()
    w = m.SlidingWindowCounter(5, 10, c)
    acc = []
    t = 0.0
    for _ in range(500):
        t += rng.choice([0.25, 0.5, 1, 3])
        c.t = t
        if w.allow():
            acc.append(t)
    assert len(acc) > 20
    for a in acc:
        in_win = sum(1 for b in acc if a - 10 < b <= a)
        assert in_win <= 5 * 2, "counter should not admit near 2x the limit"


# ---------- Level 4: per-client ----------

def test_level4_clients_are_independent():
    c = Clock()
    k = m.KeyedLimiter(lambda: m.SlidingWindowLog(2, 10, c))
    assert [k.allow("a"), k.allow("a"), k.allow("a")] == [True, True, False]
    assert [k.allow("b"), k.allow("b"), k.allow("b")] == [True, True, False]
    assert k.clients() == 2
    c.t = 10.0
    assert k.allow("a") is True


def test_level4_forwards_args_and_fresh_limiter_per_key():
    c = Clock()
    made = []

    def factory():
        made.append(1)
        return m.TokenBucket(5, 1, c)

    k = m.KeyedLimiter(factory)
    assert k.clients() == 0 and made == []
    assert k.allow("x", 5) is True
    assert k.allow("x", 1) is False
    assert k.allow("y", 3) is True  # y has its own full bucket
    assert k.allow("x", 1) is False
    assert len(made) == 2 and k.clients() == 2
    c.t = 1.0
    assert k.allow("x", 1) is True


def test_level4_works_with_counter_and_hashable_keys():
    c = Clock()
    k = m.KeyedLimiter(lambda: m.SlidingWindowCounter(1, 10, c))
    assert k.allow(("u", 1)) is True
    assert k.allow(("u", 1)) is False
    assert k.allow(("u", 2)) is True
