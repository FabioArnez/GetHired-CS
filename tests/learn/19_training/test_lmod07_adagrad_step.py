import torch

from gymlib.loader import load_for

m = load_for(__file__)

TOL = dict(rtol=1e-9, atol=1e-10)


def tensor(values):
    return torch.tensor(values, dtype=torch.float64)


def test_examples():
    p, state = tensor([1.0, 1.0]), {}
    steps = [([3.0, -4.0], [0.5, 1.5], [9.0, 16.0]), ([4.0, 3.0], [0.1, 1.2], [25.0, 25.0])]
    for n, (g, want, total) in enumerate(steps, start=1):
        m.adagrad_step([p], [tensor(g)], state, lr=0.5)
        assert torch.allclose(state[0], tensor(total)), f"after step {n}: state[0] = {state[0].tolist()}, expected {total}"
        assert torch.allclose(p, tensor(want)), f"after step {n}: p = {p.tolist()}, expected {want}"


def test_the_callers_tensors_change_and_the_gradient_does_not():
    p, g, state = tensor([[2.0, 0.0, -1.0]]), tensor([[0.5, 0.0, -2.0]]), {}
    result = m.adagrad_step([p], [g], state, lr=0.1)
    assert result is None, f"adagrad_step returned {result!r}, expected None"
    assert p.shape == (1, 3), f"p has shape {tuple(p.shape)}, expected (1, 3)"
    assert torch.allclose(p, tensor([[1.9, 0.0, -0.9]])), (
        f"p = {p.tolist()}, expected [[1.9, 0.0, -0.9]]: change the tensor in place, and a gradient of 0 moves nothing"
    )
    assert g.tolist() == [[0.5, 0.0, -2.0]], f"the gradient was changed to {g.tolist()}"


def test_steps_become_shorter():
    p, state = tensor([0.0]), {}
    moved = []
    for _ in range(4):
        before = p.item()
        m.adagrad_step([p], [tensor([7.0])], state, lr=1.0)
        moved.append(before - p.item())
    want = [1 / t**0.5 for t in range(1, 5)]
    assert torch.allclose(tensor(moved), tensor(want)), f"four equal gradients moved p by {moved}, expected {want}"


def test_matches_torch_with_missing_gradients():
    gen = torch.Generator().manual_seed(0)
    shapes = [(4,), (2, 3), (3, 1, 2)]
    for trial in range(10):
        start = [torch.randn(s, generator=gen, dtype=torch.float64) for s in shapes]
        mine, state = [p.clone() for p in start], {}
        ref = [p.clone().requires_grad_() for p in start]
        opt = torch.optim.Adagrad(ref, lr=0.3)
        for step in range(8):
            # parameter 1 has no gradient at every third step, starting with the first
            grads = [torch.randn(s, generator=gen, dtype=torch.float64) for s in shapes]
            if step % 3 == 0:
                grads[1] = None
            m.adagrad_step(mine, grads, state, lr=0.3)
            for p, g in zip(ref, grads):
                p.grad = g
            opt.step()
            for i, (p, q) in enumerate(zip(mine, ref)):
                assert p.shape == q.shape, f"parameter {i} has shape {tuple(p.shape)}, expected {tuple(q.shape)}"
                assert torch.allclose(p, q.detach(), **TOL), (
                    f"trial {trial}, step {step}, parameter {i}: {p.tolist()}, torch.optim.Adagrad gives {q.tolist()}"
                )
