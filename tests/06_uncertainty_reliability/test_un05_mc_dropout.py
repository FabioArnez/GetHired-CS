import copy

import torch
import torch.nn as nn

from gymlib.loader import load_for

m = load_for(__file__)


def make_model(dropout=True):
    torch.manual_seed(0)
    inner = nn.Sequential(nn.Dropout(0.3) if dropout else nn.Identity(), nn.Linear(32, 4))
    model = nn.Sequential(
        nn.Linear(8, 32), nn.BatchNorm1d(32), nn.ReLU(),
        nn.Dropout(0.5) if dropout else nn.Identity(),
        nn.Linear(32, 32), nn.ReLU(),
        inner,  # nested submodule with its own dropout
    )
    model.train()
    with torch.no_grad():  # give BatchNorm non-trivial running statistics
        for _ in range(5):
            model(torch.randn(64, 8) * 2 + 1)
    return model


def bn_state(model):
    bn = model[1]
    return bn.running_mean.clone(), bn.running_var.clone(), bn.num_batches_tracked.clone()


def test_enable_sets_the_right_modes():
    model = make_model()
    out = m.enable_mc_dropout(model)
    assert out is model, "return the model itself"
    assert not model.training, "the model as a whole must be in eval mode"
    assert not model[1].training, "BatchNorm must stay in eval mode (running statistics)"
    assert model[3].training and model[6][0].training, "every Dropout, including nested ones, must be in train mode"
    assert not model[0].training and not model[6][1].training


def test_other_dropout_variants_are_enabled():
    model = nn.Sequential(nn.Conv2d(1, 4, 3), nn.Dropout2d(0.2), nn.Flatten(), nn.AlphaDropout(0.1))
    model.train()
    m.enable_mc_dropout(model)
    assert model[1].training and model[3].training, "Dropout2d and AlphaDropout are dropout layers too"
    assert not model[0].training


def test_shapes_normalisation_and_mean():
    model = make_model()
    x = torch.randn(5, 8)
    mean, samples = m.mc_predict(model, x, n_samples=10)
    assert samples.shape == (10, 5, 4) and mean.shape == (5, 4)
    torch.testing.assert_close(samples.sum(-1), torch.ones(10, 5), msg="each sample must be a softmax over classes")
    torch.testing.assert_close(mean, samples.mean(0))
    assert not samples.requires_grad, "run the passes under torch.no_grad()"


def test_samples_differ_across_passes():
    model = make_model()
    _, samples = m.mc_predict(model, torch.randn(5, 8), n_samples=8)
    spread = (samples - samples.mean(0)).abs().max()
    assert spread > 1e-3, "all MC samples are identical: is dropout active during mc_predict?"


def test_batchnorm_running_stats_untouched():
    model = make_model()
    before = bn_state(model)
    m.mc_predict(model, torch.randn(16, 8) * 5 + 3, n_samples=10)
    after = bn_state(model)
    for name, b, a in zip(("running_mean", "running_var", "num_batches_tracked"), before, after):
        assert torch.equal(b, a), f"BatchNorm {name} changed: did you call model.train()?"


def test_without_dropout_equals_plain_eval():
    model = make_model(dropout=False)
    x = torch.randn(6, 8)
    ref = copy.deepcopy(model).eval()
    with torch.no_grad():
        want = ref(x).softmax(-1)
    mean, samples = m.mc_predict(model, x, n_samples=4)
    for s in samples:
        torch.testing.assert_close(s, want, msg="with no dropout every pass must equal plain eval inference")
    torch.testing.assert_close(mean, want)


def test_plain_eval_afterwards_is_deterministic():
    model = make_model()
    x = torch.randn(4, 8)
    m.mc_predict(model, x, n_samples=3)
    model.eval()
    with torch.no_grad():
        torch.testing.assert_close(model(x), model(x))
