import torch
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


def gen(seed):
    return torch.Generator().manual_seed(seed)


def model_and_views(seed=0, n=16):
    torch.manual_seed(seed)
    model = m.SiameseNet()
    x = torch.randn(n, 8, generator=gen(seed + 1))
    x1 = x + 0.3 * torch.randn(n, 8, generator=gen(seed + 2))
    x2 = x + 0.3 * torch.randn(n, 8, generator=gen(seed + 3))
    return model, x1, x2


def reference_loss(model, x1, x2):
    z1 = model.projector(model.backbone(x1))
    z2 = model.projector(model.backbone(x2))
    p1, p2 = model.predictor(z1), model.predictor(z2)

    def d(p, z):
        return -(F.normalize(p, dim=-1) * F.normalize(z.detach(), dim=-1)).sum(-1).mean()

    return 0.5 * (d(p1, z2) + d(p2, z1))


# ---------------------------------------------------------------- freezing


def test_make_optimizer_freezes_the_backbone():
    model, _, _ = model_and_views()
    m.make_optimizer(model)
    for n, p in model.named_parameters():
        frozen = n.startswith("backbone.")
        assert p.requires_grad != frozen, f"{n}: requires_grad={p.requires_grad}"


def test_backbone_unchanged_after_training_steps():
    model, x1, x2 = model_and_views()
    opt = m.make_optimizer(model)
    before = {n: p.detach().clone() for n, p in model.named_parameters()}
    for _ in range(3):
        m.train_step(model, opt, x1, x2)
    for n, p in model.named_parameters():
        changed = not torch.equal(before[n], p.detach())
        if n.startswith("backbone."):
            assert not changed, f"frozen parameter {n} changed"
            assert p.grad is None, f"frozen parameter {n} received a gradient"
        else:
            assert changed, f"trainable parameter {n} did not change"


# ---------------------------------------------------------------- l2_normalize


def test_l2_normalize_values():
    v = torch.randn(5, 3, generator=gen(4)) * 4.0
    torch.testing.assert_close(m.l2_normalize(v), F.normalize(v, dim=-1))


def test_l2_normalize_does_not_modify_its_input():
    v = torch.randn(4, 6, generator=gen(5)) * 3.0
    v0 = v.clone()
    m.l2_normalize(v)
    assert torch.equal(v, v0), "l2_normalize modified its input in place"


def test_l2_normalize_gradient():
    v = (torch.randn(4, 5, generator=gen(6), dtype=torch.float64) * 2.0).requires_grad_()
    w = torch.randn(4, 5, generator=gen(7), dtype=torch.float64)
    (m.l2_normalize(v) * w).sum().backward()
    ref = v.detach().clone().requires_grad_()
    (F.normalize(ref, dim=-1) * w).sum().backward()
    torch.testing.assert_close(v.grad, ref.grad, msg="l2_normalize must be differentiable like F.normalize")
    # the gradient of a scale-invariant function is orthogonal to its input
    radial = (v.grad * v.detach()).sum(-1)
    torch.testing.assert_close(radial, torch.zeros(4, dtype=torch.float64), atol=1e-10, rtol=0)


def test_l2_normalize_gradcheck():
    v = torch.randn(3, 4, generator=gen(8), dtype=torch.float64).requires_grad_()
    assert torch.autograd.gradcheck(m.l2_normalize, (v,), raise_exception=False), "gradcheck failed"


# ---------------------------------------------------------------- the loss


def test_simsiam_loss_value():
    model, x1, x2 = model_and_views(seed=10)
    got = m.simsiam_loss(model, x1, x2)
    want = reference_loss(model, x1, x2)
    torch.testing.assert_close(got, want)
    assert -1.0 - 1e-6 <= got.item() <= 1.0 + 1e-6


def test_simsiam_gradients_follow_the_stop_gradient():
    model, x1, x2 = model_and_views(seed=20)
    m.make_optimizer(model)  # freeze the backbone
    m.simsiam_loss(model, x1, x2).backward()
    got = {n: p.grad.clone() for n, p in model.named_parameters() if p.grad is not None}
    model.zero_grad(set_to_none=True)
    reference_loss(model, x1, x2).backward()
    for n, p in model.named_parameters():
        if n.startswith("backbone."):
            continue
        assert n in got, f"{n} received no gradient"
        torch.testing.assert_close(got[n], p.grad, atol=1e-6, rtol=1e-4,
                                   msg=f"gradient of {n} differs from the stop-gradient reference")
