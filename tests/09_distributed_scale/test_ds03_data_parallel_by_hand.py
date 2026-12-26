import pytest
import torch
import torch.nn as nn
import torch.nn.functional as F

from gymlib.distributed import run_distributed
from gymlib.loader import load_for

m = load_for(__file__)

WORLD = 2
STEPS = 3
LR = 0.1


class _Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.body = nn.Sequential(nn.Linear(4, 8), nn.Tanh(), nn.Linear(8, 2))
        self.unused = nn.Linear(2, 2)  # never used in forward: its .grad stays None
        self.register_buffer("scale", torch.rand(2) + 0.5)

    def forward(self, x):
        return self.body(x) * self.scale


def _data():
    g = torch.Generator().manual_seed(0)
    xs = torch.randn(STEPS, 8, 4, generator=g)
    ys = torch.randn(STEPS, 8, 2, generator=g)
    return xs, ys


def _per_rank(rank, world_size, xs, ys):
    out = {}

    # allreduce_gradients on hand-made gradients: rank r holds (r + 1) * (i + 1) for parameter i.
    torch.manual_seed(0)
    probe = _Net()
    for i, p in enumerate(probe.body.parameters()):
        p.grad = torch.full_like(p, float((rank + 1) * (i + 1)))
    m.allreduce_gradients(probe)
    out["avg_grads"] = [p.grad.clone() for p in probe.body.parameters()]
    out["unused_grad_is_none"] = probe.unused.weight.grad is None

    # Replicas start DIFFERENT on purpose; broadcast_parameters must make them rank 0's model.
    torch.manual_seed(100 + rank)
    model = _Net()
    m.broadcast_parameters(model)
    out["after_broadcast"] = {k: v.clone() for k, v in model.state_dict().items()}

    opt = torch.optim.SGD(model.parameters(), lr=LR, momentum=0.9)
    losses = []
    for s in range(STEPS):
        x_local = xs[s].chunk(world_size)[rank]
        y_local = ys[s].chunk(world_size)[rank]
        losses.append(m.data_parallel_step(model, opt, x_local, y_local))
    out["losses"] = losses
    out["final"] = {k: v.clone() for k, v in model.state_dict().items()}
    return out


def _single_process(xs, ys, grad_scale=1.0):
    """Reference: one process, full batch. grad_scale=WORLD emulates summing instead of averaging."""
    torch.manual_seed(100)  # rank 0's initialisation
    ref = _Net()
    init = {k: v.clone() for k, v in ref.state_dict().items()}
    opt = torch.optim.SGD(ref.parameters(), lr=LR, momentum=0.9)
    losses = []
    for s in range(STEPS):
        opt.zero_grad()
        loss = F.mse_loss(ref(xs[s]), ys[s])
        loss.backward()
        for p in ref.parameters():
            if p.grad is not None:
                p.grad *= grad_scale
        opt.step()
        losses.append(loss.item())
    return init, losses, ref.state_dict()


@pytest.fixture(scope="module")
def outs():
    xs, ys = _data()
    return run_distributed(__file__, "_per_rank", world_size=WORLD, args=(xs, ys))


def test_allreduce_gradients_averages(outs):
    for rank, out in enumerate(outs):
        for i, g in enumerate(out["avg_grads"]):
            want = torch.full_like(g, (i + 1) * (1 + WORLD) / 2)  # mean over ranks of (r + 1) * (i + 1)
            torch.testing.assert_close(
                g, want, msg=f"rank {rank}, parameter {i}: expected the AVERAGE over ranks ({want.flatten()[0]}), "
                f"got {g.flatten()[0]} (summing gives {(i + 1) * 3.0})"
            )
        assert out["unused_grad_is_none"], "parameters without a gradient must be skipped (keep .grad None)"


def test_broadcast_parameters_copies_rank0(outs):
    xs, ys = _data()
    init, _, _ = _single_process(xs, ys)
    for rank, out in enumerate(outs):
        for name, want in init.items():
            torch.testing.assert_close(
                out["after_broadcast"][name], want, msg=f"rank {rank}: '{name}' after broadcast != rank 0's value"
            )


def test_steps_match_single_process_full_batch(outs):
    xs, ys = _data()
    _, ref_losses, ref_final = _single_process(xs, ys)
    _, _, summed_final = _single_process(xs, ys, grad_scale=WORLD)
    # Sanity: summing gradients (== lr * WORLD with SGD) really lands somewhere else.
    w = "body.0.weight"
    assert (summed_final[w] - ref_final[w]).abs().max() > 1e-2

    for rank, out in enumerate(outs):
        assert len(out["losses"]) == STEPS
        for s, (got, want) in enumerate(zip(out["losses"], ref_losses)):
            assert got == pytest.approx(want, rel=1e-5), (
                f"rank {rank}, step {s}: returned loss {got:.6f}, expected the global mean loss {want:.6f} "
                "(average of all ranks' local losses, not this rank's)"
            )
        for name, want in ref_final.items():
            got = out["final"][name]
            summed = torch.allclose(got, summed_final[name], atol=1e-6)
            torch.testing.assert_close(
                got, want, atol=1e-6, rtol=1e-5,
                msg=f"rank {rank}: '{name}' after {STEPS} steps differs from single-process full-batch training"
                + (" -- it matches SUMMED gradients: divide by the world size" if summed else ""),
            )
    for name in ref_final:
        torch.testing.assert_close(outs[0]["final"][name], outs[1]["final"][name], msg=f"replicas diverged on {name}")
