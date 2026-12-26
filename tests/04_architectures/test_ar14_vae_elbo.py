import math

import torch
import torch.nn.functional as F
from torch.distributions import Bernoulli, Normal, kl_divergence

from gymlib.loader import load_for

m = load_for(__file__)


def reference_kl(mu, logvar):
    return kl_divergence(Normal(mu, torch.exp(0.5 * logvar)), Normal(0.0, 1.0)).sum(-1)


def binary_dataset(n=128, dim=16, n_protos=4, flip=0.05, seed=0):
    """Noisy copies of a few random binary prototypes."""
    g = torch.Generator().manual_seed(seed)
    protos = (torch.rand(n_protos, dim, generator=g) < 0.5).float()
    x = protos[torch.randint(0, n_protos, (n,), generator=g)]
    flips = (torch.rand(n, dim, generator=g) < flip).float()
    return (x + flips) % 2


# ----------------------------------------------------------------------------- KL and reparameterisation


def test_kl_docstring_examples():
    torch.testing.assert_close(m.gaussian_kl(torch.zeros(1, 3), torch.zeros(1, 3)), torch.tensor([0.0]))
    torch.testing.assert_close(m.gaussian_kl(torch.tensor([[1.0]]), torch.tensor([[0.0]])), torch.tensor([0.5]))


def test_kl_matches_torch_distributions():
    g = torch.Generator().manual_seed(0)
    mu = torch.randn(6, 5, generator=g)
    logvar = torch.randn(6, 5, generator=g)
    got = m.gaussian_kl(mu, logvar)
    assert got.shape == (6,), f"KL must be summed over latent dims -> (B,), got {tuple(got.shape)}"
    torch.testing.assert_close(got, reference_kl(mu, logvar), atol=1e-5, rtol=1e-5)
    assert (got > 0).all()


def test_reparameterize_formula_and_gradients():
    mu = torch.tensor([[1.0, 2.0]], requires_grad=True)
    logvar = torch.tensor([[0.0, math.log(4.0)]], requires_grad=True)
    eps = torch.tensor([[1.0, 1.0]])
    z = m.reparameterize(mu, logvar, eps)
    torch.testing.assert_close(z, torch.tensor([[2.0, 4.0]]))
    w = torch.tensor([[3.0, -1.0]])
    (z * w).sum().backward()
    torch.testing.assert_close(mu.grad, w, msg="dz/dmu must be 1 (the sample is a deterministic function of mu)")
    std = torch.exp(0.5 * logvar.detach())
    torch.testing.assert_close(logvar.grad, w * 0.5 * std * eps, msg="dz/dlogvar must be 0.5 * std * eps")


def test_reparameterize_samples_have_the_right_moments():
    n = 20_000
    mu = torch.tensor([1.0, -2.0]).expand(n, 2)
    logvar = torch.tensor([0.0, math.log(4.0)]).expand(n, 2)
    z = m.reparameterize(mu, logvar)
    torch.testing.assert_close(z.mean(0), torch.tensor([1.0, -2.0]), atol=0.06, rtol=0)
    torch.testing.assert_close(z.std(0), torch.tensor([1.0, 2.0]), atol=0.06, rtol=0,
                               msg="std must be exp(logvar / 2), not exp(logvar)")


# ----------------------------------------------------------------------------- model and loss


def test_vae_shapes():
    torch.manual_seed(0)
    vae = m.VAE(16, 32, 3)
    x = binary_dataset(n=5)
    mu, logvar = vae.encode(x)
    assert mu.shape == (5, 3) and logvar.shape == (5, 3)
    assert vae.decode(mu).shape == (5, 16)
    logits, mu2, logvar2 = vae(x)
    assert logits.shape == (5, 16) and mu2.shape == (5, 3) and logvar2.shape == (5, 3)
    torch.testing.assert_close(mu2, mu)


def test_negative_elbo_matches_distributions():
    g = torch.Generator().manual_seed(0)
    x = binary_dataset(n=6)
    logits = 3 * torch.randn(6, 16, generator=g)
    mu, logvar = torch.randn(6, 4, generator=g), torch.randn(6, 4, generator=g)
    recon = -Bernoulli(logits=logits).log_prob(x).sum(-1)  # (B,), summed over pixels
    want = (recon + reference_kl(mu, logvar)).mean()
    got = m.negative_elbo(x, logits, mu, logvar)
    assert got.shape == (), "the loss must be a scalar"
    torch.testing.assert_close(got, want, atol=1e-4, rtol=1e-5,
                               msg="sum BCE over pixels and KL over latents, then mean over the batch")


def test_negative_elbo_is_stable_for_extreme_logits():
    x = torch.tensor([[1.0, 0.0]])
    logits = torch.tensor([[-200.0, 200.0]])  # confidently wrong: sigmoid saturates to exactly 0 / 1
    loss = m.negative_elbo(x, logits, torch.zeros(1, 2), torch.zeros(1, 2))
    torch.testing.assert_close(loss, torch.tensor(400.0), msg="use BCE on logits, not sigmoid + log")


def test_gradient_flows_through_the_sample_to_the_encoder():
    torch.manual_seed(0)
    vae = m.VAE(16, 32, 3)
    x = binary_dataset(n=8)
    logits, mu, logvar = vae(x)
    # reconstruction term only: the encoder can only get this gradient through z = mu + std * eps
    F.binary_cross_entropy_with_logits(logits, x, reduction="sum").backward()
    for name, p in vae.named_parameters():
        assert p.grad is not None and p.grad.abs().sum() > 0, (
            f"no reconstruction gradient reached {name}: is the sample detached or drawn with torch.normal?"
        )


def test_training_decreases_the_negative_elbo():
    torch.manual_seed(0)
    x = binary_dataset()
    vae = m.VAE(16, 32, 2)
    opt = torch.optim.Adam(vae.parameters(), lr=1e-2)

    def evaluate():
        torch.manual_seed(123)
        with torch.no_grad():
            return sum(m.negative_elbo(x, *vae(x)).item() for _ in range(5)) / 5

    before = evaluate()
    for _ in range(300):
        loss = m.negative_elbo(x, *vae(x))
        opt.zero_grad()
        loss.backward()
        opt.step()
    after = evaluate()
    assert after < 0.6 * before, f"-ELBO went from {before:.2f} to {after:.2f}; expected a clear decrease"
