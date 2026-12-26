import functools
import random

import pytest
import torch
from torch.utils.data import DataLoader, Dataset

from gymlib.loader import load_for

m = load_for(__file__)


def test_dataset_basics():
    ds = m.SequenceDataset([[5, 6, 7], [8], []], [1, 0, 1])
    assert isinstance(ds, Dataset)
    assert len(ds) == 3
    tokens, label = ds[0]
    assert tokens.dtype == torch.int64 and tokens.tolist() == [5, 6, 7], f"got {tokens}"
    assert label.dtype == torch.int64 and label.dim() == 0 and label.item() == 1, f"label should be tensor(1), got {label!r}"
    empty, _ = ds[2]
    assert empty.shape == (0,) and empty.dtype == torch.int64, "an empty sequence is an int64 tensor of shape (0,)"
    with pytest.raises(IndexError):
        ds[3]


def test_pad_collate_example():
    ds = m.SequenceDataset([[5, 6, 7], [8], []], [1, 0, 1])
    b = m.pad_collate([ds[0], ds[1]], pad_value=-1)
    assert set(b) == {"tokens", "lengths", "mask", "labels"}, f"keys: {sorted(b)}"
    assert b["tokens"].tolist() == [[5, 6, 7], [8, -1, -1]], f"tokens: {b['tokens'].tolist()}"
    assert b["lengths"].tolist() == [3, 1]
    assert b["mask"].tolist() == [[True, True, True], [True, False, False]]
    assert b["labels"].tolist() == [1, 0]
    dtypes = {k: v.dtype for k, v in b.items()}
    want = {"tokens": torch.int64, "lengths": torch.int64, "mask": torch.bool, "labels": torch.int64}
    assert dtypes == want, f"dtypes {dtypes}, expected {want}"


def test_pad_collate_default_pad_and_empty_sequence():
    ds = m.SequenceDataset([[], [4, 4]], [0, 1])
    b = m.pad_collate([ds[0], ds[1]])
    assert b["tokens"].tolist() == [[0, 0], [4, 4]], "default pad_value is 0"
    assert b["mask"].tolist() == [[False, False], [True, True]]
    assert b["lengths"].tolist() == [0, 2]


def test_with_dataloader():
    rng = random.Random(0)
    seqs = [[rng.randint(1, 50) for _ in range(rng.randint(0, 9))] for _ in range(11)]
    seqs[0] = [7] * 9  # make sure batch 0 is longer than the others
    labels = [rng.randint(0, 2) for _ in seqs]
    ds = m.SequenceDataset(seqs, labels)
    dl = DataLoader(ds, batch_size=4, shuffle=False, collate_fn=functools.partial(m.pad_collate, pad_value=-5))
    batches = list(dl)
    assert [b["tokens"].shape[0] for b in batches] == [4, 4, 3]
    for k, b in enumerate(batches):
        chunk = seqs[4 * k : 4 * k + 4]
        T = max(len(s) for s in chunk)
        assert b["tokens"].shape == (len(chunk), T), f"batch {k}: pad to the longest sequence in THIS batch ({T})"
        assert b["mask"].shape == b["tokens"].shape
        for i, s in enumerate(chunk):
            row, mrow = b["tokens"][i], b["mask"][i]
            assert row[: len(s)].tolist() == s, f"batch {k}, row {i}: sequence must be left-aligned"
            assert (row[len(s) :] == -5).all(), f"batch {k}, row {i}: padding must use pad_value"
            assert mrow.sum().item() == len(s) and mrow[: len(s)].all()
        assert b["lengths"].tolist() == [len(s) for s in chunk]
        assert b["labels"].tolist() == labels[4 * k : 4 * k + 4]


def loop_masked_mean(h, mask):
    out = torch.zeros(h.shape[0], h.shape[2], dtype=h.dtype)
    for i in range(h.shape[0]):
        rows = h[i][mask[i]]
        if len(rows):
            out[i] = rows.mean(0)
    return out


def test_masked_mean_pool():
    h = torch.randn(4, 6, 3, dtype=torch.float64)
    lengths = torch.tensor([6, 2, 0, 4])
    mask = torch.arange(6)[None, :] < lengths[:, None]
    h[~mask] = 1e6  # garbage at the padded positions must not leak into the mean
    got = m.masked_mean_pool(h, mask)
    assert got.shape == (4, 3)
    assert torch.isfinite(got).all(), "a row with no real token must give zeros, not nan"
    torch.testing.assert_close(got, loop_masked_mean(h, mask))
    torch.testing.assert_close(got[2], torch.zeros(3, dtype=torch.float64))


def test_end_to_end_pooling_ignores_padding():
    ds = m.SequenceDataset([[1, 2], [3, 4, 5, 6]], [0, 1])
    b = m.pad_collate([ds[0], ds[1]], pad_value=0)
    emb = torch.nn.Embedding(10, 4)
    pooled = m.masked_mean_pool(emb(b["tokens"]), b["mask"])
    torch.testing.assert_close(pooled[0], emb(torch.tensor([1, 2])).mean(0))
    torch.testing.assert_close(pooled[1], emb(torch.tensor([3, 4, 5, 6])).mean(0))
