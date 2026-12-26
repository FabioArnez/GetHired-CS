import copy
import random

import numpy as np
import pytest
import torch
import torch.nn as nn
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


def data(n=40, seed=0):
    g = torch.Generator().manual_seed(seed)
    x = torch.randn(n, 4, generator=g)
    y = (x[:, 0] + x[:, 1] > 0).long() + (x[:, 2] > 1).long()
    return x, y


def mlp(dropout=0.0):
    return nn.Sequential(nn.Linear(4, 16), nn.ReLU(), nn.Dropout(dropout), nn.Linear(16, 3))


# ---------------------------------------------------------------- seeding


def test_seed_everything_seeds_all_three():
    m.seed_everything(7)
    a = (random.random(), np.random.rand(), torch.rand(2))
    m.seed_everything(7)
    b = (random.random(), np.random.rand(), torch.rand(2))
    assert a[0] == b[0], "Python's random module is not seeded"
    assert a[1] == b[1], "NumPy's global RNG is not seeded"
    assert torch.equal(a[2], b[2]), "torch's RNG is not seeded"
    m.seed_everything(8)
    assert torch.rand(1).item() != a[2][0].item(), "different seeds should give different draws"


# ---------------------------------------------------------------- gradient accumulation


@pytest.mark.parametrize("n_micro", [1, 3, 4, 10])
@pytest.mark.parametrize("opt_name", ["sgd_momentum", "adam"])
def test_accumulation_equals_big_batch(n_micro, opt_name):
    torch.manual_seed(0)
    model = mlp()
    big = copy.deepcopy(model)

    def make_opt(params):
        if opt_name == "adam":
            return torch.optim.Adam(params, lr=1e-2)
        return torch.optim.SGD(params, lr=0.1, momentum=0.9)

    opt, big_opt = make_opt(model.parameters()), make_opt(big.parameters())
    x, y = data(10)  # 10 samples: with n_micro=3 or 4 the micro-batches have different sizes
    for p in model.parameters():
        p.grad = torch.full_like(p, 123.0)  # stale gradients must be reset first

    for step in range(2):
        got = m.accumulated_step(model, opt, F.cross_entropy, x, y, n_micro)
        big_opt.zero_grad()
        want = F.cross_entropy(big(x), y)
        want.backward()
        big_opt.step()
        assert isinstance(got, float), "return the loss as a Python float"
        assert abs(got - want.item()) < 1e-5, f"step {step}: returned loss {got:.6f}, full-batch loss {want.item():.6f}"
        for (name, p), q in zip(model.named_parameters(), big.parameters()):
            torch.testing.assert_close(
                p, q, atol=1e-6, rtol=1e-5,
                msg=f"n_micro={n_micro}, step {step}: {name} differs from the big-batch update "
                "(scale each micro-batch by its size / N; zero_grad first; step once)",
            )


# ---------------------------------------------------------------- checkpoint / resume


def test_resume_reproduces_uninterrupted_run(tmp_path):
    x, y = data(64, seed=1)

    m.seed_everything(0)
    model_a = mlp(dropout=0.3)
    opt_a = torch.optim.Adam(model_a.parameters(), lr=1e-2)
    m.train_steps(model_a, opt_a, x, y, n_steps=10)

    m.seed_everything(0)
    model_b = mlp(dropout=0.3)
    opt_b = torch.optim.Adam(model_b.parameters(), lr=1e-2)
    m.train_steps(model_b, opt_b, x, y, n_steps=5)
    path = str(tmp_path / "ckpt.pt")
    m.save_checkpoint(path, model_b, opt_b, 5)

    # "the job was pre-empted": new process, new objects, different random state
    m.seed_everything(12345)
    model_c = mlp(dropout=0.3)
    opt_c = torch.optim.Adam(model_c.parameters(), lr=1e-2)
    torch.rand(100)  # consume some randomness
    step = m.load_checkpoint(path, model_c, opt_c)
    assert step == 5, f"load_checkpoint must return the saved step, got {step}"
    assert opt_c.state_dict()["state"], "the optimiser state (Adam moments) was not restored"
    m.train_steps(model_c, opt_c, x, y, n_steps=5)

    for (name, p), q in zip(model_c.named_parameters(), model_a.parameters()):
        assert torch.equal(p, q), (
            f"{name}: resumed run differs from the uninterrupted one. Missing optimiser state or torch RNG state?"
        )


def test_checkpoint_restores_python_and_numpy_rng(tmp_path):
    model = mlp()
    opt = torch.optim.SGD(model.parameters(), lr=0.1)
    m.seed_everything(3)
    path = str(tmp_path / "rng.pt")
    m.save_checkpoint(path, model, opt, 0)
    want = (random.random(), float(np.random.rand()), torch.rand(3))
    m.seed_everything(99)
    m.load_checkpoint(path, model, opt)
    got = (random.random(), float(np.random.rand()), torch.rand(3))
    assert got[0] == want[0], "Python's random state was not restored"
    assert got[1] == want[1], "NumPy's RNG state was not restored"
    assert torch.equal(got[2], want[2]), "torch's RNG state was not restored"


def test_checkpoint_restores_weights_into_a_fresh_model(tmp_path):
    torch.manual_seed(0)
    model = mlp()
    opt = torch.optim.SGD(model.parameters(), lr=0.1, momentum=0.9)
    x, y = data(16)
    F.cross_entropy(model(x), y).backward()
    opt.step()
    path = str(tmp_path / "w.pt")
    m.save_checkpoint(path, model, opt, 42)
    torch.manual_seed(1)
    fresh = mlp()
    fresh_opt = torch.optim.SGD(fresh.parameters(), lr=0.1, momentum=0.9)
    assert m.load_checkpoint(path, fresh, fresh_opt) == 42
    for k, v in model.state_dict().items():
        assert torch.equal(fresh.state_dict()[k], v), f"{k} was not restored"
    buf = fresh_opt.state_dict()["state"][0]["momentum_buffer"]
    assert torch.equal(buf, opt.state_dict()["state"][0]["momentum_buffer"]), "momentum buffers not restored"
