import torch
import torch.nn as nn

from gymlib.loader import load_for

m = load_for(__file__)


def buffers(model):
    return {n: b.clone() for n, b in model.named_buffers()}


def assert_buffers_unchanged(before, model, what):
    for n, b in model.named_buffers():
        assert torch.equal(before[n], b), f"{what} changed the buffer {n}"


def trained_model(p=0.2, steps=30):
    """A model with non-trivial BatchNorm statistics, trained by hand (independent of m.train)."""
    torch.manual_seed(0)
    model = m.Net(p=p)
    x, y = m.make_blobs(200, seed=1)
    opt = torch.optim.Adam(model.parameters(), lr=1e-2)
    model.train()
    for _ in range(steps):
        loss = nn.functional.cross_entropy(model(x[:64]), y[:64])
        opt.zero_grad()
        loss.backward()
        opt.step()
    return model


# ---------------------------------------------------------------- evaluate


def test_evaluate_does_not_change_the_model():
    model = trained_model()
    model.train()  # a caller may hand over a model in either mode
    x, y = m.make_blobs(100, seed=2)
    before = buffers(model)
    m.evaluate(model, x, y)
    assert_buffers_unchanged(before, model, "evaluate()")


def test_evaluate_matches_manual_eval_mode_accuracy():
    model = trained_model()
    model.train()
    x, y = m.make_blobs(100, seed=2)
    ref = trained_model()
    ref.eval()
    with torch.no_grad():
        want = (ref(x).argmax(1) == y).float().mean().item()
    got = m.evaluate(model, x, y)
    assert abs(got - want) < 1e-6, f"evaluate() = {got:.4f}, eval-mode accuracy = {want:.4f}"


def test_evaluate_works_on_a_single_example_and_is_batch_independent():
    model = trained_model()
    model.train()
    x, y = m.make_blobs(20, seed=3)
    per_example = [m.evaluate(model, x[i : i + 1], y[i : i + 1]) for i in range(len(x))]
    together = m.evaluate(model, x, y)
    assert abs(sum(per_example) / len(x) - together) < 1e-6, "accuracy must not depend on the batch size"


# ---------------------------------------------------------------- train


def test_batchnorm_statistics_updated_once_per_training_step():
    torch.manual_seed(0)
    model = m.Net()
    x, y = m.make_blobs(300, seed=0)
    xv, yv = m.make_blobs(100, seed=5)
    history = m.train(model, x, y, xv, yv, steps=60, eval_every=10)
    assert len(history) == 6
    n = model.bn.num_batches_tracked.item()
    assert n == 60, (
        f"BatchNorm counted {n} training-mode forward passes for 60 training steps "
        f"(evaluation must not count, and every training step must)"
    )


def test_training_learns():
    torch.manual_seed(0)
    model = m.Net()
    x, y = m.make_blobs(300, seed=0)
    xv, yv = m.make_blobs(200, seed=6)
    history = m.train(model, x, y, xv, yv)
    assert history[-1] > 0.9, f"validation accuracy history {history}"


# ---------------------------------------------------------------- MC dropout


def test_mc_dropout_does_not_touch_batchnorm_statistics():
    model = trained_model(p=0.3)
    x, _ = m.make_blobs(50, seed=7)
    before = buffers(model)
    m.mc_dropout_predict(model, x * 2.0, n_samples=10)  # a shifted "test" distribution
    assert_buffers_unchanged(before, model, "mc_dropout_predict()")


def test_mc_dropout_without_dropout_is_the_deterministic_prediction():
    model = trained_model(p=0.0)
    x, _ = m.make_blobs(30, seed=8)
    probs = m.mc_dropout_predict(model, x, n_samples=4)
    assert probs.shape == (4, 30, 3), f"shape {tuple(probs.shape)}, expected (n_samples, N, C) = (4, 30, 3)"
    ref = trained_model(p=0.0).eval()
    with torch.no_grad():
        want = ref(x).softmax(-1)
    for s in range(4):
        torch.testing.assert_close(probs[s], want, atol=1e-6, rtol=1e-5,
                                   msg="with p = 0 every MC sample must equal the eval-mode prediction")


def test_mc_dropout_samples_differ_and_are_probabilities():
    model = trained_model(p=0.5)
    x, _ = m.make_blobs(30, seed=9)
    probs = m.mc_dropout_predict(model, x, n_samples=8)
    torch.testing.assert_close(probs.sum(-1), torch.ones(8, 30))
    assert probs.std(dim=0).mean() > 1e-3, "dropout must be active during MC sampling"


def test_mc_dropout_on_a_single_example_and_mode_afterwards():
    model = trained_model(p=0.3)
    x, _ = m.make_blobs(5, seed=10)
    probs = m.mc_dropout_predict(model, x[:1], n_samples=5)
    assert probs.shape == (5, 1, 3)
    assert not any(mod.training for mod in model.modules()), "the model must be left in eval mode"
