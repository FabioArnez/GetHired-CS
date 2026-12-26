import torch
import torch.nn as nn
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


def expected_split(n_blocks):
    decay = [f"backbone.blocks.{i}.fc.weight" for i in range(n_blocks)] + ["head.weight"]
    no_decay = ["backbone.embed.weight", "backbone.norm.weight", "head.bias"]
    for i in range(n_blocks):
        no_decay += [f"backbone.blocks.{i}.norm.weight", f"backbone.blocks.{i}.norm.bias", f"backbone.blocks.{i}.fc.bias"]
    return set(decay), set(no_decay)


def test_split_decay_tinynet():
    torch.manual_seed(0)
    decay, no_decay = m.split_decay(m.TinyNet(n_blocks=2))
    want_d, want_nd = expected_split(2)
    assert set(decay) == want_d, f"decay: got {sorted(decay)}, expected {sorted(want_d)}"
    assert set(no_decay) == want_nd, f"no_decay: got {sorted(no_decay)}, expected {sorted(want_nd)}"
    assert len(decay) == len(set(decay)) and len(no_decay) == len(set(no_decay)), "no duplicate names"


def test_split_decay_conv_batchnorm_groupnorm():
    model = nn.Sequential(
        nn.Conv2d(3, 8, 3), nn.BatchNorm2d(8), nn.ReLU(), nn.Conv2d(8, 8, 3, bias=False), nn.GroupNorm(2, 8),
        nn.Flatten(), nn.Linear(8, 2),
    )
    decay, no_decay = m.split_decay(model)
    assert set(decay) == {"0.weight", "3.weight", "6.weight"}, f"decay: {sorted(decay)}"
    assert set(no_decay) == {"0.bias", "1.weight", "1.bias", "4.weight", "4.bias", "6.bias"}, f"no_decay: {sorted(no_decay)}"


def test_split_decay_skips_frozen():
    model = m.TinyNet(n_blocks=1)
    model.head.weight.requires_grad_(False)
    model.head.bias.requires_grad_(False)
    decay, no_decay = m.split_decay(model)
    assert "head.weight" not in decay and "head.bias" not in no_decay, "frozen parameters are not listed"


def test_freeze_by_prefix_respects_module_boundaries():
    model = m.TinyNet(n_blocks=11)
    frozen = m.freeze_by_prefix(model, ["backbone.blocks.1"])
    want = ["backbone.blocks.1.norm.weight", "backbone.blocks.1.norm.bias", "backbone.blocks.1.fc.weight", "backbone.blocks.1.fc.bias"]
    assert sorted(frozen) == sorted(want), f"'backbone.blocks.1' must not match 'backbone.blocks.10...': got {frozen}"
    for name, p in model.named_parameters():
        assert p.requires_grad == (name not in want), f"{name}: requires_grad is {p.requires_grad}"


def test_freeze_by_prefix_whole_backbone():
    model = m.TinyNet(n_blocks=2)
    frozen = m.freeze_by_prefix(model, ["backbone", "nonexistent"])
    assert set(frozen) == {n for n, _ in model.named_parameters() if n.startswith("backbone.")}
    assert model.head.weight.requires_grad and model.head.bias.requires_grad
    assert m.freeze_by_prefix(m.TinyNet(), ["back"]) == [], "'back' is not a module prefix of 'backbone.*'"


def group_of(groups):
    where = {}
    for gi, g in enumerate(groups):
        for p in g["params"]:
            assert id(p) not in where, "a parameter appears in more than one group"
            where[id(p)] = gi
    return where


def test_build_param_groups_structure():
    torch.manual_seed(0)
    model = m.TinyNet(n_blocks=11)
    m.freeze_by_prefix(model, ["backbone.embed"])
    groups = m.build_param_groups(model, 1e-3, 0.1, {"backbone": 0.1, "backbone.blocks.1": 0.5})
    assert all(set(g) >= {"params", "lr", "weight_decay"} for g in groups), "each group needs params, lr, weight_decay"
    assert all(len(list(g["params"])) > 0 for g in groups), "no empty groups"
    groups = [dict(g, params=list(g["params"])) for g in groups]
    where = group_of(groups)
    decay_names, _ = expected_split(11)
    for name, p in model.named_parameters():
        if name == "backbone.embed.weight":
            assert id(p) not in where, "frozen parameters must not be in any group"
            continue
        assert id(p) in where, f"{name} is missing from the groups"
        g = groups[where[id(p)]]
        if name.startswith("backbone.blocks.1."):
            want_lr = 5e-4  # longest matching prefix: "backbone.blocks.1"
        elif name.startswith("backbone."):
            want_lr = 1e-4
        else:
            want_lr = 1e-3
        want_wd = 0.1 if name in decay_names else 0.0
        assert abs(g["lr"] - want_lr) < 1e-15, f"{name}: lr {g['lr']}, expected {want_lr}"
        assert g["weight_decay"] == want_wd, f"{name}: weight_decay {g['weight_decay']}, expected {want_wd}"
    torch.optim.AdamW(groups)  # must be accepted by a real optimizer


def test_groups_behave_in_adamw():
    torch.manual_seed(0)
    model = m.TinyNet(n_blocks=2)
    m.freeze_by_prefix(model, ["backbone.blocks.0"])
    opt = torch.optim.AdamW(m.build_param_groups(model, 0.1, 0.5, {"backbone": 0.2}))
    before = {n: p.detach().clone() for n, p in model.named_parameters()}
    for p in model.parameters():
        if p.requires_grad:
            p.grad = torch.zeros_like(p)  # zero data gradient: only weight decay can move things
    opt.step()
    decay_names, _ = expected_split(2)
    for name, p in model.named_parameters():
        if name.startswith("backbone.blocks.0."):
            assert torch.equal(p, before[name]), f"{name} is frozen but changed"
        elif name in decay_names:
            lr = 0.02 if name.startswith("backbone.") else 0.1
            torch.testing.assert_close(p.detach(), before[name] * (1 - lr * 0.5), msg=f"{name}: decoupled decay with lr={lr}")
        else:
            assert torch.equal(p, before[name]), f"{name} must not be decayed"


def test_frozen_backbone_training_step():
    torch.manual_seed(0)
    model = m.TinyNet(n_blocks=2)
    m.freeze_by_prefix(model, ["backbone"])
    opt = torch.optim.AdamW(m.build_param_groups(model, 1e-2, 0.1))
    before = {n: p.detach().clone() for n, p in model.named_parameters()}
    tokens, y = torch.randint(0, 50, (4, 5)), torch.randint(0, 3, (4,))
    F.cross_entropy(model(tokens), y).backward()
    opt.step()
    for name, p in model.named_parameters():
        changed = not torch.equal(p, before[name])
        assert changed == name.startswith("head."), f"{name}: changed={changed}"
