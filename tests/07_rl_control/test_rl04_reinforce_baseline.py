import torch

from gymlib.loader import load_for

m = load_for(__file__)


def test_docstring_examples():
    lp, G = torch.tensor([-1.0, -2.0]), torch.tensor([1.0, 3.0])
    torch.testing.assert_close(m.reinforce_loss(lp, G), torch.tensor(3.5), msg="loss = -mean(returns * log_probs)")
    torch.testing.assert_close(m.reinforce_loss(lp, G, torch.tensor([1.0, 1.0])), torch.tensor(2.0),
                               msg="with baseline 1: adv = [0, 2], loss = -mean([0, -4]) = 2")


def test_loss_matches_formula_and_gradient():
    g = torch.Generator().manual_seed(0)
    logits = torch.randn(16, 3, generator=g, requires_grad=True)
    actions = torch.randint(3, (16,), generator=g)
    log_probs = torch.log_softmax(logits, dim=-1)[torch.arange(16), actions]
    returns, baseline = torch.randn(16, generator=g), torch.randn(16, generator=g)
    loss = m.reinforce_loss(log_probs, returns, baseline)
    assert loss.dim() == 0, f"the loss must be a scalar, got shape {tuple(loss.shape)}"
    torch.testing.assert_close(loss, -((returns - baseline) * log_probs).mean())
    # d loss / d log_prob_i = -(G_i - b_i) / B : the REINFORCE estimator
    (grad,) = torch.autograd.grad(m.reinforce_loss(log_probs, returns, baseline), log_probs)
    torch.testing.assert_close(grad, -(returns - baseline) / 16)


def test_baseline_gets_no_gradient():
    log_probs = torch.tensor([-0.5, -1.0, -2.0], requires_grad=True)
    returns = torch.tensor([1.0, 0.0, 2.0])
    baseline = torch.tensor([0.5, 0.5, 0.5], requires_grad=True)  # e.g. a critic's output
    m.reinforce_loss(log_probs, returns, baseline).backward()
    assert baseline.grad is None or torch.all(baseline.grad == 0), (
        f"the baseline received gradient {baseline.grad}: detach it (it is trained by its own MSE loss)"
    )
    assert log_probs.grad is not None and log_probs.grad.abs().sum() > 0, "no gradient reached log_probs"


def test_none_baseline_equals_zero_baseline():
    lp, G = torch.tensor([-0.3, -1.2, -0.7]), torch.tensor([2.0, -1.0, 0.5])
    torch.testing.assert_close(m.reinforce_loss(lp, G, None), m.reinforce_loss(lp, G, torch.zeros(3)))


def test_normalized_advantages():
    g = torch.Generator().manual_seed(1)
    lp, G, b = torch.randn(32, generator=g), torch.randn(32, generator=g) * 5 + 3, torch.randn(32, generator=g)
    adv = G - b
    want = -(((adv - adv.mean()) / (adv.std() + 1e-8)) * lp).mean()
    torch.testing.assert_close(m.reinforce_loss(lp, G, b, normalize=True), want,
                               msg="normalize: (adv - adv.mean()) / (adv.std() + 1e-8), torch's default std")
    # normalized advantages are invariant to shifting and rescaling the returns
    torch.testing.assert_close(m.reinforce_loss(lp, 10 * G + 100, 10 * b, normalize=True),
                               m.reinforce_loss(lp, G, b, normalize=True), rtol=1e-4, atol=1e-5)


def test_bandit_learns_the_best_arm_per_context():
    for bandit_seed, seed in ((0, 0), (3, 1)):
        bandit = m.ContextualBandit(n_contexts=4, n_arms=3, seed=bandit_seed)
        logits = m.train_bandit(bandit, steps=200, batch_size=64, lr=0.1, seed=seed)
        assert logits.shape == (4, 3), f"expected logits of shape (C, A) = (4, 3), got {tuple(logits.shape)}"
        assert not logits.requires_grad, "return the detached logits"
        got = logits.argmax(dim=1)
        assert torch.equal(got, bandit.best_arm), f"greedy arms {got.tolist()} != best arms {bandit.best_arm.tolist()}"
        p_best = logits.softmax(dim=1)[torch.arange(4), bandit.best_arm]
        assert p_best.min() > 0.9, f"the policy should be confident: P(best arm) per context = {p_best.tolist()}"
