import math

import pytest
import torch
import torch.nn as nn
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)

V, BS, D, L, H = 64, 16, 32, 2, 4


def make(vocab=V, block_size=BS, d=D, n_layers=L, n_heads=H, seed=0):
    torch.manual_seed(seed)
    return m.GPT(vocab, block_size, d, n_layers, n_heads)


def tokens(*shape, vocab=V, seed=0):
    return torch.randint(vocab, shape, generator=torch.Generator().manual_seed(seed))


def n_params(model):
    return sum(p.numel() for p in model.parameters())  # shared Parameters are yielded once


def test_attributes():
    model = make()
    assert isinstance(model.tok_emb, nn.Embedding) and model.tok_emb.weight.shape == (V, D)
    assert isinstance(model.pos_emb, nn.Embedding) and model.pos_emb.weight.shape == (BS, D)
    assert isinstance(model.blocks, nn.ModuleList) and len(model.blocks) == L
    assert isinstance(model.ln_f, nn.LayerNorm)
    assert isinstance(model.lm_head, nn.Linear) and model.lm_head.bias is None, "lm_head must have no bias"


def test_shapes_and_optional_loss():
    model = make()
    idx = tokens(3, 10)
    logits, loss = model(idx)
    assert logits.shape == (3, 10, V), f"logits shape {tuple(logits.shape)}, expected (B, T, V) = (3, 10, {V})"
    assert loss is None, "loss must be None when no targets are given"
    logits, loss = model(idx, targets=tokens(3, 10, seed=1))
    assert loss is not None and loss.ndim == 0, "loss must be a scalar tensor"


def test_loss_is_mean_cross_entropy_of_the_logits():
    model = make()
    idx, tgt = tokens(2, 12), tokens(2, 12, seed=1)
    logits, loss = model(idx, targets=tgt)
    want = F.cross_entropy(logits.reshape(-1, V), tgt.reshape(-1))
    torch.testing.assert_close(loss, want, msg="loss must be the mean cross-entropy over all B*T positions")


def test_weight_tying():
    model = make()
    assert model.lm_head.weight is model.tok_emb.weight, "lm_head.weight must BE tok_emb.weight (same Parameter)"
    assert model.lm_head.weight.data_ptr() == model.tok_emb.weight.data_ptr()
    # A gradient step on the loss must move the one shared matrix.
    idx = tokens(2, 8)
    _, loss = model(idx, targets=tokens(2, 8, seed=1))
    loss.backward()
    assert model.tok_emb.weight.grad is not None


def test_initialization_follows_the_spec():
    model = make()
    for name, mod in model.named_modules():
        if isinstance(mod, (nn.Linear, nn.Embedding)):
            std = mod.weight.std().item()
            assert 0.015 < std < 0.025, f"{name}.weight std = {std:.4f}, expected about 0.02"
        if isinstance(mod, nn.Linear) and mod.bias is not None:
            assert torch.all(mod.bias == 0), f"{name}.bias must be initialized to 0"


def test_initial_loss_is_about_log_vocab():
    model = make()
    _, loss = model(tokens(8, BS), targets=tokens(8, BS, seed=1))
    assert abs(loss.item() - math.log(V)) < 0.1, (
        f"initial loss {loss.item():.3f}, expected about log(V) = {math.log(V):.3f}: "
        "are the embeddings initialized with std 0.02?"
    )


def test_causality():
    model = make()
    idx = tokens(2, 10)
    idx2 = idx.clone()
    idx2[:, 6] = (idx[:, 6] + 1) % V  # change token 6 only
    with torch.no_grad():
        l1, _ = model(idx)
        l2, _ = model(idx2)
    torch.testing.assert_close(l1[:, :6], l2[:, :6], msg="logits before position 6 changed: the model sees the future")
    assert not torch.allclose(l1[:, 6:], l2[:, 6:]), "logits from position 6 on must depend on token 6"


def test_positions_are_used():
    # The same token repeated: only the positional embedding can make the rows differ.
    model = make()
    with torch.no_grad():
        logits, _ = model(torch.full((1, 6), 3))
    assert not torch.allclose(logits[0, 1], logits[0, 4], atol=1e-6), "positions 1 and 4 got identical logits"


def test_shorter_sequences_work_and_longer_raise():
    model = make()
    assert model(tokens(1, 1))[0].shape == (1, 1, V)
    assert model(tokens(2, BS))[0].shape == (2, BS, V)
    with pytest.raises((ValueError, AssertionError)):
        model(tokens(1, BS + 1))


@pytest.mark.parametrize("vocab,block_size,d,n_layers", [(64, 16, 32, 2), (100, 8, 16, 3), (10, 4, 8, 1)])
def test_param_count_formula(vocab, block_size, d, n_layers):
    want = vocab * d + block_size * d + n_layers * (12 * d * d + 13 * d) + 2 * d
    got_formula = m.gpt_param_count(vocab, block_size, d, n_layers)
    call = f"gpt_param_count({vocab}, {block_size}, {d}, {n_layers})"
    assert got_formula == want, f"{call} = {got_formula}, expected {want}"
    model = make(vocab, block_size, d, n_layers, 4)
    assert n_params(model) == want, f"GPT has {n_params(model)} parameters, the formula says {want} (untied head?)"


def test_gpt2_small_param_count():
    assert m.gpt_param_count(50257, 1024, 768, 12) == 124_439_808


def test_overfits_a_tiny_sequence():
    torch.manual_seed(0)
    vocab = 16
    model = m.GPT(vocab, BS, 32, 2, 4)
    seq = tokens(BS + 1, vocab=vocab, seed=3)
    x, y = seq[:-1][None].repeat(4, 1), seq[1:][None].repeat(4, 1)
    opt = torch.optim.AdamW(model.parameters(), lr=3e-3)
    first = None
    for _ in range(150):
        _, loss = model(x, targets=y)
        first = loss.item() if first is None else first
        opt.zero_grad()
        loss.backward()
        opt.step()
    assert loss.item() < 0.05, f"loss after 150 steps = {loss.item():.3f} (start {first:.3f}); expected < 0.05"
