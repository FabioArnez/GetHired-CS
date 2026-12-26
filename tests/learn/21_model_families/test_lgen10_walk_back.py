import torch

from gymlib.loader import load_for

m = load_for(__file__)


def bent_model(x, t):
    """Not a real network, but its answer depends on every number of x and on t."""
    return torch.sin(x) + x * t.reshape(-1, *[1] * (x.ndim - 1)) - 0.3


def loops(start, times):
    """The same walk for every single number, in plain Python."""
    flat = start.flatten().double()
    final, guesses = [], []
    for v in flat.tolist():
        x, seen = v, []
        for i in range(len(times) - 1):
            now = torch.tensor([times[i]], dtype=torch.float64)
            d = bent_model(torch.tensor([x], dtype=torch.float64), now).item()
            seen.append(x - times[i] * d)
            x = x - (times[i] - times[i + 1]) * d
        final.append(x)
        guesses.append(seen)
    want_final = torch.tensor(final, dtype=torch.float64).reshape(start.shape)
    want_guesses = torch.tensor(guesses, dtype=torch.float64).T.reshape(len(times) - 1, *start.shape)
    return want_final, want_guesses


def compare(result, want_final, want_guesses, label, atol=1e-9):
    assert isinstance(result, tuple) and len(result) == 2, f"{label}: expected the pair (final, guesses)"
    for name, got, want in (("final", result[0], want_final), ("guesses", result[1], want_guesses)):
        assert isinstance(got, torch.Tensor), f"{label}: {name} is a {type(got).__name__}, expected a tensor"
        assert got.shape == want.shape, f"{label}: {name} has shape {tuple(got.shape)}, expected {tuple(want.shape)}"
        assert torch.allclose(got, want.to(got.dtype), atol=atol), (
            f"{label}: {name} is {got.tolist()}, expected {want.tolist()}"
        )


def test_examples():
    start, times = torch.tensor([[-1.0]]), [1.0, 0.5, 0.0]
    knows = m.walk_back(lambda x, t: torch.full_like(x, -3.0), start, times)
    compare(knows, torch.tensor([[2.0]]), torch.tensor([[[2.0]], [[2.0]]]), "direction -3, start -1", 1e-6)
    ones = m.walk_back(lambda x, t: torch.ones_like(x), start, times)
    compare(ones, torch.tensor([[-2.0]]), torch.tensor([[[-2.0]], [[-2.0]]]), "direction 1, start -1", 1e-6)


def test_against_loops():
    g = torch.Generator().manual_seed(0)
    walks = [[1.0, 0.0], [1.0, 0.6, 0.3, 0.0], [0.9, 0.5, 0.2], [1.0, 0.9, 0.5, 0.45, 0.1, 0.0]]
    for shape in [(1, 1), (3, 2), (2, 3, 4), (2, 1, 3, 2)]:
        for times in walks:
            start = torch.randn(shape, generator=g, dtype=torch.float64)
            compare(m.walk_back(bent_model, start, times), *loops(start, times), f"start {shape}, times {times}", 1e-5)


def test_what_the_model_is_given():
    calls = []

    def model(x, t):
        assert isinstance(t, torch.Tensor), f"the model was given the time as {type(t).__name__}, expected a tensor"
        calls.append((tuple(x.shape), tuple(t.shape), t.is_floating_point(), [round(v, 4) for v in t.tolist()]))
        return torch.zeros_like(x)

    m.walk_back(model, torch.zeros(3, 2, 5), [1.0, 0.7, 0.2, 0.0])
    want = [((3, 2, 5), (3,), True, [now] * 3) for now in (1.0, 0.7, 0.2)]
    assert calls == want, f"calls of the model (shape of x, shape of t, float?, t): {calls}, expected {want}"


def test_a_true_direction_gives_the_picture_for_any_times():
    g = torch.Generator().manual_seed(1)
    picture, noise = torch.randn(2, 4, 3, generator=g).double(), torch.randn(2, 4, 3, generator=g).double()
    for times in ([1.0, 0.0], [1.0, 0.8, 0.1, 0.0]):
        final, guesses = m.walk_back(lambda x, t: noise - picture, noise, times)
        assert torch.allclose(final, picture), f"times {times}: the walk did not end at the picture"
        assert torch.allclose(guesses, picture.expand_as(guesses)), f"times {times}: a guess differs from the picture"


def test_two_possible_pictures():
    # the only pictures are -1 and 1; the best guess of the picture is an average of the two, weighted by probability
    def model(x, t):
        time = t.reshape(-1, 1)
        picture = torch.tanh((1 - time) * x / time**2)
        return (x - picture) / time  # follows from x = (1 - t) * picture + t * noise

    start = torch.tensor([[-1.3], [-0.4], [0.6], [1.7]], dtype=torch.float64)
    final, guesses = m.walk_back(model, start, [i / 40 for i in range(40, -1, -1)])
    assert torch.allclose(guesses[0], torch.zeros(4, 1, dtype=torch.float64), atol=1e-9), (
        f"in pure noise both pictures are equally likely, so the first guess must be 0, got {guesses[0].tolist()}"
    )
    assert torch.allclose(final, start.sign(), atol=1e-3), f"the walk ended at {final.tolist()}, expected {start.sign().tolist()}"


def test_no_record_and_start_unchanged():
    w = torch.tensor(0.5, requires_grad=True)
    start = torch.tensor([[1.0, -2.0], [0.5, 3.0]])
    before = start.clone()
    final, guesses = m.walk_back(lambda x, t: w * x, start, [1.0, 0.5, 0.0])
    assert not final.requires_grad and not guesses.requires_grad, "the walk was recorded for a backward pass"
    assert torch.equal(start, before), f"start was changed from {before.tolist()} to {start.tolist()}"
