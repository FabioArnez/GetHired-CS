import pytest
import torch

from gymlib.loader import load_for

m = load_for(__file__)

KEYS = {"total", "policy", "value", "entropy", "clip_fraction", "approx_kl"}


def val(x):
    return float(torch.as_tensor(x).detach())


def reference(new_logp, old_logp, adv, values, returns, entropy, eps, vf, ent):
    ratio = torch.exp(new_logp - old_logp)
    unclipped = ratio * adv
    clipped = torch.clamp(ratio, 1 - eps, 1 + eps) * adv
    policy = -torch.where(unclipped < clipped, unclipped, clipped).mean()
    value = 0.5 * ((values - returns) ** 2).mean()
    entropy = entropy.mean()
    return {
        "total": policy + vf * value - ent * entropy,
        "policy": policy,
        "value": value,
        "entropy": entropy,
        "clip_fraction": ((ratio - 1).abs() > eps).double().mean(),
        "approx_kl": (ratio - 1 - torch.log(ratio)).mean(),
    }


def random_batch(seed, B=64):
    g = torch.Generator().manual_seed(seed)
    old = -torch.rand(B, generator=g, dtype=torch.float64) * 2
    new = old + 0.3 * torch.randn(B, generator=g, dtype=torch.float64)  # ratios roughly in [0.5, 2]
    return dict(
        new_logp=new.requires_grad_(),
        old_logp=old,
        advantages=torch.randn(B, generator=g, dtype=torch.float64),
        values=torch.randn(B, generator=g, dtype=torch.float64, requires_grad=True),
        returns=torch.randn(B, generator=g, dtype=torch.float64),
        entropy=torch.rand(B, generator=g, dtype=torch.float64, requires_grad=True),
    )


def test_matches_formula():
    batch = random_batch(0)
    for eps, vf, ent in ((0.2, 0.5, 0.01), (0.1, 1.0, 0.0), (0.3, 0.25, 0.05)):
        out = m.ppo_loss(**batch, clip_eps=eps, vf_coef=vf, ent_coef=ent)
        assert set(out) == KEYS, f"expected keys {sorted(KEYS)}, got {sorted(out)}"
        want = reference(*batch.values(), eps, vf, ent)
        for k in KEYS:
            got = torch.as_tensor(out[k], dtype=torch.float64)
            assert got.dim() == 0, f"{k} must be a 0-dim tensor"
            torch.testing.assert_close(got, want[k].detach(), msg=f"{k} (clip_eps={eps}, vf={vf}, ent={ent})")


def test_docstring_examples():
    z = torch.zeros(2, requires_grad=True)
    out = m.ppo_loss(z, torch.zeros(2), torch.tensor([1.0, -1.0]), torch.ones(2), torch.ones(2), torch.zeros(2))
    for k in KEYS:
        assert val(out[k]) == pytest.approx(0.0, abs=1e-7), f"new == old, values == returns, entropy = 0: {k} = {val(out[k])}"

    new = torch.log(torch.tensor([1.5])).requires_grad_()  # ratio 1.5 with old_logp = 0
    out = m.ppo_loss(new, torch.zeros(1), torch.tensor([2.0]), torch.zeros(1), torch.zeros(1), torch.zeros(1))
    assert val(out["policy"]) == pytest.approx(-2.4), "min(1.5 * 2, 1.2 * 2) = 2.4, policy = -2.4"
    out["policy"].backward()
    assert new.grad.abs().item() == 0.0, "A > 0 and ratio > 1 + eps: the gradient must be exactly zero"


def test_gradient_zero_only_on_the_relevant_clipped_side():
    eps = 0.2
    ratio = torch.tensor([1.5, 0.5, 1.5, 0.5, 1.1, 0.9], dtype=torch.float64)
    adv = torch.tensor([1.0, -1.0, -1.0, 1.0, 1.0, -1.0], dtype=torch.float64)
    #                  A>0,r>1+e  A<0,r<1-e  A<0,r>1+e  A>0,r<1-e  inside    inside
    #                  clipped    clipped    unclipped  unclipped
    new = torch.log(ratio).requires_grad_()
    z = torch.zeros(6, dtype=torch.float64)
    m.ppo_loss(new, z, adv, z, z, z, clip_eps=eps)["policy"].backward()
    want = -(ratio * adv) / 6  # d/d new_logp of -mean(ratio * A) where the unclipped term is active
    want[:2] = 0.0
    torch.testing.assert_close(new.grad, want, msg=(
        "gradient must vanish only for (A>0, r>1+eps) and (A<0, r<1-eps); elsewhere it is -ratio*A/B"
    ))


def test_rollout_tensors_receive_no_gradient():
    batch = random_batch(1, B=16)
    for k in ("old_logp", "advantages", "returns"):
        batch[k] = batch[k].clone().requires_grad_()  # as if the caller forgot to detach them
    m.ppo_loss(**batch)["total"].backward()
    for k in ("old_logp", "advantages", "returns"):
        g = batch[k].grad
        assert g is None or torch.all(g == 0), f"{k} got a gradient: treat rollout-time tensors as constants"
    for k in ("new_logp", "values", "entropy"):
        assert batch[k].grad is not None and batch[k].grad.abs().sum() > 0, f"no gradient reached {k}"


def test_diagnostics_are_detached_and_sensible():
    batch = random_batch(2)
    out = m.ppo_loss(**batch)
    for k in ("clip_fraction", "approx_kl"):
        assert not getattr(out[k], "requires_grad", False), f"{k} is a diagnostic: compute it without gradient"
    assert 0.0 <= val(out["clip_fraction"]) <= 1.0
    assert val(out["approx_kl"]) >= 0.0, "the k3 estimator (r - 1) - log r is non-negative"
    # entropy bonus: more entropy -> lower total loss
    richer = dict(batch, entropy=batch["entropy"] + 1.0)
    assert val(m.ppo_loss(**richer, ent_coef=0.1)["total"]) < val(m.ppo_loss(**batch, ent_coef=0.1)["total"]), \
        "the entropy term enters the total with a minus sign (it is a bonus)"
