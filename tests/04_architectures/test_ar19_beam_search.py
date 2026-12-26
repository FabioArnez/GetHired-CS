import math

import pytest
import torch

from gymlib.loader import load_for

m = load_for(__file__)


# ----------------------------------------------------------------------------- toy language models


def lp(length, alpha):
    return ((5 + length) / 6) ** alpha


class ToyLM:
    """Deterministic 'language model': the next-token distribution is a pseudo-random function of the WHOLE
    prefix (not just the last token), so beam search cannot be short-cut. Also checks every call."""

    def __init__(self, V, seed, bos, eos, eos_bias=0.0, scale=1.5):
        self.V, self.seed, self.bos, self.eos, self.eos_bias, self.scale = V, seed, bos, eos, eos_bias, scale
        self.cache = {}
        self.calls = []  # shape of every prefixes tensor it was called with

    def row(self, prefix):
        """(V,) float64 log-probs of the next token after `prefix` (a tuple starting with bos)."""
        if prefix not in self.cache:
            s = self.seed
            for tok in prefix:
                s = (s * 1_000_003 + tok + 1) % 2_147_483_647
            g = torch.Generator().manual_seed(s)
            logits = torch.randn(self.V, generator=g, dtype=torch.float64) * self.scale
            logits[self.eos] += self.eos_bias
            self.cache[prefix] = torch.log_softmax(logits, dim=0)
        return self.cache[prefix]

    def __call__(self, prefixes):
        assert isinstance(prefixes, torch.Tensor) and prefixes.dtype == torch.long and prefixes.dim() == 2, (
            f"step_logprobs expects an (N, t) LongTensor, got "
            f"{getattr(prefixes, 'dtype', type(prefixes))} of shape {tuple(getattr(prefixes, 'shape', ()))}"
        )
        assert prefixes.shape[0] >= 1 and prefixes.shape[1] >= 1, f"empty prefixes {tuple(prefixes.shape)}"
        rows = prefixes.tolist()
        for r in rows:
            assert r[0] == self.bos, f"every prefix must start with bos={self.bos}, got {r}"
            assert self.eos not in r[1:], f"a live prefix must never contain eos={self.eos}, got {r}"
        self.calls.append(tuple(prefixes.shape))
        return torch.stack([self.row(tuple(r)) for r in rows])


class TableLM:
    """The docstring model: bos = 0, eos = 1, V = 3, next-token probabilities looked up by prefix."""

    TABLE = {(0,): [0.05, 0.40, 0.55], (0, 2): [0.05, 0.15, 0.80], (0, 2, 2): [0.05, 0.75, 0.20]}
    DEFAULT = [0.20, 0.50, 0.30]
    V, bos, eos = 3, 0, 1

    def __init__(self):
        self.calls = []

    def row(self, prefix):
        return torch.log(torch.tensor(self.TABLE.get(tuple(prefix), self.DEFAULT), dtype=torch.float64))

    def __call__(self, prefixes):
        assert prefixes.dtype == torch.long and prefixes.dim() == 2, "expected an (N, t) LongTensor"
        self.calls.append(tuple(prefixes.shape))
        return torch.stack([self.row(r) for r in prefixes.tolist()])


# ----------------------------------------------------------------------------- references


def brute_force(lm, max_len, alpha):
    """Every possible output with its score, best first: sequences ending in eos (length <= max_len), and
    sequences of exactly max_len tokens without eos."""
    out = []

    def expand(tokens, raw):
        row = lm.row((lm.bos, *tokens)).tolist()
        for tok in range(lm.V):
            seq, s = tokens + [tok], raw + row[tok]
            if tok == lm.eos:
                out.append((seq, s / lp(len(seq), alpha)))
            elif len(seq) == max_len:
                out.append((seq, s / lp(max_len, alpha)))
            else:
                expand(seq, s)

    expand([], 0.0)
    out.sort(key=lambda h: -h[1])
    return out


def greedy(lm, max_len):
    tokens, raw = [], 0.0
    while len(tokens) < max_len:
        row = lm.row((lm.bos, *tokens))
        tok = int(row.argmax())
        tokens.append(tok)
        raw += float(row[tok])
        if tok == lm.eos:
            break
    return tokens, raw


def reference_beam(lm, beam_size, max_len, alpha):
    """Plain-Python beam search that follows the problem statement line by line."""
    live, finished = [([], 0.0)], []
    for t in range(1, max_len + 1):
        cands = []
        for toks, raw in live:
            row = lm.row((lm.bos, *toks)).tolist()
            cands += [(toks + [tok], raw + row[tok]) for tok in range(lm.V)]
        cands.sort(key=lambda c: -c[1])
        new_live = []
        for rank, (seq, s) in enumerate(cands):
            if seq[-1] == lm.eos:
                if rank < beam_size:
                    finished.append((seq, s / lp(t, alpha)))
            elif len(new_live) < beam_size:
                new_live.append((seq, s))
        live = new_live
        if not live:
            break
        if t == max_len:
            finished += [(seq, s / lp(max_len, alpha)) for seq, s in live]
            break
        if finished and max(f for _, f in finished) >= max(s for _, s in live) / lp(max_len, alpha):
            break
    finished.sort(key=lambda h: -h[1])
    return finished[:beam_size]


def normalise(result, ctx):
    """Check the return type and turn the result into [(list of int, float), ...]."""
    assert isinstance(result, list), f"{ctx}: beam_search must return a list, got {type(result).__name__}"
    out = []
    for item in result:
        assert isinstance(item, tuple) and len(item) == 2, f"{ctx}: each entry must be a (tokens, score) tuple"
        toks, score = item
        out.append(([int(x) for x in toks], float(score)))
    return out


def fmt(hyps):
    return [(t, round(s, 4)) for t, s in hyps]


def assert_same(got, want, ctx):
    got = normalise(got, ctx)
    scores = [s for _, s in got]
    assert scores == sorted(scores, reverse=True), f"{ctx}: result is not sorted best first: {fmt(got)}"
    assert [t for t, _ in got] == [t for t, _ in want], f"{ctx}:\n  got      {fmt(got)}\n  expected {fmt(want)}"
    for (toks, gs), (_, ws) in zip(got, want):
        assert math.isclose(gs, ws, rel_tol=1e-9, abs_tol=1e-9), f"{ctx}: score of {toks} is {gs}, expected {ws}"


# ----------------------------------------------------------------------------- tests


def test_gnmt_length_penalty():
    for alpha in (0.0, 0.6, 1.0, 2.5):
        assert math.isclose(m.gnmt_length_penalty(1, alpha), 1.0), f"lp(1) must be 1 for alpha={alpha}"
    assert math.isclose(m.gnmt_length_penalty(7, 1.0), 2.0), "lp(7, alpha=1) = (5 + 7) / 6 = 2"
    assert math.isclose(m.gnmt_length_penalty(3, 0.5), math.sqrt(8 / 6))
    assert math.isclose(m.gnmt_length_penalty(13, 2.0), 9.0)
    assert math.isclose(m.gnmt_length_penalty(10, 0.0), 1.0), "alpha = 0 means no penalty"


def assert_close_to(got, want, ctx):
    """Compare with the rounded numbers printed in the docstring."""
    got = normalise(got, ctx)
    assert [t for t, _ in got] == [t for t, _ in want], f"{ctx}: got {fmt(got)}, expected {want}"
    for (toks, gs), (_, ws) in zip(got, want):
        assert abs(gs - ws) < 1e-3, f"{ctx}: score of {toks} is {gs:.4f}, expected {ws}"


def test_docstring_examples():
    lm = TableLM()
    got = m.beam_search(lm, bos=0, eos=1, beam_size=3, max_len=3)
    assert_close_to(got, [([1], -0.916), ([2, 2, 1], -1.109), ([2, 2, 2], -2.430)], "beam_size=3, max_len=3")
    assert lm.calls == [(1, 1), (2, 2), (3, 3)], (
        f"step_logprobs was called with shapes {lm.calls}, expected [(1, 1), (2, 2), (3, 3)]: one call per step "
        "on all live prefixes; after step 2 the beam must be refilled to 3 live hypotheses"
    )

    got = m.beam_search(TableLM(), bos=0, eos=1, beam_size=3, max_len=3, length_penalty=1.0)
    assert_close_to(got, [([2, 2, 1], -0.831), ([1], -0.916), ([2, 2, 2], -1.823)], "length_penalty=1.0")

    lm = TableLM()
    got = m.beam_search(lm, bos=0, eos=1, beam_size=3, max_len=5)
    assert_close_to(
        got, [([1], -0.916), ([2, 2, 1], -1.109), ([2, 1], -2.495)], "max_len=5 (early stop drops the live beam)"
    )
    assert len(lm.calls) == 3, f"early stopping should end the search after 3 model calls, made {len(lm.calls)}"


def test_length_penalty_changes_the_winner():
    lm = TableLM()
    short_wins, long_wins = brute_force(lm, 3, 0.0)[0][0], brute_force(lm, 3, 1.0)[0][0]
    assert (short_wins, long_wins) == ([1], [2, 2, 1])  # sanity check of the crafted model itself
    for beam_size in (2, 3, 27):
        best0 = normalise(m.beam_search(TableLM(), 0, 1, beam_size, 3, 0.0), "alpha=0")[0][0]
        best1 = normalise(m.beam_search(TableLM(), 0, 1, beam_size, 3, 1.0), "alpha=1")[0][0]
        assert best0 == [1], f"beam_size={beam_size}, alpha=0: winner {best0}, expected [1] (best raw log-prob)"
        assert best1 == [2, 2, 1], (
            f"beam_size={beam_size}, alpha=1: winner {best1}, expected [2, 2, 1] "
            "(-1.109 / lp(3) = -0.831 beats -0.916 / lp(1))"
        )


@pytest.mark.parametrize("eos_bias", [-3.0, 0.0, 1.0])
def test_beam_size_one_is_greedy(eos_bias):
    for seed in range(12):
        lm = ToyLM(V=5, seed=seed, bos=4, eos=2, eos_bias=eos_bias)
        want_tokens, want_raw = greedy(lm, max_len=5)
        got = normalise(m.beam_search(lm, bos=4, eos=2, beam_size=1, max_len=5), f"seed={seed}")
        assert len(got) == 1 and got[0][0] == want_tokens and math.isclose(got[0][1], want_raw, abs_tol=1e-9), (
            f"seed={seed}, eos_bias={eos_bias}: beam_size=1 returned {fmt(got)}, "
            f"expected greedy [({want_tokens}, {want_raw:.4f})]"
        )


def test_exhaustive_beam_matches_brute_force():
    """With a beam wider than the number of candidates, beam search explores everything, so it must find the
    brute-force optimum, and return exactly the outputs of length <= the step at which it stopped."""
    stopped_early = ran_to_max_len = 0
    for seed in range(6):
        for eos_bias in (-1.0, 0.5, 2.0):
            for alpha in (0.0, 0.6, 1.5):
                lm = ToyLM(V=4, seed=100 + seed, bos=0, eos=3, eos_bias=eos_bias)
                ctx = f"seed={100 + seed}, eos_bias={eos_bias}, alpha={alpha}, beam_size=256, max_len=4"
                got = normalise(m.beam_search(lm, bos=0, eos=3, beam_size=256, max_len=4, length_penalty=alpha), ctx)
                everything = brute_force(lm, 4, alpha)
                assert got, f"{ctx}: empty result"
                assert got[0][0] == everything[0][0], f"{ctx}: best {fmt(got[:1])}, brute force {fmt(everything[:1])}"
                T = max(len(toks) for toks, _ in got)  # the step at which the search stopped
                if T < 4:
                    want = [h for h in everything if len(h[0]) <= T and h[0][-1] == lm.eos]
                    stopped_early += 1
                else:
                    want = everything
                    ran_to_max_len += 1
                assert_same(got, want, ctx)
    assert stopped_early and ran_to_max_len  # the cases above exercise both endings


@pytest.mark.parametrize("beam_size", [2, 3, 5])
@pytest.mark.parametrize("alpha", [0.0, 0.8, 2.0])
def test_matches_reference_on_random_models(beam_size, alpha):
    for seed in range(8):
        for V, max_len, eos_bias in ((4, 5, 0.0), (6, 4, 1.0), (5, 6, -0.5)):
            lm = ToyLM(V=V, seed=seed, bos=V - 1, eos=1, eos_bias=eos_bias)
            ctx = f"seed={seed}, V={V}, eos_bias={eos_bias}, beam_size={beam_size}, max_len={max_len}, alpha={alpha}"
            got = m.beam_search(lm, bos=V - 1, eos=1, beam_size=beam_size, max_len=max_len, length_penalty=alpha)
            assert_same(got, reference_beam(lm, beam_size, max_len, alpha), ctx)


def test_one_batched_model_call_per_step():
    for seed in range(5):
        lm = ToyLM(V=6, seed=seed, bos=0, eos=5)
        result = m.beam_search(lm, bos=0, eos=5, beam_size=3, max_len=6, length_penalty=0.7)
        steps = [t for _, t in lm.calls]
        assert steps == list(range(1, len(steps) + 1)), (
            f"seed={seed}: prefix lengths per call were {steps}; expected 1, 2, 3, ...: call step_logprobs once "
            "per step with ALL live prefixes stacked as rows"
        )
        assert lm.calls[0] == (1, 1), f"the first call must be on the single prefix [bos], got shape {lm.calls[0]}"
        assert all(n <= 3 for n, _ in lm.calls), f"more rows than beam_size=3 in a call: {lm.calls}"
        assert all(n == 3 for n, _ in lm.calls[1:]), f"the beam must stay full (V=6 is plenty): {lm.calls}"
        assert len(steps) <= 6, f"seed={seed}: {len(steps)} model calls for max_len=6"
        assert len(normalise(result, f"seed={seed}")) >= 1, f"seed={seed}: empty result"


@pytest.mark.parametrize("eos_bias", [0.0, 4.0])  # eos ranks last / second among the 5 first-step tokens
def test_max_len_one(eos_bias):
    lm = ToyLM(V=5, seed=7, bos=0, eos=1, eos_bias=eos_bias)
    row = lm.row((0,)).tolist()
    order = sorted(range(5), key=lambda tok: -row[tok])
    eos_rank = order.index(1)
    non_eos = [tok for tok in order if tok != 1]
    for beam_size in (1, 2, 4):
        got = m.beam_search(lm, bos=0, eos=1, beam_size=beam_size, max_len=1)
        # One step only: [eos] is finished iff it ranks among the first beam_size candidates, and the
        # beam_size best other tokens are the live hypotheses, finished without eos at max_len.
        keep = set(non_eos[:beam_size]) | ({1} if eos_rank < beam_size else set())
        want = [([tok], row[tok]) for tok in order if tok in keep][:beam_size]  # the n-best list
        assert_same(got, want, f"max_len=1, beam_size={beam_size} (eos ranks {eos_rank + 1} of 5)")


def test_rejects_bad_arguments():
    lm = ToyLM(V=4, seed=0, bos=0, eos=1)
    with pytest.raises(ValueError):
        m.beam_search(lm, bos=0, eos=1, beam_size=0, max_len=3)
    with pytest.raises(ValueError):
        m.beam_search(lm, bos=0, eos=1, beam_size=2, max_len=0)
