import ast
import inspect
import textwrap

import pytest
import torch

from gymlib.loader import load_for

m = load_for(__file__)

# In puzzle order: a puzzle may call only the ones before it.
PUZZLES = ["ones", "sum_", "outer", "diag", "eye", "triu", "cumsum", "diff", "vstack", "roll", "flip"]
GIVEN = {"arange", "where", "max"}
BANNED = (ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp, ast.IfExp)


def check(call: str, got, want: torch.Tensor) -> None:
    """Exact comparison (int64 must stay int64) with a message that shows the call."""
    assert isinstance(got, torch.Tensor), f"{call} returned {type(got).__name__}, expected a tensor"
    torch.testing.assert_close(
        got,
        want,
        msg=lambda detail: f"{call}\n  got:      {got.tolist()}  {got.dtype}\n"
        f"  expected: {want.tolist()}  {want.dtype}\n{detail}",
    )


def random_vectors(seed: int, count: int = 15) -> list[torch.Tensor]:
    """int64 vectors of length 1..6 with entries in [-5, 5]."""
    gen = torch.Generator().manual_seed(seed)
    sizes = torch.randint(1, 7, (count,), generator=gen).tolist()
    return [torch.randint(-5, 6, (n,), generator=gen) for n in sizes]


def vectors(*examples: list[int], seed: int) -> list[torch.Tensor]:
    """Docstring examples, a size-1 vector, then seeded random ones."""
    return [torch.tensor(e) for e in examples] + [torch.tensor([-4])] + random_vectors(seed)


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


@pytest.mark.parametrize("i", [1, 2, 3, 6])
def test_ones(i):
    check(f"ones({i})", m.ones(i), torch.ones(i, dtype=torch.int64))


def test_sum_():
    for a in vectors([1, 2, 3], seed=1):
        check(f"sum_({a.tolist()})", m.sum_(a), a.sum().reshape(1))


def test_outer():
    pairs = [(torch.tensor([1, 2]), torch.tensor([3, 4, 5])), (torch.tensor([3]), torch.tensor([-2]))]
    rand = random_vectors(seed=2, count=20)
    pairs += list(zip(rand[::2], rand[1::2]))
    for a, b in pairs:
        check(f"outer({a.tolist()}, {b.tolist()})", m.outer(a, b), torch.outer(a, b))


def test_diag():
    gen = torch.Generator().manual_seed(3)
    mats = [torch.tensor([[1, 2], [3, 4]]), torch.tensor([[7]])]
    mats += [torch.randint(-5, 6, (n, n), generator=gen) for n in (2, 3, 4, 5, 6)]
    for a in mats:
        check(f"diag({a.tolist()})", m.diag(a), torch.diagonal(a))


@pytest.mark.parametrize("j", [1, 2, 3, 5])
def test_eye(j):
    check(f"eye({j})", m.eye(j), torch.eye(j, dtype=torch.int64))


@pytest.mark.parametrize("j", [1, 2, 3, 5])
def test_triu(j):
    check(f"triu({j})", m.triu(j), torch.ones(j, j, dtype=torch.int64).triu())


def test_cumsum():
    for a in vectors([1, 2, 3, 4], seed=4):
        check(f"cumsum({a.tolist()})", m.cumsum(a), a.cumsum(0))


def test_diff():
    for a in vectors([1, 4, 9, 16], seed=5):
        want = torch.diff(a, prepend=torch.zeros(1, dtype=a.dtype))
        check(f"diff({a.tolist()}, {len(a)})", m.diff(a, len(a)), want)


def test_vstack():
    pairs = [(torch.tensor([1, 2, 3]), torch.tensor([4, 5, 6])), (torch.tensor([1]), torch.tensor([2]))]
    pairs += [(a, torch.randint(-5, 6, a.shape, generator=torch.Generator().manual_seed(k)))
              for k, a in enumerate(random_vectors(seed=6))]
    for a, b in pairs:
        check(f"vstack({a.tolist()}, {b.tolist()})", m.vstack(a, b), torch.stack([a, b]))


def test_roll():
    for a in vectors([1, 2, 3, 4], seed=7):
        check(f"roll({a.tolist()}, {len(a)})", m.roll(a, len(a)), torch.roll(a, -1))


def test_flip():
    for a in vectors([1, 2, 3], seed=8):
        check(f"flip({a.tolist()}, {len(a)})", m.flip(a, len(a)), a.flip(0))
