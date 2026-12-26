import torch

from gymlib.loader import load_for

m = load_for(__file__)


def reference(old, new, tile, limit):
    (height, width), (th, tw) = new.shape, tile
    numbers, content = [], []
    number = 0
    for top in range(0, height, th):
        for left in range(0, width, tw):
            cells = [(top + i, left + j) for i in range(th) for j in range(tw)]
            if any(abs(new[r, c].item() - old[r, c].item()) > limit for r, c in cells):
                numbers.append(number)
                content.append([new[r, c].item() for r, c in cells])
            number += 1
    return numbers, content


def check(old, new, tile, limit):
    kept = old.clone(), new.clone()
    got = m.changed_tiles(old, new, tile, limit)
    numbers, content = reference(*kept, tile, limit)
    label = f"changed_tiles(old, new, {tile}, limit={limit}) with pictures of shape {tuple(new.shape)}"
    assert isinstance(got, tuple) and len(got) == 2, f"{label} must return the pair (numbers, content)"
    want = (len(numbers),), (len(numbers), tile[0] * tile[1])
    shapes = tuple(tuple(t.shape) for t in got)
    assert shapes == want, f"{label} returned shapes {shapes}, expected {want}"
    assert got[0].dtype == torch.int64, f"{label}: numbers has dtype {got[0].dtype}, expected torch.int64"
    assert got[1].dtype == new.dtype, f"{label}: content has dtype {got[1].dtype}, expected {new.dtype}"
    assert got[0].tolist() == numbers, f"{label}\nold = {old.tolist()}\nnew = {new.tolist()}\nnumbers {got[0].tolist()}, expected {numbers}"
    assert got[1].tolist() == content, f"{label}\nnew = {new.tolist()}\ncontent {got[1].tolist()}, expected {content}"
    assert torch.equal(old, kept[0]) and torch.equal(new, kept[1]), f"{label} changed its input"


def example():
    old = torch.ones(4, 6, dtype=torch.int64)
    new = old.clone()
    new[0, 5], new[2, 1], new[3, 0] = 9, 2, 7
    return old, new


def test_examples():
    old, new = example()
    check(old, new, (2, 3), 0)
    check(old, new, (2, 3), 6)


def test_order_of_tiles_and_pixels():
    # every pixel is different and everything has changed: any wrong place shows
    new = torch.arange(1, 49).view(6, 8)
    for tile in ((2, 4), (3, 2), (6, 1), (1, 8), (2, 2)):
        check(torch.zeros_like(new), new, tile, 0)


def test_nothing_changed():
    old, _ = example()
    check(old, old.clone(), (2, 3), 0)


def test_darker_pixels_count_too():
    old, new = example()
    check(new, old, (2, 3), 6)
    check(new, old, (4, 2), 5)


def test_random_pictures():
    gen = torch.Generator().manual_seed(0)
    for n in range(60):
        th, tw, down, across = (int(v) for v in torch.randint(1, 5, (4,), generator=gen))
        old = torch.randint(0, 4, (th * down, tw * across), generator=gen)
        new = torch.randint(0, 4, (th * down, tw * across), generator=gen)
        if n % 2:
            old, new = old / 2, new / 2
        check(old, new, (th, tw), n % 3)
