import torch

from gymlib.loader import load_for

m = load_for(__file__)

D, A = 3, 2


class Linear:
    """z' = F z + G a, applied to batches (N, D), (N, A). Counts its calls."""

    def __init__(self, F, G):
        self.F, self.G, self.calls = F, G, 0

    def __call__(self, z, a):
        self.calls += 1
        return z @ self.F.T + a @ self.G.T


def true_trajectory(F, G, z0, actions):
    zs = [z0]
    for t in range(actions.shape[1]):
        zs.append(zs[-1] @ F.T + actions[:, t] @ G.T)
    return torch.stack(zs, dim=1)  # (B, H + 1, D)


def setup(seed=0, B=4, H=6):
    g = torch.Generator().manual_seed(seed)
    F = torch.eye(D) + 0.1 * torch.randn(D, D, generator=g)
    G = torch.randn(D, A, generator=g)
    z0 = torch.randn(B, D, generator=g)
    actions = torch.randn(B, H, A, generator=g)
    return F, G, z0, actions


def test_docstring_example():
    z0 = torch.tensor([[1.0, 0.0, 0.0], [0.0, 0.6, 0.8]])  # unit norms
    actions = torch.zeros(2, 5, A)
    z_true = z0[:, None].expand(2, 6, D)
    model = Linear(1.1 * torch.eye(D), torch.zeros(D, A))
    open_loop = m.error_curve(m.rollout(model, z0, actions), z_true)
    want = torch.tensor([(1.1 ** (t + 1) - 1) ** 2 for t in range(5)])
    torch.testing.assert_close(open_loop, want, msg="open-loop error of the 1.1 z model should be (1.1^(t+1) - 1)^2")
    tf = m.error_curve(m.teacher_forced(model, z_true, actions), z_true)
    torch.testing.assert_close(tf, torch.full((5,), 0.01), msg="teacher-forced error is 0.1^2 at every step")


def test_rollout_matches_loop_reference():
    F, G, z0, actions = setup(1)
    wrong_F = F + 0.05
    got = m.rollout(Linear(wrong_F, G), z0, actions)
    assert got.shape == (4, 6, D), f"expected (B, H, D) = (4, 6, {D}), got {tuple(got.shape)}"
    torch.testing.assert_close(got, true_trajectory(wrong_F, G, z0, actions)[:, 1:],
                               msg="rollout must return zhat_1..zhat_H, feeding predictions back in")


def test_perfect_model_has_zero_error():
    F, G, z0, actions = setup(2)
    z_true = true_trajectory(F, G, z0, actions)
    err = m.error_curve(m.rollout(Linear(F, G), z0, actions), z_true)
    assert err.shape == (6,)
    assert float(err.max()) < 1e-10


def test_teacher_forced_is_one_call_and_correct():
    F, G, z0, actions = setup(3)
    z_true = true_trajectory(F, G, z0, actions)
    model = Linear(F + 0.05, G)
    got = m.teacher_forced(model, z_true, actions)
    assert model.calls == 1, f"teacher forcing needs ONE predictor call on B * H inputs, made {model.calls}"
    want = torch.stack([z_true[:, t] @ model.F.T + actions[:, t] @ G.T for t in range(6)], dim=1)
    torch.testing.assert_close(got, want, msg="out[:, t] = f(z_true[:, t], a_t)")


def test_error_curve_definition():
    g = torch.Generator().manual_seed(4)
    pred, z_true = torch.randn(5, 3, D, generator=g), torch.randn(5, 4, D, generator=g)
    want = torch.tensor([sum(float(((pred[b, t] - z_true[b, t + 1]) ** 2).sum()) for b in range(5)) / 5 for t in range(3)])
    torch.testing.assert_close(m.error_curve(pred, z_true), want, msg="err[t] = mean_b ||pred[b, t] - z_true[b, t+1]||^2")


def test_open_loop_error_compounds_but_one_step_error_does_not():
    F, G, z0, actions = setup(5, B=64, H=10)
    z_true = true_trajectory(F, G, z0, actions)
    model = Linear(F + 0.03 * torch.eye(D), G)
    open_loop = m.error_curve(m.rollout(model, z0, actions), z_true)
    one_step = m.error_curve(m.teacher_forced(model, z_true, actions), z_true)
    assert torch.all(open_loop[1:] > open_loop[:-1]), f"open-loop error should grow with the horizon: {open_loop.tolist()}"
    assert float(open_loop[-1]) > 10 * float(one_step[-1]), "open-loop error at H should dwarf the one-step error"


def test_rollout_is_differentiable_in_actions():
    F, G, z0, actions = setup(6)
    actions = actions.clone().requires_grad_()
    m.rollout(Linear(F, G), z0, actions)[:, -1].pow(2).sum().backward()
    assert actions.grad is not None and actions.grad.abs().sum() > 0, "gradient-based planners need d(rollout)/d(actions)"
    assert actions.grad[:, 0].abs().sum() > 0, "the first action must influence the final latent"
