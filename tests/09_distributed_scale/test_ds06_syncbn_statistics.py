import pytest
import torch
import torch.nn as nn

from gymlib.distributed import run_distributed
from gymlib.loader import load_for

m = load_for(__file__)

WORLD = 3
C = 4


def _data():
    g = torch.Generator().manual_seed(0)
    flat = [torch.randn(n, C, generator=g) * 2 + 3 for n in (1, 2, 5)]  # (n_r, C), a rank with ONE row
    images = [torch.randn(n, 3, 2, 2, generator=g) for n in (2, 1, 3)]  # (n_r, C, H, W)
    offset = [1000.0 + torch.randn(n, 2, generator=g) for n in (4, 7, 5)]  # |mean| >> std
    weight, bias = torch.randn(C, generator=g), torch.randn(C, generator=g)
    return flat, images, offset, weight, bias


def _per_rank(rank, world_size, flat, images, offset, weight, bias):
    x = flat[rank]
    x_before = x.clone()
    out = {"moments": m.global_moments(x), "offset_moments": m.global_moments(offset[rank])}
    rm, rv = torch.zeros(C), torch.ones(C)
    out["y"] = m.sync_batch_norm(x, weight, bias, rm, rv, momentum=0.1)
    out["running"] = (rm, rv)
    out["unchanged"] = torch.equal(x, x_before)
    rm2, rv2 = torch.zeros(3), torch.ones(3)
    out["y_img"] = m.sync_batch_norm(images[rank], torch.ones(3), torch.zeros(3), rm2, rv2, momentum=0.5)
    out["running_img"] = (rm2, rv2)
    out["y_no_buffers"] = m.sync_batch_norm(x, weight, bias)
    return out


@pytest.fixture(scope="module")
def outs():
    return run_distributed(__file__, "_per_rank", world_size=WORLD, args=_data())


def _rows(sizes, rank):
    start = sum(sizes[:rank])
    return slice(start, start + sizes[rank])


def test_global_moments(outs):
    flat, images, offset, _, _ = _data()
    full = torch.cat(flat)
    for rank, out in enumerate(outs):
        mean, var, count = out["moments"]
        assert count == 8 and isinstance(count, int), f"rank {rank}: count = {count!r}, expected 8 (1 + 2 + 5 rows)"
        torch.testing.assert_close(mean, full.mean(0), msg=f"rank {rank}: global mean wrong (weight ranks by count)")
        torch.testing.assert_close(
            var, full.var(0, unbiased=False), msg=f"rank {rank}: expected the BIASED variance of all 8 rows"
        )


def test_global_moments_large_offset_is_accurate(outs):
    offset = _data()[2]
    full = torch.cat(offset).double()
    for rank, out in enumerate(outs):
        mean, var, count = out["offset_moments"]
        assert count == 16
        torch.testing.assert_close(mean, full.mean(0).float(), msg=f"rank {rank}: mean wrong")
        torch.testing.assert_close(
            var, full.var(0, unbiased=False).float(), rtol=1e-3, atol=1e-4,
            msg=f"rank {rank}: variance is inaccurate for mean ~1000, std ~1: E[x^2] - E[x]^2 in float32 "
            "cancels catastrophically; accumulate in float64",
        )
        assert mean.dtype == torch.float32 and var.dtype == torch.float32, "return the moments in x_local's dtype"


def test_sync_batch_norm_equals_full_batch_batchnorm1d(outs):
    flat, _, _, weight, bias = _data()
    full = torch.cat(flat)
    bn = nn.BatchNorm1d(C, momentum=0.1)
    with torch.no_grad():
        bn.weight.copy_(weight)
        bn.bias.copy_(bias)
        want = bn(full)  # training mode: batch statistics + running-stat update
    sizes = [len(x) for x in flat]
    for rank, out in enumerate(outs):
        rows = _rows(sizes, rank)
        torch.testing.assert_close(out["y"], want[rows], msg=f"rank {rank}: output != full-batch BatchNorm rows")
        torch.testing.assert_close(out["y_no_buffers"], want[rows], msg=f"rank {rank}: output without running stats")
        rm, rv = out["running"]
        torch.testing.assert_close(rm, bn.running_mean, msg=f"rank {rank}: running_mean update wrong")
        torch.testing.assert_close(
            rv, bn.running_var, msg=f"rank {rank}: running_var must use the UNBIASED global variance var * n / (n - 1)"
        )
        assert out["unchanged"], "do not modify x_local in place"
    # Sanity: per-rank statistics are useless here. With one row, x - mean = 0 and the output collapses to
    # the bias (F.batch_norm even refuses to train on 1 value per channel).
    x0 = flat[0]
    local = (x0 - x0.mean(0)) / torch.sqrt(x0.var(0, unbiased=False) + 1e-5) * weight + bias
    torch.testing.assert_close(local, bias[None])
    assert not torch.allclose(local, want[_rows(sizes, 0)], atol=1e-2)


def test_sync_batch_norm_images_count_spatial_positions(outs):
    images = _data()[1]
    full = torch.cat(images)
    bn = nn.BatchNorm2d(3, momentum=0.5)
    with torch.no_grad():
        want = bn(full)
    sizes = [len(x) for x in images]
    for rank, out in enumerate(outs):
        torch.testing.assert_close(
            out["y_img"], want[_rows(sizes, rank)],
            msg=f"rank {rank}: (n, C, H, W) input: statistics are over samples AND spatial positions",
        )
        rm, rv = out["running_img"]
        torch.testing.assert_close(rm, bn.running_mean, msg=f"rank {rank}: running_mean (images) wrong")
        torch.testing.assert_close(
            rv, bn.running_var, msg=f"rank {rank}: running_var (images): count = n * H * W values per channel"
        )
