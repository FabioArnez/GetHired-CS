import torch
import torch.nn as nn

from gymlib.loader import load_for

m = load_for(__file__)


def reference(panel, x, trust):
    verdict, spread = [], []
    state = panel.state_dict()
    for row in x:
        scores = []
        for k in range(len(trust)):
            weight, bias = state[f"judges.{k}.weight"], state[f"judges.{k}.bias"]
            scores.append(sum(float(w) * float(v) for w, v in zip(weight[0], row)) + float(bias[0]))
        verdict.append(sum(t * s for t, s in zip(trust, scores)) / sum(trust))
        spread.append(max(scores) - min(scores))
    return torch.tensor(verdict), torch.tensor(spread)


def test_names_and_shapes():
    for features, trust in ((4, [1, 3]), (2, [1, 1, 2]), (3, [5])):
        panel = m.Panel(features, trust)
        want = {"trust": (len(trust),)}
        for k in range(len(trust)):
            want[f"judges.{k}.weight"], want[f"judges.{k}.bias"] = (1, features), (1,)
        got = {name: tuple(t.shape) for name, t in panel.state_dict().items()}
        assert got == want, f"Panel({features}, {trust}).state_dict() holds {got}, expected {want}"


def test_only_the_judges_are_trained():
    panel = m.Panel(4, [1, 3])
    names = sorted(name for name, _ in panel.named_parameters())
    want = ["judges.0.bias", "judges.0.weight", "judges.1.bias", "judges.1.weight"]
    assert names == want, f"named_parameters() gives {names}, expected {want}: `trust` is never trained"
    x = torch.randn(5, 4)
    opt = torch.optim.SGD(panel.parameters(), lr=0.1)
    panel(x)[0].sum().backward()
    for name, p in panel.named_parameters():
        assert p.grad is not None and p.grad.abs().sum() > 0, f"no gradient arrives at {name}"
    opt.step()
    assert panel.trust.tolist() == [0.25, 0.75], f"after a training step `trust` is {panel.trust.tolist()}, expected [0.25, 0.75]"


def test_example():
    panel = m.Panel(1, [1, 3])
    with torch.no_grad():
        for judge, score in zip(panel.judges, (2.0, 6.0)):
            judge.weight.zero_()
            judge.bias.fill_(score)
    verdict, spread = panel(torch.zeros(1, 1))
    assert (verdict.tolist(), spread.tolist()) == ([5.0], [4.0]), f"scores 2 and 6 with trust 1 and 3 gave {verdict.tolist()} and {spread.tolist()}, expected [5.0] and [4.0]"


def test_against_loops():
    torch.manual_seed(0)
    for features, trust, n in ((4, [1, 3], 5), (2, [1, 1, 2], 6), (3, [0.5], 4), (1, [2, 1, 4, 1, 2], 3)):
        panel, x = m.Panel(features, trust), torch.randn(n, features)
        got = panel(x)
        for what, a, b in zip(("verdict", "spread"), got, reference(panel, x, trust)):
            label = f"the {what} of Panel({features}, {trust}) for x of shape {tuple(x.shape)}"
            assert a.shape == (n,), f"{label} has shape {tuple(a.shape)}, expected {(n,)}"
            assert torch.allclose(a, b, atol=1e-5), f"{label} is {a.tolist()}, expected {b.tolist()}"


def test_judges_start_different():
    torch.manual_seed(0)
    panel = m.Panel(6, [1, 1, 1])
    _, spread = panel(torch.randn(8, 6))
    assert (spread > 0).all(), f"the judges agree exactly on some examples (spread {spread.tolist()}); is it k times the same layer?"


def test_everything_moves_and_loads():
    torch.manual_seed(1)
    first, second = m.Panel(3, [1, 3]), m.Panel(3, [7, 1])
    second.load_state_dict(first.state_dict())
    x = torch.randn(5, 3)
    assert torch.allclose(first(x)[0], second(x)[0]), "a second panel that loads the first one's state_dict() must give the same verdicts"
    first.double()
    assert first.trust.dtype == torch.float64, f"after .double() `trust` has dtype {first.trust.dtype}, expected torch.float64"
    assert first(x.double())[0].dtype == torch.float64, "after .double() the verdict should be float64"
    first.eval()
    layers = [layer for layer in first.modules() if isinstance(layer, nn.Linear)]
    assert len(layers) == 2 and not any(layer.training for layer in layers), "eval() must reach all judges"
