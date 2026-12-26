import math

import pytest
import torch

from gymlib.loader import load_for

m = load_for(__file__)

INF = float("inf")
PROBS = [0.5, 0.3, 0.15, 0.05]


def kept(filtered: torch.Tensor) -> list[set[int]]:
    """Indices that survived the filter (finite logits), one set per row."""
    return [set(torch.nonzero(torch.isfinite(row)).flatten().tolist()) for row in filtered]


def log_probs(*rows):
    return torch.log(torch.tensor(rows, dtype=torch.float32))


def frequencies(samples: torch.Tensor, V: int) -> torch.Tensor:
    return torch.bincount(samples, minlength=V).float() / samples.numel()


def brute_top_p(row: list[float], p: float) -> set[int]:
    """Plain-Python nucleus: smallest prefix by probability with mass >= p, then keep ties."""
    mx = max(row)
    exps = [math.exp(v - mx) for v in row]
    total = sum(exps)
    order = sorted(range(len(row)), key=lambda i: -row[i])
    mass, n = 0.0, 0
    for i in order:
        n += 1
        mass += exps[i] / total
        if mass >= p:
            break
    threshold = row[order[n - 1]]
    return {i for i, v in enumerate(row) if v >= threshold}


# ----------------------------------------------------------------------------- top-k


def test_top_k_docstring_example():
    logits = torch.tensor([[1.0, 3.0, 2.0, 0.0]])
    want = torch.tensor([[-INF, 3.0, 2.0, -INF]])
    torch.testing.assert_close(m.top_k_filter(logits, 2), want)


def test_top_k_per_row():
    logits = torch.tensor([[1.0, 3.0, 2.0, 0.0], [0.0, -1.0, 5.0, 4.0]])
    out = m.top_k_filter(logits, 2)
    assert kept(out) == [{1, 2}, {2, 3}], f"kept {kept(out)}, expected [{{1, 2}}, {{2, 3}}] (each row separately)"
    finite = torch.isfinite(out)
    torch.testing.assert_close(out[finite], logits[finite], msg="kept logits must be unchanged")
    assert (out[~finite] == -INF).all(), "filtered entries must be -inf"
    assert kept(m.top_k_filter(logits, 1)) == [{1}, {2}], "k = 1 keeps only the argmax"


@pytest.mark.parametrize("k", [4, 10])
def test_top_k_large_k_is_a_no_op(k):
    logits = torch.randn(3, 4)
    torch.testing.assert_close(m.top_k_filter(logits, k), logits)


def test_top_k_ties_at_the_boundary_are_kept():
    logits = torch.tensor([[1.0, 2.0, 2.0, 0.0]])
    assert kept(m.top_k_filter(logits, 1)) == [{1, 2}], "tie with the k-th value: keep every tied entry"
    assert kept(m.top_k_filter(logits, 3)) == [{0, 1, 2}]


def test_top_k_random_matches_torch_topk():
    g = torch.Generator().manual_seed(0)
    logits = torch.randn(6, 20, generator=g)
    for k in (1, 3, 7):
        want = [set(r.tolist()) for r in torch.topk(logits, k, dim=-1).indices]
        assert kept(m.top_k_filter(logits, k)) == want, f"k={k}"


def test_top_k_does_not_modify_input():
    logits = torch.randn(2, 6)
    before = logits.clone()
    m.top_k_filter(logits, 2)
    torch.testing.assert_close(logits, before, msg="top_k_filter modified its input in place")


# ----------------------------------------------------------------------------- top-p


@pytest.mark.parametrize(
    "p, want",
    [(0.1, {1}), (0.7, {1, 3}), (0.85, {1, 3, 0}), (0.99, {0, 1, 2, 3})],
)
def test_top_p_hand_checked(p, want):
    # token 1: 0.5, token 3: 0.3, token 0: 0.15, token 2: 0.05 (scrambled so that sorting matters)
    logits = log_probs([0.15, 0.5, 0.05, 0.3])
    out = m.top_p_filter(logits, p)
    assert kept(out) == [want], f"top_p_filter(p={p}) kept {kept(out)[0]}, expected {want}"
    finite = torch.isfinite(out)
    torch.testing.assert_close(out[finite], logits[finite], msg="kept logits must be unchanged")


def test_top_p_adapts_to_each_row():
    peaked = [0.94, 0.03, 0.02, 0.01]
    flat = [0.28, 0.26, 0.24, 0.22]
    out = m.top_p_filter(log_probs(peaked, flat), 0.9)
    assert kept(out) == [{0}, {0, 1, 2, 3}], (
        f"kept {kept(out)}: a peaked row needs 1 token to reach p = 0.9, a flat row needs all 4"
    )


def test_top_p_ties_keep_all_tied_tokens():
    logits = log_probs([0.4, 0.2, 0.2, 0.2])
    assert kept(m.top_p_filter(logits, 0.5)) == [{0, 1, 2, 3}], "tied with the last kept token -> kept"
    assert kept(m.top_p_filter(logits, 0.3)) == [{0}]


def test_top_p_always_keeps_the_top_token():
    logits = log_probs([0.2, 0.5, 0.3])
    assert kept(m.top_p_filter(logits, 1e-6)) == [{1}]
    assert kept(m.top_p_filter(logits, 0.0)) == [{1}], "p = 0 must still keep the most likely token"


def test_top_p_one_is_a_no_op_and_respects_existing_minus_inf():
    logits = torch.randn(3, 5)
    torch.testing.assert_close(m.top_p_filter(logits, 1.0), logits)
    already = torch.tensor([[2.0, -INF, 1.0, -INF, 0.5]])
    out = m.top_p_filter(already, 0.999)
    assert kept(out) == [{0, 2, 4}], "entries that are already -inf must stay -inf"


def test_top_p_random_matches_brute_force():
    g = torch.Generator().manual_seed(1)
    logits = 2.0 * torch.randn(8, 12, generator=g)
    for p in (0.3, 0.6, 0.9):
        want = [brute_top_p(row, p) for row in logits.tolist()]
        got = kept(m.top_p_filter(logits, p))
        assert got == want, f"p={p}: kept {got}, expected {want}"


def test_top_p_does_not_modify_input():
    logits = torch.randn(2, 6)
    before = logits.clone()
    m.top_p_filter(logits, 0.5)
    torch.testing.assert_close(logits, before, msg="top_p_filter modified its input in place")


# ----------------------------------------------------------------------------- sample_next

N = 20_000  # rows sampled at once; frequency std <= 0.0036, tolerances below are > 4 std


def sample_freqs(**kwargs):
    logits = log_probs(PROBS).expand(N, -1)
    g = torch.Generator().manual_seed(0)
    out = m.sample_next(logits, generator=g, **kwargs)
    assert out.shape == (N,) and out.dtype == torch.int64, f"expected shape ({N},) int64, got {out.shape} {out.dtype}"
    return frequencies(out, len(PROBS))


def assert_freqs(got, want, tol=0.015, what=""):
    want = torch.tensor(want, dtype=torch.float32)
    assert torch.allclose(got, want, atol=tol), f"{what}: frequencies {got.tolist()}, expected about {want.tolist()}"


def test_greedy_is_argmax_and_deterministic():
    logits = torch.randn(16, 10)
    want = logits.argmax(-1)
    assert torch.equal(m.sample_next(logits, temperature=0.0), want)
    assert torch.equal(m.sample_next(logits, temperature=0.0, top_k=3, top_p=0.5), want)
    assert torch.equal(m.sample_next(torch.tensor([[1.0, 3.0, 2.0, 0.0]]), temperature=0), torch.tensor([1]))


def test_temperature_one_matches_model_probabilities():
    assert_freqs(sample_freqs(temperature=1.0), PROBS, what="temperature 1")


def test_top_k_sampling_frequencies():
    f = sample_freqs(top_k=2)
    assert f[2] == 0 and f[3] == 0, f"tokens outside the top-2 were sampled: {f.tolist()}"
    assert_freqs(f, [0.5 / 0.8, 0.3 / 0.8, 0.0, 0.0], what="top_k=2 (renormalised)")


def test_top_p_sampling_frequencies():
    f = sample_freqs(top_p=0.85)
    assert f[3] == 0, f"token 3 is outside the 0.85-nucleus but was sampled: {f.tolist()}"
    assert_freqs(f, [0.5 / 0.95, 0.3 / 0.95, 0.15 / 0.95, 0.0], what="top_p=0.85 (renormalised)")


@pytest.mark.parametrize("T", [0.5, 100.0])
def test_temperature_sharpens_and_flattens(T):
    w = [q ** (1.0 / T) for q in PROBS]  # softmax(log p / T) = p^(1/T) / sum
    want = [x / sum(w) for x in w]
    assert_freqs(sample_freqs(temperature=T), want, tol=0.02, what=f"temperature {T}")


def test_temperature_is_applied_before_top_p():
    # tempered probs at T=2 are about [0.38, 0.29, 0.21, 0.12] -> the 0.7-nucleus has THREE tokens
    # (with top-p before temperature it would have only two, and token 2 would never appear)
    w = [q**0.5 for q in PROBS]
    nucleus = w[:3]
    want = [x / sum(nucleus) for x in nucleus] + [0.0]
    assert_freqs(sample_freqs(temperature=2.0, top_p=0.7), want, tol=0.02, what="temperature 2 then top_p 0.7")


def test_generator_makes_sampling_reproducible():
    logits = torch.randn(1000, 7)
    a = m.sample_next(logits, generator=torch.Generator().manual_seed(123))
    b = m.sample_next(logits, generator=torch.Generator().manual_seed(123))
    c = m.sample_next(logits, generator=torch.Generator().manual_seed(456))
    assert torch.equal(a, b), "same generator seed must give the same samples (pass generator= to multinomial)"
    assert not torch.equal(a, c), "different seeds gave identical samples: is the generator used?"


# ----------------------------------------------------------------------------- generate


def bigram_model(V=5, seed=0):
    table = torch.randn(V, V, generator=torch.Generator().manual_seed(seed))
    calls = []

    def step_fn(tokens):
        calls.append(tuple(tokens.shape))
        return table[tokens[:, -1]]  # logits depend on the last token only

    return table, step_fn, calls


def test_generate_greedy_follows_the_argmax_chain():
    table, step_fn, calls = bigram_model()
    prompt = torch.tensor([[0, 2], [4, 1]])
    out = m.generate(step_fn, prompt, max_new_tokens=6, temperature=0.0)
    assert out.shape == (2, 8) and out.dtype == torch.int64, f"got {tuple(out.shape)} {out.dtype}, expected (2, 8) int64"
    assert torch.equal(out[:, :2], prompt), "the prompt must be kept at the front"
    want = prompt.tolist()
    for row in want:
        for _ in range(6):
            row.append(int(table[row[-1]].argmax()))
    assert out.tolist() == want, f"got {out.tolist()}, expected {want}"
    assert calls == [(2, t) for t in range(2, 8)], f"step_fn must see the growing sequence; saw shapes {calls}"


def test_generate_zero_new_tokens_returns_prompt():
    _, step_fn, _ = bigram_model()
    prompt = torch.tensor([[3, 1, 4]])
    assert torch.equal(m.generate(step_fn, prompt, max_new_tokens=0), prompt)


def test_generate_sampling_is_reproducible_and_top_k_1_is_greedy():
    _, step_fn, _ = bigram_model(V=6, seed=1)
    prompt = torch.zeros(4, 1, dtype=torch.long)
    a = m.generate(step_fn, prompt, 10, generator=torch.Generator().manual_seed(7))
    b = m.generate(step_fn, prompt, 10, generator=torch.Generator().manual_seed(7))
    assert torch.equal(a, b), "same generator seed must give the same continuation"
    greedy = m.generate(step_fn, prompt, 10, temperature=0.0)
    top1 = m.generate(step_fn, prompt, 10, top_k=1, generator=torch.Generator().manual_seed(7))
    assert torch.equal(top1, greedy), "sampling with top_k=1 must equal greedy decoding"


def test_generate_passes_filters_to_the_sampler():
    fixed = log_probs(PROBS)

    def step_fn(tokens):
        return fixed.expand(tokens.shape[0], -1)

    prompt = torch.zeros(2000, 1, dtype=torch.long)
    out = m.generate(step_fn, prompt, 3, top_p=0.7, generator=torch.Generator().manual_seed(0))
    new = out[:, 1:]
    assert set(new.unique().tolist()) == {0, 1}, (
        f"with top_p=0.7 only tokens 0 and 1 can be generated; got {sorted(new.unique().tolist())}"
    )
