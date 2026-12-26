import pytest
import torch
import torch.distributed as dist
import torch.nn as nn
import torch.nn.functional as F

from gymlib.distributed import run_distributed
from gymlib.loader import load_for

m = load_for(__file__)

WORLD = 2
B, D_IN, D = 3, 6, 5
TAU = 0.2


def _plain_gather(x):
    """dist.all_gather: autograd does not see it, so the gathered tensor is a constant."""
    parts = [torch.empty_like(x) for _ in range(dist.get_world_size())]
    dist.all_gather(parts, x.detach().contiguous())
    return torch.cat(parts)


def _local_only_gather(x):
    """The common half-fix: plain gather, then put the local (differentiable) rows back in place."""
    parts = [torch.empty_like(x) for _ in range(dist.get_world_size())]
    dist.all_gather(parts, x.detach().contiguous())
    parts[dist.get_rank()] = x
    return torch.cat(parts)


def _make_encoder():
    torch.manual_seed(0)
    return nn.Linear(D_IN, D)


def _data():
    g = torch.Generator().manual_seed(1)
    xq = torch.randn(WORLD * B, D_IN, generator=g)
    xk = xq + 0.3 * torch.randn(WORLD * B, D_IN, generator=g)  # positives are noisy copies
    x_gather = torch.randn(WORLD, 2, 4, generator=g)
    coeffs = torch.randn(WORLD, WORLD * 2, 4, generator=g)
    return xq, xk, x_gather, coeffs


def _per_rank(rank, world_size, xq, xk, x_gather, coeffs):
    out = {}
    # 1) The gather on its own: loss_r = sum(coeffs[r] * gathered).
    x = x_gather[rank].clone().requires_grad_(True)
    gathered = m.all_gather_with_grad(x)
    (coeffs[rank] * gathered).sum().backward()
    out["gathered"], out["gather_grad"] = gathered.detach(), x.grad

    # 2) InfoNCE through a shared encoder, with the default gather and with two broken ones.
    rows = slice(rank * B, (rank + 1) * B)
    for name, gather in [("default", None), ("plain", _plain_gather), ("local_only", _local_only_gather)]:
        enc = _make_encoder()
        q, k = enc(xq[rows]), enc(xk[rows])
        q.retain_grad()
        k.retain_grad()
        if gather is None:
            loss = m.distributed_info_nce(q, k, TAU)
        else:
            loss = m.distributed_info_nce(q, k, TAU, gather=gather)
        loss.backward()
        out[name] = {"loss": loss.item(), "gq": q.grad, "gk": k.grad, "gW": enc.weight.grad, "gb": enc.bias.grad}
    return out


def _reference(xq, xk):
    """Single process, global batch of WORLD * B rows: the loss DDP training should be equivalent to."""
    enc = _make_encoder()
    Q, K = enc(xq), enc(xk)
    Q.retain_grad()
    K.retain_grad()
    qn, kn = F.normalize(Q, dim=-1), F.normalize(K, dim=-1)
    logits = qn @ kn.T / TAU
    labels = torch.arange(len(xq))
    loss = 0.5 * (F.cross_entropy(logits, labels) + F.cross_entropy(logits.T, labels))
    loss.backward()
    return {"loss": loss.item(), "gQ": Q.grad, "gK": K.grad, "gW": enc.weight.grad, "gb": enc.bias.grad}


@pytest.fixture(scope="module")
def outs():
    return run_distributed(__file__, "_per_rank", world_size=WORLD, args=_data())


def test_all_gather_with_grad(outs):
    _, _, x_gather, coeffs = _data()
    full = torch.cat(list(x_gather))
    for rank, out in enumerate(outs):
        torch.testing.assert_close(out["gathered"], full, msg=f"rank {rank}: forward must concatenate in rank order")
        rows = slice(rank * 2, (rank + 1) * 2)
        want = sum(coeffs[k][rows] for k in range(WORLD))  # every rank's loss used this rank's rows
        torch.testing.assert_close(
            out["gather_grad"], want,
            msg=f"rank {rank}: backward must return the SUM over ranks of the incoming gradient, sliced at "
            f"this rank's rows (got {out['gather_grad'][0].tolist()}, expected {want[0].tolist()}; "
            f"no all-reduce would give {coeffs[rank][rows][0].tolist()})",
        )


def test_loss_value_equals_global_batch_loss(outs):
    ref = _reference(*_data()[:2])
    for rank, out in enumerate(outs):
        # every variant has the same forward value: a broken gather is invisible in the loss
        for name in ["default", "plain", "local_only"]:
            assert out[name]["loss"] == pytest.approx(outs[rank]["default"]["loss"], rel=1e-5)
    mean_loss = sum(out["default"]["loss"] for out in outs) / WORLD
    assert mean_loss == pytest.approx(ref["loss"], rel=1e-5), (
        f"mean over ranks of the per-rank losses = {mean_loss:.6f}, expected the global-batch loss "
        f"{ref['loss']:.6f} (check the label offset rank * B and the normalization)"
    )


def test_gradients_equal_global_batch_gradients(outs):
    ref = _reference(*_data()[:2])
    gq = torch.cat([out["default"]["gq"] for out in outs])
    gk = torch.cat([out["default"]["gk"] for out in outs])
    # Convention: rank r receives d(sum_k L_k)/d q_r = WORLD * dL_global/d q_r.
    torch.testing.assert_close(
        gq, WORLD * ref["gQ"], msg="per-rank gradients w.r.t. the queries must equal WORLD * dL_global/dQ "
        "(sum the incoming gradients across ranks in the backward; do not average)",
    )
    torch.testing.assert_close(gk, WORLD * ref["gK"], msg="per-rank gradients w.r.t. the keys are wrong")
    # What DDP does next: average the parameter gradients -> exactly the single-process gradient.
    for p in ["gW", "gb"]:
        ddp = sum(out["default"][p] for out in outs) / WORLD
        torch.testing.assert_close(ddp, ref[p], msg=f"DDP-averaged encoder gradient {p} != global-batch gradient")


def test_non_differentiable_gathers_give_different_gradients(outs):
    ref = _reference(*_data()[:2])
    for name in ["plain", "local_only"]:
        gq = torch.cat([out[name]["gq"] for out in outs])
        gap = (gq - WORLD * ref["gQ"]).abs().max().item()
        assert gap > 1e-3, (
            f"with the '{name}' gather the gradients should be WRONG (they miss the other ranks' losses), but "
            "they match the reference: does distributed_info_nce actually call its `gather` argument?"
        )
