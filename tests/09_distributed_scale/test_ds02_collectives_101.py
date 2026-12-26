import torch

from gymlib.distributed import run_distributed
from gymlib.loader import load_for

m = load_for(__file__)

WORLD = 2


def _run_all(rank, world_size, data, uneven):
    x_local = data[rank]
    x_before = x_local.clone()
    out = {
        "mean": m.global_mean(x_local),
        "gather": m.gather_rows(x_local),
        "bcast": m.broadcast_from_zero(torch.full((3,), float(rank + 1))),
        "uneven": m.global_mean_uneven(uneven[rank]),
    }
    out["unchanged"] = torch.equal(x_local, x_before)
    return out


def test_collectives_on_two_processes():
    g = torch.Generator().manual_seed(0)
    data = [torch.randn(4, 3, generator=g) for _ in range(WORLD)]
    uneven = [torch.randn(2, 3, generator=g), torch.randn(6, 3, generator=g)]
    outs = run_distributed(__file__, "_run_all", world_size=WORLD, args=(data, uneven))

    full = torch.cat(data)
    for rank, out in enumerate(outs):
        torch.testing.assert_close(out["mean"], full.mean(0), msg=f"global_mean wrong on rank {rank}")
        torch.testing.assert_close(out["gather"], full, msg=f"gather_rows wrong on rank {rank}")
        torch.testing.assert_close(out["bcast"], torch.full((3,), 1.0), msg=f"broadcast wrong on rank {rank}")
        torch.testing.assert_close(
            out["uneven"], torch.cat(uneven).mean(0), msg="uneven mean must weight ranks by their row counts"
        )
        assert out["unchanged"], "do not modify the caller's tensor in place"
