import copy

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, TensorDataset

from gymlib.loader import load_for

m = load_for(__file__)


def blobs(n, seed):
    g = torch.Generator().manual_seed(seed)
    centers = torch.tensor([[0.0, 3.0], [3.0, -2.0], [-3.0, -2.0]])
    y = torch.randint(0, 3, (n,), generator=g)
    x = centers[y] + 0.7 * torch.randn(n, 2, generator=g)
    return x, y


def make_model(seed=0, dropout=0.0):
    torch.manual_seed(seed)
    return nn.Sequential(nn.Linear(2, 32), nn.BatchNorm1d(32), nn.ReLU(), nn.Dropout(dropout), nn.Linear(32, 3))


def loader(n, seed, batch_size=32, shuffle=False):
    x, y = blobs(n, seed)
    g = torch.Generator().manual_seed(seed)
    return DataLoader(TensorDataset(x, y), batch_size=batch_size, shuffle=shuffle, generator=g)


def test_fit_learns_blobs():
    model = make_model(dropout=0.1)
    opt = torch.optim.Adam(model.parameters(), lr=1e-2)
    hist = m.fit(model, loader(320, 1, shuffle=True), loader(200, 2), opt, F.cross_entropy, epochs=8)
    assert set(hist) == {"train_loss", "val_loss", "val_acc"}, f"history keys: {sorted(hist)}"
    assert all(len(v) == 8 for v in hist.values()), "one history entry per epoch"
    assert all(isinstance(v, float) for v in hist["train_loss"]), "store Python floats (loss.item()), not tensors"
    assert hist["val_acc"][-1] > 0.95, f"final validation accuracy {hist['val_acc'][-1]:.3f} <= 0.95"
    assert hist["train_loss"][-1] < 0.5 * hist["train_loss"][0], f"train loss barely moved: {hist['train_loss']}"


def test_train_one_epoch_matches_reference_loop():
    model = make_model()
    model.eval()  # train_one_epoch must switch to train mode itself
    ref = copy.deepcopy(model)
    dl = loader(70, 3, batch_size=16)  # batches of 16, 16, 16, 16, 6
    opt = torch.optim.SGD(model.parameters(), lr=0.1)
    ref_opt = torch.optim.SGD(ref.parameters(), lr=0.1)

    got = m.train_one_epoch(model, dl, opt, F.cross_entropy)

    ref.train()
    total, n = 0.0, 0
    for x, y in dl:
        ref_opt.zero_grad()
        loss = F.cross_entropy(ref(x), y)
        loss.backward()
        ref_opt.step()
        total += loss.item() * len(x)
        n += len(x)

    assert model.training, "train_one_epoch must leave the model in training mode (call model.train())"
    for (name, p), q in zip(model.named_parameters(), ref.parameters()):
        torch.testing.assert_close(p, q, msg=f"{name} differs from the reference loop (zero_grad? train()? one step per batch?)")
    torch.testing.assert_close(model[1].running_mean, ref[1].running_mean)
    assert isinstance(got, float), f"return a Python float, got {type(got).__name__}"
    assert abs(got - total / n) < 1e-5, f"expected the sample-weighted mean loss {total / n:.6f}, got {got:.6f}"


def test_evaluate_matches_full_batch_and_is_side_effect_free():
    model = make_model(dropout=0.5)
    model.train()
    with torch.no_grad():
        model(blobs(64, 4)[0])  # a train-mode forward: non-trivial BatchNorm running stats

    params = {k: v.clone() for k, v in model.state_dict().items()}  # parameters AND buffers
    dl = loader(50, 5, batch_size=16)  # 16, 16, 16, 2: uneven last batch
    loss, acc = m.evaluate(model, dl, F.cross_entropy)

    for k, v in model.state_dict().items():
        assert torch.equal(v, params[k]), f"evaluate changed {k} (forgot model.eval()? BatchNorm stats updated?)"
    assert all(p.grad is None for p in model.parameters()), "evaluate must not compute gradients"

    x, y = blobs(50, 5)
    model.eval()
    with torch.no_grad():
        out = model(x)
    want_loss = F.cross_entropy(out, y).item()
    want_acc = (out.argmax(1) == y).float().mean().item()
    assert abs(loss - want_loss) < 1e-5, f"loss {loss:.6f} != sample-weighted mean {want_loss:.6f}"
    assert abs(acc - want_acc) < 1e-6, f"accuracy {acc:.4f} != {want_acc:.4f}"


def test_evaluate_uses_eval_mode_and_no_grad():
    seen = []

    class Probe(nn.Module):
        def __init__(self):
            super().__init__()
            self.lin = nn.Linear(2, 3)

        def forward(self, x):
            seen.append((self.training, torch.is_grad_enabled()))
            return self.lin(x)

    model = Probe()
    model.train()
    m.evaluate(model, loader(40, 6, batch_size=16), F.cross_entropy)
    assert seen, "evaluate never called the model"
    assert all(not training for training, _ in seen), "call model.eval() before evaluating"
    assert all(not grad for _, grad in seen), "evaluate inside torch.no_grad() (or torch.inference_mode())"
