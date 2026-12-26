import pytest
import torch
import torch.nn as nn
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


def rand(*shape, seed=0):
    return torch.randn(*shape, generator=torch.Generator().manual_seed(seed))


# ----------------------------------------------------------------- RMSNorm


def test_rmsnorm_docstring_example():
    got = m.RMSNorm(3)(torch.tensor([3.0, 4.0, 0.0]))
    torch.testing.assert_close(got, torch.tensor([1.0392, 1.3856, 0.0]), atol=1e-4, rtol=1e-4)


def test_rmsnorm_parameters():
    norm = m.RMSNorm(16)
    params = dict(norm.named_parameters())
    assert list(params) == ["weight"], f"RMSNorm must have exactly one parameter named 'weight', got {list(params)}"
    assert params["weight"].shape == (16,) and torch.all(params["weight"] == 1), "weight must be ones of shape (dim,)"


@pytest.mark.parametrize("eps", [1e-6, 1e-5])
def test_rmsnorm_matches_pytorch(eps):
    norm = m.RMSNorm(16, eps=eps)
    with torch.no_grad():
        norm.weight.copy_(rand(16, seed=1))
    ref = nn.RMSNorm(16, eps=eps)
    with torch.no_grad():
        ref.weight.copy_(norm.weight)
    x = 3 * rand(2, 5, 16, seed=2) + 1  # non-zero mean: LayerNorm would give a different answer
    torch.testing.assert_close(norm(x), ref(x), atol=1e-5, rtol=1e-5)


def test_rmsnorm_eps_goes_inside_the_sqrt():
    # Tiny activations with a big eps: x / sqrt(ms + eps) and x / (sqrt(ms) + eps) differ a lot.
    eps = 1e-2
    norm, ref = m.RMSNorm(8, eps=eps), nn.RMSNorm(8, eps=eps)
    x = 1e-2 * rand(3, 8, seed=3)
    torch.testing.assert_close(norm(x), ref(x), atol=1e-6, rtol=1e-5,
                               msg="eps must be added to mean(x^2) inside the sqrt")


def test_rmsnorm_is_scale_invariant():
    norm = m.RMSNorm(32, eps=1e-8)
    x = rand(4, 32, seed=4)
    torch.testing.assert_close(norm(7.5 * x), norm(x), atol=1e-5, rtol=1e-5)
    torch.testing.assert_close(norm(x).pow(2).mean(-1), torch.ones(4), atol=1e-4, rtol=1e-4,
                               msg="with weight = 1 the output must have unit root-mean-square")


# ----------------------------------------------------------------- SwiGLU


def test_swiglu_layers():
    ffn = m.SwiGLU(16, 40)
    for name, shape in (("w1", (40, 16)), ("w3", (40, 16)), ("w2", (16, 40))):
        layer = getattr(ffn, name)
        assert isinstance(layer, nn.Linear), f"{name} must be an nn.Linear"
        assert layer.weight.shape == shape, f"{name}.weight shape {tuple(layer.weight.shape)}, expected {shape}"
        assert layer.bias is None, f"{name} must have no bias"
    assert sum(p.numel() for p in ffn.parameters()) == 3 * 16 * 40


def test_swiglu_matches_reference():
    torch.manual_seed(0)
    ffn = m.SwiGLU(16, 40)
    x = rand(2, 5, 16, seed=5)
    w1, w2, w3 = ffn.w1.weight, ffn.w2.weight, ffn.w3.weight
    want = F.linear(F.silu(F.linear(x, w1)) * F.linear(x, w3), w2)  # silu on the gate w1 only
    out = ffn(x)
    assert out.shape == (2, 5, 16)
    torch.testing.assert_close(out, want, atol=1e-5, rtol=1e-5, msg="expected w2(silu(w1 x) * w3 x)")


def test_swiglu_gradients_reach_all_weights():
    ffn = m.SwiGLU(8, 12)
    ffn(rand(4, 8, seed=6)).pow(2).sum().backward()
    for name in ("w1", "w2", "w3"):
        g = getattr(ffn, name).weight.grad
        assert g is not None and g.abs().sum() > 0, f"no gradient reached {name}"


# ----------------------------------------------------------------- hidden-size rule


@pytest.mark.parametrize(
    "args,want",
    [
        ((4096,), 11008),  # Llama 2 7B
        ((5120,), 13824),  # Llama 2 13B
        ((8192, 4096, 1.3), 28672),  # Llama 2 70B
        ((4096, 1024, 1.3), 14336),  # Llama 3 8B (also Mistral 7B's hidden size)
    ],
)
def test_llama_hidden_dim_known_models(args, want):
    got = m.llama_hidden_dim(*args)
    assert got == want, f"llama_hidden_dim{args} = {got}, expected {want}"


def test_llama_hidden_dim_rounds_up_to_the_multiple():
    for dim in range(8, 300, 7):
        for mult in (1, 8, 32, 64):
            h = int(2 * 4 * dim / 3)
            want = next(c for c in range(h, h + mult + 1) if c % mult == 0)  # smallest multiple >= h
            got = m.llama_hidden_dim(dim, multiple_of=mult)
            assert got == want, f"llama_hidden_dim({dim}, multiple_of={mult}) = {got}, expected {want}"
