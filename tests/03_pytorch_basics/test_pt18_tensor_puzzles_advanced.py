import ast
import inspect
import textwrap

import pytest
import torch

from gymlib.loader import load_for

m = load_for(__file__)

# In puzzle order: a puzzle may call only the given helpers and the puzzles before it.
PUZZLES = ["compress", "pad_to", "sequence_mask", "bincount", "scatter_add", "flatten", "linspace", "heaviside",
           "repeat", "bucketize"]
GIVEN = {"arange", "where", "max", "ones", "outer", "eye", "triu", "cumsum"}
BANNED = (ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp, ast.IfExp)


def check(call: str, got, want: torch.Tensor) -> None:
    """Exact for integers (int64 must stay int64), default float tolerances otherwise."""
    assert isinstance(got, torch.Tensor), f"{call} returned {type(got).__name__}, expected a tensor"
    torch.testing.assert_close(
        got,
        want,
        msg=lambda detail: f"{call}\n  got:      {got.tolist()}  {got.dtype}\n"
        f"  expected: {want.tolist()}  {want.dtype}\n{detail}",
    )


def rng(seed: int) -> torch.Generator:
    return torch.Generator().manual_seed(seed)


def sizes(gen: torch.Generator, count: int = 15, high: int = 7) -> list[tuple[int, int]]:
    """Random (i, j) pairs with 1 <= i, j < high."""
    return [tuple(torch.randint(1, high, (2,), generator=gen).tolist()) for _ in range(count)]


def ints(gen: torch.Generator, *shape: int) -> torch.Tensor:
    return torch.randint(-5, 6, shape, generator=gen)


# ---------------------------------------------------------------- the rules


@pytest.mark.parametrize("name", PUZZLES)
def test_follows_the_rules(name):
    source = textwrap.dedent(inspect.getsource(getattr(m, name)))
    func = ast.parse(source).body[0]
    assert isinstance(func, ast.FunctionDef), f"{name} must be a plain `def` function"
    body = func.body
    if len(body) > 1 and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
        body = body[1:]  # a docstring is fine
    assert len(body) == 1 and isinstance(body[0], ast.Return) and body[0].value is not None, (
        f"{name}: the body must be ONE line, `return <expression>` (found {len(body)} statement(s), "
        f"first: {type(body[0]).__name__})"
    )
    expr = ast.get_source_segment(source, body[0].value)
    assert "\n" not in expr, f"{name}: the returned expression must fit on one line"
    assert len(expr) < 80, f"{name}: the returned expression has {len(expr)} characters (limit 79):\n  {expr}"
    allowed = GIVEN | set(PUZZLES[: PUZZLES.index(name)])
    for node in ast.walk(body[0].value):
        if isinstance(node, ast.Call):
            assert isinstance(node.func, ast.Name) and node.func.id in allowed, (
                f"{name}: calls {ast.unparse(node.func)}(...); the only calls allowed here are {sorted(allowed)}"
            )
        if isinstance(node, ast.Attribute):
            assert node.attr == "shape", f"{name}: uses .{node.attr} in {ast.unparse(node)}; only .shape is allowed"
        assert not isinstance(node, BANNED), (
            f"{name}: no lambdas, comprehensions or `x if c else y` (use where): {ast.unparse(node)}"
        )


# ---------------------------------------------------------------- the puzzles


def ref_compress(g, v):
    kept = [x for x, keep in zip(v.tolist(), g.tolist()) if keep]
    return torch.tensor(kept + [0] * (len(v) - len(kept)), dtype=v.dtype)


def test_compress():
    t, f = True, False
    cases = [([t, f, t, t], [5, 6, 7, 8]), ([t], [3]), ([f], [3]), ([f, f, f], [1, 2, 3]), ([t, t], [-1, 2]),
             ([f, t], [4, -9])]
    cases = [(torch.tensor(g), torch.tensor(v)) for g, v in cases]
    gen = rng(11)
    for i, _ in sizes(gen):
        cases.append((torch.rand(i, generator=gen) > 0.5, ints(gen, i)))
    for g, v in cases:
        check(f"compress({g.tolist()}, {v.tolist()}, {len(v)})", m.compress(g, v, len(v)), ref_compress(g, v))


def ref_pad_to(a, j):
    head = a.tolist()[:j]
    return torch.tensor(head + [0] * (j - len(head)), dtype=a.dtype)


def test_pad_to():
    cases = [([1, 2, 3], 5), ([1, 2, 3], 2), ([1, 2, 3], 3), ([7], 1), ([7], 4), ([7, 8, 9], 1)]
    cases = [(torch.tensor(a), j) for a, j in cases]
    gen = rng(12)
    cases += [(ints(gen, i), j) for i, j in sizes(gen)]
    for a, j in cases:
        check(f"pad_to({a.tolist()}, {len(a)}, {j})", m.pad_to(a, len(a), j), ref_pad_to(a, j))


def ref_sequence_mask(values, length):
    out = torch.zeros_like(values)
    for r, n in enumerate(length.tolist()):
        out[r, :n] = values[r, :n]
    return out


def test_sequence_mask():
    cases = [([[1, 2, 3], [4, 5, 6]], [1, 3]), ([[5]], [0]), ([[5]], [1]), ([[1, 2, 3], [4, 5, 6]], [0, 0]),
             ([[1], [2], [3]], [1, 0, 1])]
    cases = [(torch.tensor(v), torch.tensor(n)) for v, n in cases]
    gen = rng(13)
    for i, j in sizes(gen):
        cases.append((ints(gen, i, j), torch.randint(0, j + 1, (i,), generator=gen)))
    for values, length in cases:
        call = f"sequence_mask({values.tolist()}, {length.tolist()})"
        check(call, m.sequence_mask(values, length), ref_sequence_mask(values, length))


def test_bincount():
    cases = [([0, 2, 2, 3], 5), ([0], 1), ([0, 0, 0], 1), ([2], 4), ([3, 1, 3, 1, 3], 4)]
    cases = [(torch.tensor(a), j) for a, j in cases]
    gen = rng(14)
    cases += [(torch.randint(0, j, (i,), generator=gen), j) for i, j in sizes(gen)]
    for a, j in cases:
        check(f"bincount({a.tolist()}, {j})", m.bincount(a, j), torch.bincount(a, minlength=j))


def test_scatter_add():
    cases = [([5, 1, 7, 2], [0, 2, 0, 1], 3), ([4], [0], 1), ([4], [2], 3), ([-3, 3, 5], [1, 1, 1], 2)]
    cases = [(torch.tensor(v), torch.tensor(link), j) for v, link, j in cases]
    gen = rng(15)
    cases += [(ints(gen, i), torch.randint(0, j, (i,), generator=gen), j) for i, j in sizes(gen)]
    for values, link, j in cases:
        want = torch.zeros(j, dtype=values.dtype).index_add_(0, link, values)
        check(f"scatter_add({values.tolist()}, {link.tolist()}, {j})", m.scatter_add(values, link, j), want)


def test_flatten():
    cases = [torch.tensor([[1, 2, 3], [4, 5, 6]]), torch.tensor([[9]]), torch.tensor([[1, 2, 3]]),
             torch.tensor([[1], [2], [3]])]
    gen = rng(16)
    cases += [ints(gen, i, j) for i, j in sizes(gen)]
    for a in cases:
        i, j = a.shape
        check(f"flatten({a.tolist()}, {i}, {j})", m.flatten(a, i, j), a.reshape(-1))


def test_linspace():
    cases = [(0.0, 1.0, 5), (2.5, -1.0, 1), (-1.0, 3.0, 2), (4.0, 4.0, 3), (1.0, 0.0, 6)]
    gen = rng(17)
    for _ in range(15):
        lo, hi = torch.randn(2, generator=gen).tolist()
        cases.append((lo, hi, int(torch.randint(1, 9, (1,), generator=gen))))
    for lo, hi, n in cases:
        got = m.linspace(torch.tensor([lo]), torch.tensor([hi]), n)
        check(f"linspace(tensor([{lo}]), tensor([{hi}]), {n})", got, torch.linspace(lo, hi, n))


def test_heaviside():
    cases = [([-2.0, 0.0, 3.0], [0.5, 0.5, 0.5]), ([0.0], [7.0]), ([-0.5], [7.0]), ([2.0], [7.0]),
             ([0.0, 0.0], [-1.0, 0.25])]
    cases = [(torch.tensor(a), torch.tensor(b)) for a, b in cases]
    gen = rng(18)
    for i, _ in sizes(gen):
        a = torch.randint(-1, 2, (i,), generator=gen) * torch.rand(i, generator=gen).add(0.1)  # many exact zeros
        cases.append((a, torch.randn(i, generator=gen)))
    for a, b in cases:
        check(f"heaviside({a.tolist()}, {b.tolist()})", m.heaviside(a, b), torch.heaviside(a, b))


def test_repeat():
    cases = [([1, 2, 3], 2), ([1, 2, 3], 1), ([4], 1), ([4], 3)]
    cases = [(torch.tensor(a), d) for a, d in cases]
    gen = rng(19)
    cases += [(ints(gen, i), d) for i, d in sizes(gen)]
    for a, d in cases:
        check(f"repeat({a.tolist()}, tensor([{d}]))", m.repeat(a, torch.tensor([d])), a.repeat(d, 1))


def test_bucketize():
    cases = [([0, 3, 5, 9], [1, 3, 5, 7]), ([0], [1]), ([1], [1]), ([2], [1]), ([-5, 5], [0, 0, 0]),
             ([3, 3], [3, 4])]
    cases = [(torch.tensor(v), torch.tensor(b)) for v, b in cases]
    gen = rng(20)
    for i, j in sizes(gen):
        cases.append((ints(gen, i), ints(gen, j).sort().values))  # small range: many ties with v
    for v, bounds in cases:
        want = torch.bucketize(v, bounds, right=True)
        check(f"bucketize({v.tolist()}, {bounds.tolist()})", m.bucketize(v, bounds), want)
