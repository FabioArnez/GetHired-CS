import pytest
import torch
import torch.nn as nn

from gymlib.loader import load_for

m = load_for(__file__)

D, H, E = 8, 16, 4


def make(top_k=2, n_experts=E):
    torch.manual_seed(0)
    return m.SparseMoE(D, H, n_experts, top_k=top_k)


@torch.no_grad()
def naive_reference(moe, x):
    """One token at a time: router -> top-k -> softmax of the chosen logits -> weighted expert sum."""
    B, T, _ = x.shape
    out = torch.zeros_like(x)
    for b in range(B):
        for t in range(T):
            tok = x[b, t]
            logits = moe.router(tok)
            vals, idx = logits.topk(moe.top_k)
            w = vals.softmax(-1)
            out[b, t] = sum(w[j] * moe.experts[int(e)](tok) for j, e in enumerate(idx))
    return out


def loop_aux_loss(logits, k):
    """Load-balancing loss with explicit loops, for 2-D logits (N, E)."""
    N, n_exp = logits.shape
    probs = logits.softmax(-1)
    counts = [0] * n_exp
    for row in logits:
        for e in row.topk(k).indices.tolist():
            counts[e] += 1
    return n_exp * sum(counts[i] / (N * k) * probs[:, i].mean() for i in range(n_exp))


# ----------------------------------------------------------------------------- module structure


def test_attributes_and_shapes():
    moe = make()
    assert isinstance(moe.router, nn.Linear) and moe.router.weight.shape == (E, D) and moe.router.bias is None
    assert isinstance(moe.experts, nn.ModuleList) and len(moe.experts) == E
    assert all(isinstance(ex, m.Expert) for ex in moe.experts)
    assert moe.top_k == 2 and moe.n_experts == E
    x = torch.randn(2, 5, D)
    y, logits = moe(x)
    assert y.shape == (2, 5, D), f"y shape {tuple(y.shape)}, expected (2, 5, {D})"
    assert logits.shape == (2, 5, E), f"router_logits shape {tuple(logits.shape)}, expected (2, 5, {E})"
    torch.testing.assert_close(logits, moe.router(x), msg="router_logits must be router(x)")


def test_rejects_bad_top_k():
    with pytest.raises((AssertionError, ValueError)):
        m.SparseMoE(D, H, 4, top_k=5)
    with pytest.raises((AssertionError, ValueError)):
        m.SparseMoE(D, H, 4, top_k=0)


# ----------------------------------------------------------------------------- correctness


@pytest.mark.parametrize("top_k", [1, 2, 4])
def test_matches_naive_per_token_loop(top_k):
    moe = make(top_k=top_k)
    x = torch.randn(3, 4, D)
    y, _ = moe(x)
    torch.testing.assert_close(y, naive_reference(moe, x), atol=1e-5, rtol=1e-5)


def test_top_1_output_is_the_chosen_expert_output():
    moe = make(top_k=1)
    x = torch.randn(1, 6, D)
    y, logits = moe(x)
    for t in range(6):
        e = int(logits[0, t].argmax())
        torch.testing.assert_close(y[0, t], moe.experts[e](x[0, t]), msg=f"token {t}: expected expert {e}'s output")


def test_each_expert_processes_only_its_tokens():
    moe = make()
    rows = [0] * E

    def counter(e):
        def hook(module, inputs, output):
            rows[e] += inputs[0].reshape(-1, D).shape[0]

        return hook

    for e, ex in enumerate(moe.experts):
        ex.register_forward_hook(counter(e))
    x = torch.randn(2, 7, D)
    _, logits = moe(x)
    chosen = logits.reshape(-1, E).topk(2, dim=-1).indices
    want = [int((chosen == e).sum()) for e in range(E)]
    assert rows == want, (
        f"rows processed per expert {rows}, expected {want} (only the tokens routed to each expert; "
        f"a dense implementation would give {[14] * E})"
    )


def test_unselected_experts_do_not_contribute():
    moe = make()
    x = torch.randn(2, 6, D)
    y, logits = moe(x)
    routed_to_0 = (logits.topk(2, dim=-1).indices == 0).any(-1)  # (B, T)
    assert routed_to_0.any() and (~routed_to_0).any(), "test setup: need tokens on both sides"
    with torch.no_grad():
        moe.experts[0].w2.weight.mul_(0.0)  # silence expert 0
    y2, _ = moe(x)
    torch.testing.assert_close(y2[~routed_to_0], y[~routed_to_0], msg="tokens that did not pick expert 0 changed")
    assert not torch.allclose(y2[routed_to_0], y[routed_to_0]), "tokens that picked expert 0 did not change"


def test_gradients_reach_router_and_used_experts_only():
    torch.manual_seed(0)
    moe = m.SparseMoE(D, H, E, top_k=2)
    with torch.no_grad():  # make expert E-1 unreachable: x >= 0, its router row < 0, the others > 0
        moe.router.weight.abs_()
        moe.router.weight[E - 1] = -1.0
    x = torch.rand(2, 5, D)
    y, logits = moe(x)
    assert not (logits.topk(2, dim=-1).indices == E - 1).any(), "test setup: expert E-1 should be unused"
    y.pow(2).sum().backward()
    g = moe.router.weight.grad
    assert g is not None and g.abs().sum() > 0, "no gradient reached the router (are the mixing weights detached?)"
    for e in range(E - 1):
        for name, p in moe.experts[e].named_parameters():
            assert p.grad is not None and p.grad.abs().sum() > 0, f"no gradient reached experts[{e}].{name}"
    for name, p in moe.experts[E - 1].named_parameters():
        assert p.grad is None or p.grad.abs().sum() == 0, f"unused experts[{E - 1}].{name} received a gradient"


# ----------------------------------------------------------------------------- load-balancing loss


def test_aux_loss_is_one_for_balanced_routing():
    base = torch.tensor([3.0, 2.0, 1.0, 0.0])
    logits = torch.stack([base.roll(s) for s in range(4)] * 3)  # every expert equally loaded
    aux = m.load_balancing_loss(logits, top_k=2)
    assert aux.shape == (), "the aux loss must be a scalar"
    torch.testing.assert_close(aux, torch.tensor(1.0), msg=f"balanced routing: got {aux.item()}, expected 1.0")


def test_aux_loss_for_collapsed_routing():
    collapsed2 = torch.tensor([[10.0, 9.0, -10.0, -10.0]]).expand(8, -1)
    aux2 = m.load_balancing_loss(collapsed2, top_k=2)
    torch.testing.assert_close(aux2, torch.tensor(2.0), atol=1e-4, rtol=0, msg="all tokens on the same 2 of 4 experts")
    collapsed1 = torch.tensor([[10.0, -10.0, -10.0, -10.0]]).expand(8, -1)
    aux1 = m.load_balancing_loss(collapsed1, top_k=1)
    torch.testing.assert_close(aux1, torch.tensor(4.0), atol=1e-4, rtol=0, msg="top-1, all tokens on one expert")


@pytest.mark.parametrize("k", [1, 2, 3])
def test_aux_loss_matches_loop_reference(k):
    g = torch.Generator().manual_seed(k)
    logits = torch.randn(12, 5, generator=g)
    torch.testing.assert_close(m.load_balancing_loss(logits, top_k=k), loop_aux_loss(logits, k))


def test_aux_loss_accepts_batched_logits_and_is_differentiable():
    logits = torch.randn(2, 3, E, requires_grad=True)
    aux = m.load_balancing_loss(logits, top_k=2)
    torch.testing.assert_close(aux, m.load_balancing_loss(logits.detach().reshape(6, E), top_k=2))
    aux.backward()
    assert logits.grad is not None and logits.grad.abs().sum() > 0, "the aux loss must send gradient to the logits"
