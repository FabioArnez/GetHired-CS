import math

import torch

from gymlib.loader import load_for

m = load_for(__file__)


def leaf(values):
    return torch.tensor(values, dtype=torch.float64, requires_grad=True)


def close(got, want):
    want = torch.as_tensor(want, dtype=torch.float64)
    return got.shape == want.shape and torch.allclose(got.detach(), want, rtol=1e-9, atol=1e-10)


def reference(p, g, memory, lr, betas, wd):
    """One number at a time, in plain Python: returns the new value and the new memory."""
    mix = betas[0] * memory + (1 - betas[0]) * g
    sign = 0.0 if mix == 0 else math.copysign(1.0, mix)
    return p - lr * wd * p - lr * sign, betas[1] * memory + (1 - betas[1]) * g


def test_examples():
    for wd, want in ((0.0, [0.9, -1.9, 4.0]), (0.5, [0.85, -1.8, 3.8])):
        p, state = leaf([1.0, -2.0, 4.0]), {}
        p.grad = torch.tensor([0.3, -50.0, 0.0], dtype=torch.float64)
        m.lion_step([p], state, lr=0.1, weight_decay=wd)
        assert close(p, want), f"weight_decay={wd}: p = {p.tolist()}, expected {want}"
        assert close(state[0], [0.003, -0.5, 0.0]), f"state[0] = {state[0].tolist()}, expected [0.003, -0.5, 0.0]"


def test_the_direction_uses_the_old_memory():
    p, state = leaf([1.0]), {}
    for grad, want, memory in ((4.0, 0.9, 2.0), (-1.0, 0.8, 0.5), (-1.0, 0.9, -0.25)):
        p.grad = torch.tensor([grad], dtype=torch.float64)
        m.lion_step([p], state, lr=0.1, betas=(0.5, 0.5))
        assert close(p, [want]), f"betas (0.5, 0.5), after the gradient {grad}: p = {p.tolist()}, expected [{want}]"
        assert close(state[0], [memory]), f"after the gradient {grad}: state[0] = {state[0].tolist()}, expected [{memory}]"


def test_parameters_stay_leaves_and_gradients_stay():
    p = leaf([[1.0, 2.0, 3.0]])
    (p**2).sum().backward()
    result = m.lion_step([p], {}, lr=0.5, weight_decay=0.1)
    assert result is None, f"lion_step returned {result!r}, expected None"
    assert close(p, [[0.45, 1.4, 2.35]]), f"p = {p.tolist()}, expected [[0.45, 1.4, 2.35]]: change the tensor in place"
    assert p.is_leaf and p.requires_grad, "after the step p must still be a leaf that requires grad"
    assert p.grad.tolist() == [[2.0, 4.0, 6.0]], f"p.grad was changed to {p.grad.tolist()}"


def test_a_parameter_without_a_gradient_is_left_alone():
    p, q, state = leaf([5.0, 5.0]), leaf([[5.0]]), {}
    q.grad = torch.tensor([[2.0]], dtype=torch.float64)
    m.lion_step([p, q], state, lr=0.1, weight_decay=0.2)
    assert close(p, [5.0, 5.0]), f"p has no gradient but became {p.tolist()}: no move and no weight decay"
    assert 0 not in state, "a parameter without a gradient gets no memory"
    assert close(q, [[4.8]]), f"q = {q.tolist()}, expected [[4.8]]"


def test_random_runs_match_the_reference():
    gen = torch.Generator().manual_seed(0)
    shapes = [(3,), (2, 4), (2, 1, 3)]
    for lr, betas, wd in ((0.1, (0.9, 0.99), 0.0), (0.02, (0.5, 0.8), 0.3), (0.3, (0.95, 0.6), 1.0)):
        params = [torch.randn(s, generator=gen, dtype=torch.float64).requires_grad_() for s in shapes]
        want = [p.detach().flatten().tolist() for p in params]
        memory = [[0.0] * len(w) for w in want]
        state = {}
        for step in range(12):
            for i, p in enumerate(params):
                missing = i == 1 and step % 4 == 2
                p.grad = None if missing else torch.randn(p.shape, generator=gen, dtype=torch.float64)
                if missing:
                    continue
                for k, g in enumerate(p.grad.flatten().tolist()):
                    want[i][k], memory[i][k] = reference(want[i][k], g, memory[i][k], lr, betas, wd)
            m.lion_step(params, state, lr=lr, betas=betas, weight_decay=wd)
            for i, p in enumerate(params):
                label = f"lr={lr}, betas={betas}, weight_decay={wd}, step {step}, parameter {i}"
                expected = torch.tensor(want[i], dtype=torch.float64).reshape(shapes[i])
                assert p.shape == expected.shape, f"{label}: shape {tuple(p.shape)}, expected {tuple(expected.shape)}"
                assert close(p, expected), f"{label}: p = {p.tolist()}, expected {expected.tolist()}"
