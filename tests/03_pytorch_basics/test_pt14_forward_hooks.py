import pytest
import torch
import torch.nn as nn

from gymlib.loader import load_for

m = load_for(__file__)


def no_hooks_left(model):
    return all(len(mod._forward_hooks) == 0 for mod in model.modules())


def make_model(inplace=False):
    torch.manual_seed(0)
    return nn.Sequential(nn.Linear(4, 8), nn.ReLU(inplace=inplace), nn.Linear(8, 2))


def test_captures_outputs_and_cleans_up():
    model = make_model()
    x = torch.randn(5, 4)
    with m.FeatureExtractor(model, ["0", "2"]) as fe:
        assert isinstance(fe, m.FeatureExtractor), "__enter__ must return self"
        assert not no_hooks_left(model), "hooks must be registered inside the with-block"
        logits = model(x)
    assert no_hooks_left(model), "__exit__ must remove every hook"
    assert set(fe.features) == {"0", "2"}, f"features keys: {sorted(fe.features)}"
    torch.testing.assert_close(fe.features["0"], model[0](x).detach())
    torch.testing.assert_close(fe.features["2"], logits.detach())
    for name, f in fe.features.items():
        assert not f.requires_grad and f.grad_fn is None, f"features[{name!r}] must be detached"


def test_inplace_relu_does_not_corrupt_stored_features():
    model = make_model(inplace=True)
    x = torch.randn(16, 4)
    want = model[0](x).detach().clone()
    assert (want < 0).any()
    with m.FeatureExtractor(model, ["0"]) as fe:
        model(x)
    torch.testing.assert_close(
        fe.features["0"], want, msg="store a COPY: the in-place ReLU after layer 0 rewrote your stored tensor"
    )


def test_later_forward_overwrites():
    model = make_model()
    x1, x2 = torch.randn(3, 4), torch.randn(7, 4)
    with m.FeatureExtractor(model, ["2"]) as fe:
        model(x1)
        model(x2)
    assert fe.features["2"].shape == (7, 2), "the last forward pass wins"
    torch.testing.assert_close(fe.features["2"], model(x2).detach())


def test_nested_names():
    torch.manual_seed(0)
    model = nn.Sequential()
    model.add_module("encoder", nn.Sequential(nn.Linear(3, 6), nn.Tanh(), nn.Linear(6, 6)))
    model.add_module("head", nn.Linear(6, 2))
    x = torch.randn(4, 3)
    with m.FeatureExtractor(model, ["encoder.1", "encoder", "head"]) as fe:
        model(x)
    h = model.encoder[1](model.encoder[0](x))
    torch.testing.assert_close(fe.features["encoder.1"], h.detach())
    torch.testing.assert_close(fe.features["encoder"], model.encoder(x).detach())
    assert no_hooks_left(model)


def test_hooks_removed_when_block_raises():
    model = make_model()
    with pytest.raises(ZeroDivisionError):
        with m.FeatureExtractor(model, ["0", "1"]):
            model(torch.randn(2, 4))
            1 / 0
    assert no_hooks_left(model), "hooks must be removed even if the with-block raises"


def test_unknown_layer_raises_without_leaking():
    model = make_model()
    with pytest.raises((AttributeError, KeyError, ValueError)):
        with m.FeatureExtractor(model, ["0", "does_not_exist"]):
            pass
    assert no_hooks_left(model), "a bad name must not leave the hook on '0' registered"


def test_extract_features_restores_mode_and_uses_eval():
    torch.manual_seed(0)
    model = nn.Sequential(nn.Linear(4, 16), nn.Dropout(0.5), nn.BatchNorm1d(16), nn.Linear(16, 2))
    x = torch.randn(8, 4)
    model.train()
    stats = model[2].running_mean.clone()
    feats = m.extract_features(model, x, ["1", "3"])
    assert model.training, "restore the previous (train) mode"
    assert torch.equal(model[2].running_mean, stats), "features must be computed in eval mode (BatchNorm running stats changed)"
    assert no_hooks_left(model)
    model.eval()
    with torch.no_grad():
        want = model(x)
    torch.testing.assert_close(feats["3"], want)
    torch.testing.assert_close(feats["1"], model[0](x).detach(), msg="dropout must be off (eval mode)")
    assert not feats["3"].requires_grad

    m.extract_features(model, x, ["3"])
    assert not model.training, "a model in eval mode must stay in eval mode"
