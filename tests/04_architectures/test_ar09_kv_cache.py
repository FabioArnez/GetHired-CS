import pytest
import torch
import torch.nn as nn

from gymlib.loader import load_for

m = load_for(__file__)

D, H = 32, 4
DH = D // H


def make(d=D, h=H):
    torch.manual_seed(0)
    return m.CachedSelfAttention(d, h)


def rand(*shape, seed=0):
    return torch.randn(*shape, generator=torch.Generator().manual_seed(seed))


def causal_reference(attn, x):
    """nn.MultiheadAttention with the same weights and a causal mask (True = BLOCKED in nn.MHA)."""
    ref = nn.MultiheadAttention(D, H, bias=False, batch_first=True)
    with torch.no_grad():
        ref.in_proj_weight.copy_(torch.cat([attn.q_proj.weight, attn.k_proj.weight, attn.v_proj.weight]))
        ref.out_proj.weight.copy_(attn.out_proj.weight)
    T = x.shape[1]
    return ref(x, x, x, attn_mask=torch.ones(T, T, dtype=torch.bool).triu(1), need_weights=False)[0]


def run_in_chunks(attn, x, sizes):
    """Feed x in consecutive chunks of the given sizes, threading the cache through."""
    assert sum(sizes) == x.shape[1]
    outs, cache, start = [], None, 0
    for n in sizes:
        out, cache = attn(x[:, start : start + n], cache)
        assert out.shape == (x.shape[0], n, D), f"chunk of {n} tokens gave output {tuple(out.shape)}"
        outs.append(out)
        start += n
    return torch.cat(outs, dim=1), cache


def test_projections():
    attn = make()
    for name in ("q_proj", "k_proj", "v_proj", "out_proj"):
        layer = getattr(attn, name)
        assert isinstance(layer, nn.Linear) and layer.weight.shape == (D, D) and layer.bias is None, name


def test_full_forward_is_causal_attention():
    attn = make()
    x = rand(2, 7, D, seed=1)
    out, cache = attn(x)
    assert out.shape == (2, 7, D)
    torch.testing.assert_close(out, causal_reference(attn, x), atol=1e-5, rtol=1e-5)
    k, v = cache
    assert k.shape == (2, H, 7, DH) and v.shape == (2, H, 7, DH), (
        f"cache shapes {tuple(k.shape)}, {tuple(v.shape)}; expected (B, H, T, Dh) = (2, {H}, 7, {DH})"
    )


def test_token_by_token_equals_full_forward():
    attn = make()
    x = rand(2, 8, D, seed=2)
    full, full_cache = attn(x)
    inc, inc_cache = run_in_chunks(attn, x, [1] * 8)
    torch.testing.assert_close(inc, full, atol=1e-5, rtol=1e-5,
                               msg="decoding one token at a time must match the full forward (mask during decode?)")
    torch.testing.assert_close(inc_cache[0], full_cache[0], msg="cached keys differ from a full forward")
    torch.testing.assert_close(inc_cache[1], full_cache[1], msg="cached values differ from a full forward")


def test_prefill_then_single_tokens():
    attn = make()
    x = rand(1, 9, D, seed=3)
    full, _ = attn(x)
    inc, cache = run_in_chunks(attn, x, [5, 1, 1, 1, 1])
    torch.testing.assert_close(inc, full, atol=1e-5, rtol=1e-5, msg="prefill of 5 then 4 single steps != full forward")
    got = tuple(cache[0].shape)
    want = (1, H, 9, DH)
    assert got == want, f"after 9 tokens the cache must hold 9 positions: got {got}, expected {want}"


@pytest.mark.parametrize("sizes", [[3, 4, 2], [2, 2, 2, 3], [1, 6, 1, 1]])
def test_chunked_prefill(sizes):
    # Several new tokens with a non-empty cache: needs the bottom-right aligned causal mask.
    attn = make()
    x = rand(2, sum(sizes), D, seed=4)
    full, _ = attn(x)
    inc, _ = run_in_chunks(attn, x, sizes)
    torch.testing.assert_close(inc, full, atol=1e-5, rtol=1e-5, msg=f"chunks {sizes} != full forward")


def test_cache_is_not_modified_and_can_be_reused():
    # Two different continuations of the same prefix (as in beam search) from the same cache.
    attn = make()
    prefix, a, b = rand(1, 4, D, seed=5), rand(1, 1, D, seed=6), rand(1, 1, D, seed=7)
    _, cache = attn(prefix)
    k_before, v_before = cache[0].clone(), cache[1].clone()
    out_a, _ = attn(a, cache)
    out_b, _ = attn(b, cache)
    assert cache[0].shape == (1, H, 4, DH), "the input cache must not grow in place"
    torch.testing.assert_close(cache[0], k_before, msg="the input cache was modified")
    torch.testing.assert_close(cache[1], v_before, msg="the input cache was modified")
    full_a, _ = attn(torch.cat([prefix, a], dim=1))
    full_b, _ = attn(torch.cat([prefix, b], dim=1))
    torch.testing.assert_close(out_a, full_a[:, -1:], atol=1e-5, rtol=1e-5)
    torch.testing.assert_close(out_b, full_b[:, -1:], atol=1e-5, rtol=1e-5)


def test_new_token_sees_the_whole_cache():
    # The last token's output must change if an early (cached) token changes.
    attn = make()
    x = rand(1, 5, D, seed=8)
    _, cache1 = attn(x[:, :4])
    x2 = x.clone()
    x2[:, 0] += rand(D, seed=9)
    _, cache2 = attn(x2[:, :4])
    o1, _ = attn(x[:, 4:], cache1)
    o2, _ = attn(x2[:, 4:], cache2)
    assert not torch.allclose(o1, o2), "the new token ignored the first cached token"


@pytest.mark.parametrize(
    "args,want",
    [
        ((32, 32, 128, 4096), 2 * 1024**3),  # Llama-2-7B-like, fp16, 1 sequence: 2 GiB
        ((32, 8, 128, 4096), 512 * 1024**2),  # Mistral-7B-like (GQA, 8 KV heads): 512 MiB
        ((32, 32, 128, 4096, 32), 64 * 1024**3),  # batch of 32: 64 GiB
        ((2, 4, 8, 10, 3, 4), 2 * 2 * 4 * 8 * 10 * 3 * 4),
    ],
)
def test_kv_cache_bytes(args, want):
    got = m.kv_cache_bytes(*args)
    assert got == want, f"kv_cache_bytes{args} = {got}, expected {want}"


def test_kv_cache_bytes_matches_real_tensors():
    attn = make()
    n_layers, B, T = 3, 2, 6
    caches = [attn(rand(B, T, D, seed=10 + i))[1] for i in range(n_layers)]  # pretend 3 layers
    real = sum(t.numel() * t.element_size() for c in caches for t in c)
    got = m.kv_cache_bytes(n_layers, H, DH, T, batch_size=B, bytes_per_elem=4)
    assert got == real, f"kv_cache_bytes gives {got} bytes, the actual fp32 cache tensors use {real}"
