import torch
import torch.nn as nn
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)

B, T, D, H = 2, 5, 12, 3  # non-square on purpose: T != D != H, d_head = 4


def make(d_model=D, n_heads=H, seed=0):
    torch.manual_seed(seed)
    return m.MultiHeadSelfAttention(d_model, n_heads)


def reference(mha, x, mask=None):
    """Same projections, heads split the nn.MultiheadAttention way, attention by PyTorch."""
    b, t, d = x.shape
    h = mha.n_heads

    def split(z):
        return z.view(b, t, h, d // h).transpose(1, 2)

    q, k, v = split(mha.q_proj(x)), split(mha.k_proj(x)), split(mha.v_proj(x))
    out = F.scaled_dot_product_attention(q, k, v, attn_mask=mask)
    return mha.out_proj(out.transpose(1, 2).reshape(b, t, d))


def causal(t):
    return torch.tril(torch.ones(t, t, dtype=torch.bool))


def test_output_shape():
    out = make()(torch.randn(B, T, D))
    assert out.shape == (B, T, D), f"output shape {tuple(out.shape)}, expected {(B, T, D)}"


def test_matches_sdpa_without_mask():
    mha, x = make(), torch.randn(B, T, D)
    torch.testing.assert_close(mha(x), reference(mha, x), atol=1e-5, rtol=1e-5)


def test_matches_sdpa_with_causal_mask():
    mha, x = make(), torch.randn(B, T, D)
    mask = causal(T)
    torch.testing.assert_close(mha(x, mask), reference(mha, x, mask), atol=1e-5, rtol=1e-5)


def test_matches_sdpa_with_key_padding_mask():
    mha, x = make(), torch.randn(B, T, D)
    mask = torch.ones(B, 1, 1, T, dtype=torch.bool)
    mask[1, ..., -2:] = False  # the second sequence has 2 padding tokens at the end
    torch.testing.assert_close(mha(x, mask), reference(mha, x, mask), atol=1e-5, rtol=1e-5)


def test_matches_nn_multihead_attention():
    mha, x = make(), torch.randn(B, T, D)
    ref = nn.MultiheadAttention(D, H, batch_first=True)
    with torch.no_grad():
        ref.in_proj_weight.copy_(torch.cat([mha.q_proj.weight, mha.k_proj.weight, mha.v_proj.weight]))
        ref.in_proj_bias.copy_(torch.cat([mha.q_proj.bias, mha.k_proj.bias, mha.v_proj.bias]))
        ref.out_proj.weight.copy_(mha.out_proj.weight)
        ref.out_proj.bias.copy_(mha.out_proj.bias)
    # nn.MultiheadAttention's bool mask uses the opposite convention: True = blocked.
    want, _ = ref(x, x, x, attn_mask=~causal(T), need_weights=False)
    torch.testing.assert_close(mha(x, causal(T)), want, atol=1e-5, rtol=1e-5)


def test_causal_mask_blocks_the_future():
    mha, x = make(), torch.randn(B, T, D)
    x2 = x.clone()
    x2[:, -1] += 3.0  # change only the last token
    out, out2 = mha(x, causal(T)), mha(x2, causal(T))
    torch.testing.assert_close(
        out[:, :-1], out2[:, :-1], atol=1e-5, rtol=1e-5,
        msg="with a causal mask, changing the last token must not change outputs at earlier positions",
    )


def test_constant_values_are_returned_unchanged():
    # If v_proj outputs the same vector c at every position, any valid attention (rows summing to one)
    # returns c for every query, so the output is out_proj(c) everywhere, with or without a mask.
    mha, x = make(), torch.randn(B, T, D)
    c = torch.randn(D)
    with torch.no_grad():
        mha.v_proj.weight.zero_()
        mha.v_proj.bias.copy_(c)
    want = mha.out_proj(c).expand(B, T, D)
    torch.testing.assert_close(mha(x), want, atol=1e-5, rtol=1e-5)
    torch.testing.assert_close(mha(x, causal(T)), want, atol=1e-5, rtol=1e-5)


def test_single_token_is_a_projection_of_its_value():
    mha, x = make(), torch.randn(B, 1, D)
    torch.testing.assert_close(mha(x), mha.out_proj(mha.v_proj(x)), atol=1e-5, rtol=1e-5)


def test_other_head_counts():
    for d_model, n_heads in [(8, 1), (8, 2), (16, 8)]:
        mha, x = make(d_model, n_heads), torch.randn(3, 4, d_model)
        mask = causal(4)
        torch.testing.assert_close(
            mha(x, mask), reference(mha, x, mask), atol=1e-5, rtol=1e-5,
            msg=f"d_model={d_model}, n_heads={n_heads}",
        )
