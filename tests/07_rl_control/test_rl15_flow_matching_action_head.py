import math

import torch
import torch.nn as nn
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


class Field(nn.Module):
    """An analytic velocity field v(x, t, obs) with the model interface; records the times it was called at."""

    def __init__(self, fn, horizon, act_dim):
        super().__init__()
        self.fn, self.horizon, self.act_dim = fn, horizon, act_dim
        self.dummy = nn.Parameter(torch.zeros(()))  # so next(model.parameters()) works if you use it
        self.times = []

    def forward(self, x_t, t, obs):
        B = obs.shape[0]
        assert torch.is_tensor(t) and t.shape == (B,), f"t must be a (B,) = ({B},) tensor, got {getattr(t, 'shape', t)}"
        assert x_t.shape == (B, self.horizon, self.act_dim), f"x_t must be (B, H, A), got {tuple(x_t.shape)}"
        assert torch.all(t == t[0]), "during sampling every sample is at the same time t_k"
        self.times.append(float(t[0]))
        return self.fn(x_t, t.reshape(B, 1, 1).to(x_t.dtype), obs) + 0 * self.dummy


def initial_noise(B, H, A, seed):
    return torch.randn(B, H, A, generator=torch.Generator().manual_seed(seed))


# ----------------------------------------------------------------------------- linear_path


def test_linear_path_docstring_example():
    x0, x1 = torch.tensor([[[0.0]], [[2.0]]]), torch.tensor([[[1.0]], [[-2.0]]])
    x_t, u = m.linear_path(x0, x1, torch.tensor([0.25, 0.5]))
    torch.testing.assert_close(x_t, torch.tensor([[[0.25]], [[0.0]]]), msg="x_t = (1 - t) x0 + t x1")
    torch.testing.assert_close(u, torch.tensor([[[1.0]], [[-4.0]]]), msg="u = x1 - x0 (points from noise to data)")


def test_linear_path_one_time_per_sample():
    g = torch.Generator().manual_seed(0)
    for shape in ((5, 3, 2), (4, 7), (3, 2, 2, 2)):  # t must broadcast over ANY trailing dims
        x0, x1 = torch.randn(shape, generator=g), torch.randn(shape, generator=g)
        t = torch.rand(shape[0], generator=g)
        x_t, u = m.linear_path(x0, x1, t)
        assert x_t.shape == shape and u.shape == shape, f"shapes {tuple(x_t.shape)}, {tuple(u.shape)} != {shape}"
        for b in range(shape[0]):  # per-sample loop reference
            torch.testing.assert_close(x_t[b], (1 - t[b]) * x0[b] + t[b] * x1[b],
                                       msg=f"sample {b} of shape {shape}: t[b] must scale the whole sample")
        torch.testing.assert_close(u, x1 - x0)
    x_t, _ = m.linear_path(x0, x1, torch.zeros(3))
    torch.testing.assert_close(x_t, x0, msg="t = 0 is the noise end")
    x_t, _ = m.linear_path(x0, x1, torch.ones(3))
    torch.testing.assert_close(x_t, x1, msg="t = 1 is the data end")


# ----------------------------------------------------------------------------- flow_matching_loss


def test_loss_replays_the_generator():
    torch.manual_seed(0)
    model = m.VelocityMLP(act_dim=3, horizon=4, obs_dim=5)
    g = torch.Generator().manual_seed(1)
    obs, actions = torch.randn(6, 5, generator=g), torch.randn(6, 4, 3, generator=g)

    loss = m.flow_matching_loss(model, obs, actions, generator=torch.Generator().manual_seed(7))

    g = torch.Generator().manual_seed(7)
    x0 = torch.randn(actions.shape, generator=g)  # first the noise ...
    t = torch.rand(6, generator=g)  # ... then one time per sample
    tb = t[:, None, None]
    want = ((model((1 - tb) * x0 + tb * actions, t, obs) - (actions - x0)) ** 2).mean()
    assert loss.shape == (), f"the loss must be a scalar, got shape {tuple(loss.shape)}"
    torch.testing.assert_close(loss, want, msg="expected mean((v(x_t, t, obs) - (x1 - x0))^2) with x0 drawn "
                               "BEFORE t from the generator (and t of shape (B,))")


def test_loss_structure_with_a_spy_model():
    """Order-independent checks: recover x0 from what the model saw and recompute the loss."""
    B, H, A, O = 4000, 2, 3, 2
    g = torch.Generator().manual_seed(2)
    actions = 3.0 + 0.5 * torch.randn(B, H, A, generator=g, dtype=torch.float64)
    obs = torch.randn(B, O, generator=g, dtype=torch.float64)
    seen = {}

    class Spy(nn.Module):
        def __init__(self):
            super().__init__()
            self.horizon, self.act_dim = H, A
            self.w = nn.Parameter(torch.tensor(0.5, dtype=torch.float64))

        def forward(self, x_t, t, o):
            seen.update(x_t=x_t.detach(), t=t.detach(), obs=o)
            return self.w * x_t + t.reshape(-1, 1, 1) - o.sum(-1).reshape(-1, 1, 1)

    spy = Spy()
    loss = m.flow_matching_loss(spy, obs, actions, generator=torch.Generator().manual_seed(3))
    t, x_t = seen["t"], seen["x_t"]
    assert t.shape == (B,), f"the model must get one time per sample, shape (B,) = ({B},), got {tuple(t.shape)}"
    assert x_t.shape == (B, H, A), f"x_t must be shaped like the actions, got {tuple(x_t.shape)}"
    assert seen["obs"] is obs or torch.equal(seen["obs"], obs), "pass obs to the model unchanged"
    assert 0 <= t.min() and t.max() < 1 and abs(t.mean() - 0.5) < 0.03 and abs(t.std() - 12**-0.5) < 0.03, (
        f"t should be U(0, 1): got min {t.min():.3f}, max {t.max():.3f}, mean {t.mean():.3f}, std {t.std():.3f}"
    )
    tb = t.reshape(B, 1, 1).to(torch.float64)
    x0 = (x_t - tb * actions) / (1 - tb)  # invert x_t = (1 - t) x0 + t x1
    assert abs(x0.mean()) < 0.05 and abs(x0.std() - 1) < 0.05, (
        f"x0 recovered from x_t = (1 - t) x0 + t x1 has mean {x0.mean():.3f}, std {x0.std():.3f}; expected "
        "N(0, 1) noise (is x_t on the straight line from the noise at t = 0 to the actions at t = 1?)"
    )
    with torch.no_grad():
        out = spy(x_t, t, obs)
    want = ((out - (actions - x0)) ** 2).mean()
    torch.testing.assert_close(loss.detach().to(torch.float64), want, rtol=1e-6, atol=1e-6,
                               msg="loss must be the MEAN over all elements of (v - (x1 - x0))^2")


def test_loss_gradient_reaches_the_model():
    torch.manual_seed(0)
    model = m.VelocityMLP(act_dim=2, horizon=3, obs_dim=4)
    obs, actions = torch.randn(8, 4), torch.randn(8, 3, 2)
    m.flow_matching_loss(model, obs, actions, generator=torch.Generator().manual_seed(0)).backward()
    for name, p in model.named_parameters():
        assert p.grad is not None and p.grad.abs().sum() > 0, f"no gradient reached {name}"


# ----------------------------------------------------------------------------- sample_actions


def test_sampler_starts_from_generator_noise():
    zero = Field(lambda x, t, o: torch.zeros_like(x), horizon=4, act_dim=3)
    obs = torch.zeros(5, 2)
    got = m.sample_actions(zero, obs, n_steps=3, generator=torch.Generator().manual_seed(11))
    assert got.shape == (5, 4, 3), f"samples must be (B, model.horizon, model.act_dim), got {tuple(got.shape)}"
    torch.testing.assert_close(got, initial_noise(5, 4, 3, seed=11),
                               msg="with v = 0 the sample is the initial noise torch.randn(B, H, A, generator=g)")
    again = m.sample_actions(zero, obs, n_steps=3, generator=torch.Generator().manual_seed(11))
    other = m.sample_actions(zero, obs, n_steps=3, generator=torch.Generator().manual_seed(12))
    assert torch.equal(got, again), "the same generator seed must give the same samples"
    assert not torch.allclose(got, other), "a different seed must give different samples"


def test_sampler_constant_field_is_exact():
    field = Field(lambda x, t, o: o[:, :1, None].expand_as(x), horizon=2, act_dim=3)  # v = obs[:, 0]
    obs = torch.tensor([[1.5, 0.0], [-2.0, 0.0], [0.25, 0.0]])
    for n in (1, 3, 10):
        got = m.sample_actions(field, obs, n_steps=n, generator=torch.Generator().manual_seed(n))
        want = initial_noise(3, 2, 3, seed=n) + obs[:, :1, None]
        torch.testing.assert_close(got, want, msg=f"constant field, n_steps={n}: steps of dt = 1/n must add up "
                                   "to t = 1 (and obs must reach the model)")


def test_sampler_time_grid_and_euler_error():
    for n in (1, 4, 7):
        field = Field(lambda x, t, o: 2 * t.expand_as(x), horizon=1, act_dim=2)  # exact solution: x0 + 1
        got = m.sample_actions(field, torch.zeros(3, 1), n_steps=n, generator=torch.Generator().manual_seed(0))
        want_times = [k / n for k in range(n)]
        assert len(field.times) == n, f"n_steps={n}: expected {n} model calls, got {len(field.times)}"
        assert all(abs(a - b) < 1e-6 for a, b in zip(field.times, want_times)), (
            f"n_steps={n}: the field must be evaluated at t_k = k / n = {want_times}, got {field.times}"
        )
        torch.testing.assert_close(got, initial_noise(3, 1, 2, seed=0) + (n - 1) / n,
                                   msg=f"v = 2t, n_steps={n}: Euler gives x0 + (n - 1) / n")


def test_sampler_linear_field_matches_euler():
    field = Field(lambda x, t, o: x, horizon=3, act_dim=1)  # dx/dt = x: Euler gives x0 * (1 + 1/n)^n
    for n in (2, 10):
        got = m.sample_actions(field, torch.zeros(4, 1), n_steps=n, generator=torch.Generator().manual_seed(5))
        want = initial_noise(4, 3, 1, seed=5) * (1 + 1 / n) ** n
        torch.testing.assert_close(got, want, msg=f"dx/dt = x, n_steps={n}: expected x0 * (1 + 1/n)^n "
                                   "(the field is evaluated at the CURRENT x)")


def test_sampler_point_mass_field_lands_exactly():
    target = torch.tensor([[[0.5], [-1.0]], [[2.0], [0.0]]])  # one target chunk per observation
    field = Field(lambda x, t, o: (target - x) / (1 - t), horizon=2, act_dim=1)  # optimal field for a Dirac
    for n in (1, 4):
        got = m.sample_actions(field, torch.zeros(2, 1), n_steps=n, generator=torch.Generator().manual_seed(n))
        torch.testing.assert_close(got, target, msg=f"straight-line field to a single point, n_steps={n}: "
                                   "Euler must land exactly on the target")


# ----------------------------------------------------------------------------- the multimodality argument


def test_flow_covers_both_modes_while_mse_regression_averages_them():
    obs, actions = m.make_obstacle_data(512, horizon=2, seed=0)
    model = m.train_flow_policy(obs, actions, steps=300, lr=3e-3, seed=0)

    g = torch.Generator().manual_seed(123)
    N = 400
    s_obst = m.sample_actions(model, torch.ones(N, 1), n_steps=10, generator=g)[..., 0]  # (N, H)
    s_clear = m.sample_actions(model, torch.zeros(N, 1), n_steps=10, generator=g)[..., 0]
    assert s_obst.shape == (N, 2)
    left = ((s_obst + 1).abs() < 0.35).all(1).float().mean().item()  # whole chunk near -1
    right = ((s_obst - 1).abs() < 0.35).all(1).float().mean().item()
    straight = (s_obst.mean(1).abs() < 0.5).float().mean().item()
    clear = (s_clear.abs() < 0.35).all(1).float().mean().item()
    assert left > 0.25 and right > 0.25, (
        f"obstacle: {left:.0%} of the sampled chunks swerve left and {right:.0%} right; both modes should "
        "appear (about 50% each)"
    )
    assert straight < 0.2, f"obstacle: {straight:.0%} of the samples go (roughly) straight into it"
    assert clear > 0.75, f"clear road: only {clear:.0%} of the samples go straight; is obs reaching the model?"

    # The baseline: deterministic regression with MSE learns E[a | obs] = 0 when there is an obstacle.
    torch.manual_seed(0)
    reg = nn.Sequential(nn.Linear(1, 64), nn.SiLU(), nn.Linear(64, 64), nn.SiLU(), nn.Linear(64, 2))
    opt = torch.optim.Adam(reg.parameters(), lr=3e-3)
    for _ in range(200):
        loss = F.mse_loss(reg(obs), actions[..., 0])
        opt.zero_grad()
        loss.backward()
        opt.step()
    with torch.no_grad():
        pred = reg(torch.ones(1, 1))
    assert pred.abs().max() < 0.25, f"the MSE regressor should collapse to the mean ~0, got {pred.tolist()}"
    assert s_obst.abs().mean() > 0.6 > pred.abs().mean() + 0.3, "the flow samples swerve, the regressor does not"
    assert math.isfinite(s_obst.sum().item())
