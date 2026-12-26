import math

import pytest
import torch
from torch import nn

from gymlib.loader import load_for

m = load_for(__file__)


def hooks_on(model):
    return sum(len(mod._forward_hooks) for mod in model.modules())


def compare(got, want, what):
    assert isinstance(got, dict), f"{what} returned {got!r}, expected a dict"
    assert set(got) == set(want), f"{what} has the names {sorted(got)}, expected {sorted(want)}"
    for name, share in want.items():
        assert isinstance(got[name], float), f"{what}: the share of {name!r} is {got[name]!r}, expected a float"
        assert math.isclose(got[name], share, abs_tol=1e-9), f"{what}: the share of {name!r} is {got[name]}, expected {share}"


def test_examples():
    model = nn.Sequential(nn.Identity(), nn.ReLU())
    first, second = torch.tensor([[1.0, -2.0], [-3.0, -4.0]]), torch.tensor([[5.0, 6.0]])
    compare(m.zero_shares(model, [first]), {"1": 0.75}, "one batch with 3 negative numbers of 4")
    compare(m.zero_shares(model, [first, second]), {"1": 0.5}, "batches of 4 and 2 numbers, 3 negative ones in the first")


def reference(model, batches):
    """For an nn.Sequential: go through the layers one by one and count."""
    zeros, total = {}, {}
    with torch.no_grad():
        for x in batches:
            for name, layer in model.named_children():
                x = layer(x)
                if isinstance(layer, nn.ReLU):
                    zeros[name] = zeros.get(name, 0) + sum(v == 0 for v in x.flatten().tolist())
                    total[name] = total.get(name, 0) + x.numel()
    return {name: zeros[name] / total[name] for name in total}


@pytest.mark.parametrize("inplace", [False, True])
def test_random_models_and_uneven_batches(inplace):
    for seed in range(12):
        torch.manual_seed(seed)
        model = nn.Sequential(nn.Linear(3, 7), nn.ReLU(inplace), nn.Linear(7, 5), nn.ReLU(inplace), nn.Linear(5, 2))
        batches = [torch.randn(n, 3) for n in (4, 1, 6)[: 1 + seed % 3]]
        compare(m.zero_shares(model, batches), reference(model, batches), f"seed {seed}, batches of {[len(b) for b in batches]} rows")


class Nested(nn.Module):
    def __init__(self):
        super().__init__()
        self.encoder = nn.Sequential(nn.Identity(), nn.ReLU())
        self.act = nn.ReLU()
        self.unused = nn.ReLU()

    def forward(self, x):
        h = self.encoder(x)
        return self.act(self.act(h - 2) - 2)  # `act` runs twice


def test_nested_names_and_a_relu_that_runs_twice():
    x = torch.tensor([[-1.0, 1.0, 3.0, 5.0, 9.0]])
    # encoder.1 gives 0 1 3 5 9 (one zero); act gives 0 0 1 3 7, then 0 0 0 1 5 (5 zeros of 10); unused never runs
    compare(m.zero_shares(Nested(), [x]), {"encoder.1": 0.2, "act": 0.5}, "a model that uses `act` twice and `unused` never")


def test_leaves_no_hook_behind_and_keeps_other_hooks():
    torch.manual_seed(0)
    model = nn.Sequential(nn.Linear(2, 4), nn.ReLU())
    calls = []
    model[1].register_forward_hook(lambda module, inputs, output: calls.append(1))
    x = torch.randn(3, 2)
    first = m.zero_shares(model, [x])
    assert hooks_on(model) == 1, f"the model had 1 hook before the call (not yours) and has {hooks_on(model)} afterwards"
    assert m.zero_shares(model, [x]) == first, "a second measurement of the same batch gave another result"
    assert len(calls) == 2, f"the hook that was there before ran {len(calls)} times in two measurements, expected 2"


class Fussy(nn.Module):
    def __init__(self):
        super().__init__()
        self.act = nn.ReLU()

    def forward(self, x):
        x = self.act(x)
        if len(x) > 2:
            raise ValueError("at most 2 rows")
        return x


def test_hooks_are_removed_after_an_error():
    model = Fussy()
    with pytest.raises(ValueError):
        m.zero_shares(model, [torch.ones(1, 2), torch.ones(3, 2)])
    assert hooks_on(model) == 0, f"the model raised an error, and {hooks_on(model)} hook(s) stayed on it: remove them in `finally`"


def test_leaves_the_model_as_it_was():
    torch.manual_seed(1)
    model = nn.Sequential(nn.Linear(2, 4), nn.ReLU(), nn.Dropout(0.5))
    before = {name: value.clone() for name, value in model.state_dict().items()}
    for training in (True, False):
        model.train(training)
        m.zero_shares(model, [torch.randn(3, 2)])
        assert all(mod.training is training for mod in model.modules()), f"the model had training={training} and was switched"
    for name, value in model.state_dict().items():
        assert torch.equal(value, before[name]), f"{name} changed from {before[name].tolist()} to {value.tolist()}"
