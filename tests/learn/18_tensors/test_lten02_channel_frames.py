import torch

from gymlib.loader import load_for

m = load_for(__file__)


def check(stream, channels, size):
    kept = stream.clone()
    got = m.channel_frames(stream, channels, size)
    recordings, numbers = kept.shape
    frames = numbers // (channels * size)
    label = f"channel_frames(a tensor of shape {tuple(kept.shape)}, channels={channels}, size={size})"
    want_shape = (recordings, frames, channels * size)
    assert isinstance(got, torch.Tensor), f"{label} returned {type(got).__name__}, expected a tensor"
    assert tuple(got.shape) == want_shape, f"{label} has shape {tuple(got.shape)}, expected {want_shape}"
    rows, out = kept.tolist(), got.tolist()
    for r in range(recordings):
        for f in range(frames):
            start = f * size * channels
            want = [rows[r][start + t * channels + c] for c in range(channels) for t in range(size)]
            assert out[r][f] == want, f"{label}: recording {r}, frame {f} is {out[r][f]}, expected {want}"
    assert got.dtype == kept.dtype, f"{label} has dtype {got.dtype}, expected {kept.dtype}"
    assert torch.equal(stream, kept), f"{label} changed its input"


def test_examples():
    stream = torch.tensor([[1, 10, 2, 20, 3, 30, 4, 40]])
    check(stream, 2, 2)
    check(stream, 2, 4)
    check(stream, 2, 1)


def test_channel_by_channel_and_not_moment_by_moment():
    # 3 channels, 2 moments per frame: the digits say recording, moment, channel
    check(torch.tensor([[100 * r + 10 * t + c for t in range(4) for c in range(3)] for r in range(2)]), 3, 2)


def test_one_channel():
    check(torch.arange(24).view(2, 12), 1, 4)


def test_random_sizes():
    gen = torch.Generator().manual_seed(1)
    for _ in range(40):
        recordings, frames, size, channels = torch.randint(1, 5, (4,), generator=gen).tolist()
        check(torch.randint(-99, 100, (recordings, frames * size * channels), generator=gen), channels, size)


def test_floats_and_an_input_that_is_not_contiguous():
    gen = torch.Generator().manual_seed(2)
    check(torch.rand(24, 3, generator=gen).transpose(0, 1), 2, 4)
