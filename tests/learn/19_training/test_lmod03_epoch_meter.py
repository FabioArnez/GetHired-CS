import torch

from gymlib.loader import load_for

m = load_for(__file__)


def close(got, want, label):
    assert sorted(got) == sorted(want), f"{label}: means() has the names {sorted(got)}, expected {sorted(want)}"
    for name in want:
        assert type(got[name]) is float, f"{label}: means()[{name!r}] is a {type(got[name]).__name__}, expected a Python float"
        assert abs(got[name] - want[name]) < 1e-5, f"{label}: means()[{name!r}] is {got[name]}, expected {want[name]}"


def test_example():
    meter = m.EpochMeter()
    meter.update({"loss": torch.tensor(1.0)}, 4)
    meter.update({"loss": torch.tensor(4.0), "accuracy": torch.tensor(0.5)}, 2)
    close(meter.means(), {"loss": 2.0, "accuracy": 0.5}, "the example")


def test_same_as_one_mean_over_all_examples():
    torch.manual_seed(0)
    for sizes in ([4, 4, 1], [1], [3, 7, 2, 5], [6, 6, 6]):
        values = [torch.randn(n) for n in sizes]  # one value per example
        meter = m.EpochMeter()
        for v in values:
            meter.update({"loss": v.mean()}, len(v))
        close(meter.means(), {"loss": torch.cat(values).mean().item()}, f"batches of {sizes}")


def test_a_metric_that_is_sometimes_missing():
    torch.manual_seed(1)
    meter, seen = m.EpochMeter(), {"loss": [], "slow": []}
    for i, n in enumerate((5, 2, 4, 3, 1, 6)):
        report = {}
        for name in ("loss", "slow") if i % 3 == 1 else ("loss",):
            v = torch.randn(n) + 3
            seen[name].append(v)
            report[name] = v.mean()
        meter.update(report, n)
    close(meter.means(), {name: torch.cat(v).mean().item() for name, v in seen.items()}, "'slow' reported for 2 of 6 batches")


def test_no_tensor_is_kept():
    w = torch.tensor([1.0, 2.0], requires_grad=True)
    meter = m.EpochMeter()
    for n in (3, 1):
        meter.update({"loss": (w * n).mean()}, n)
    kept = [f"{field}[{name!r}]" for field, held in vars(meter).items() if isinstance(held, dict) for name, v in held.items() if isinstance(v, torch.Tensor)]
    assert not kept, f"the meter holds on to tensors in {', '.join(kept)}: store Python numbers, so that no record of a computation stays alive"
    close(meter.means(), {"loss": (4.5 * 3 + 1.5 * 1) / 4}, "losses that carry a record")


def test_asking_twice():
    meter = m.EpochMeter()
    meter.update({"loss": torch.tensor(2.0)}, 3)
    close(meter.means(), {"loss": 2.0}, "after one batch")
    meter.update({"loss": torch.tensor(6.0)}, 1)
    close(meter.means(), {"loss": 3.0}, "after a second batch, with means() called in between")
