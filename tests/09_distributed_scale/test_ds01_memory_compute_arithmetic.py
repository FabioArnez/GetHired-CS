import pytest
import torch
import torch.nn as nn

from gymlib.loader import load_for

m = load_for(__file__)


class _Block(nn.Module):
    """The inventory of the problem statement, as a real module whose parameters we can count."""

    def __init__(self, d: int, d_ff: int):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(d), nn.LayerNorm(d)
        self.q, self.k, self.v, self.o = (nn.Linear(d, d, bias=False) for _ in range(4))
        self.up, self.down = nn.Linear(d, d_ff, bias=False), nn.Linear(d_ff, d, bias=False)


class _Decoder(nn.Module):
    def __init__(self, vocab: int, d: int, n_layers: int, mlp_ratio: float, tied: bool):
        super().__init__()
        self.embed = nn.Embedding(vocab, d)
        self.blocks = nn.ModuleList(_Block(d, int(mlp_ratio * d)) for _ in range(n_layers))
        self.ln_f = nn.LayerNorm(d)
        self.head = nn.Linear(d, vocab, bias=False)
        if tied:
            self.head.weight = self.embed.weight  # shared: parameters() counts it once


def _count(module: nn.Module) -> int:
    return sum(p.numel() for p in module.parameters())


def test_docstring_examples():
    assert m.transformer_params(100, 8, 2) == 2416
    assert m.transformer_params(100, 8, 2, tied=False) == 3216
    assert m.training_memory_gb(7e9) == pytest.approx(112.0)
    assert m.train_flops(7e9, 2e12) == pytest.approx(8.4e22)
    assert m.training_days(8.4e22, 1024, 312e12, 0.4) == pytest.approx(7.6077, rel=1e-4)
    assert m.kv_cache_bytes(1, 4096, 32, 32, 128) == 2**31
    assert m.max_micro_batch(80 * 10**9, 14 * 10**9, 2 * 10**9) == 33


@pytest.mark.parametrize(
    "vocab, d, n_layers, ratio, tied",
    [(100, 8, 2, 4, True), (100, 8, 2, 4, False), (37, 12, 3, 2.5, True), (50, 16, 1, 2, False), (10, 4, 0, 4, True)],
)
def test_transformer_params_matches_a_real_module(vocab, d, n_layers, ratio, tied):
    want = _count(_Decoder(vocab, d, n_layers, ratio, tied))
    got = m.transformer_params(vocab, d, n_layers, mlp_ratio=ratio, tied=tied)
    assert got == want, (
        f"transformer_params({vocab}, {d}, {n_layers}, mlp_ratio={ratio}, tied={tied}) = {got}, "
        f"but the equivalent nn.Module has {want} parameters"
    )


def test_transformer_params_known_models():
    gpt2_small = m.transformer_params(50257, 768, 12)
    # GPT-2 small is 124.4M; it also has learned positions (0.8M) and biases, which we do not count.
    assert 1.20e8 < gpt2_small < 1.25e8, f"GPT-2 small config gave {gpt2_small:,}, expected ~123.6M"
    # Llama-2-7B: SwiGLU with hidden 11008 (3 matrices) == 2 matrices with ratio 1.5 * 11008 / 4096; untied head.
    llama = m.transformer_params(32000, 4096, 32, mlp_ratio=1.5 * 11008 / 4096, tied=False)
    assert llama == pytest.approx(6.7384e9, rel=1e-3), f"Llama-2-7B config gave {llama:,}, expected ~6.74e9"


def test_training_memory_rules_of_thumb():
    assert m.training_memory_gb(7e9) == pytest.approx(112.0), "AdamW mixed precision: 16 bytes/param -> 112 GB for 7B"
    assert m.training_memory_gb(1e9, 4, 4, 8) == pytest.approx(16.0), "pure fp32 Adam is also 16 bytes/param"
    assert m.training_memory_gb(7e9, 2, 0, 0) == pytest.approx(14.0), "bf16 inference weights: 2 bytes/param"
    assert m.training_memory_gb(70e9) / 8 == pytest.approx(140.0), "70B with FSDP over 8 GPUs: 140 GB each (too big)"


def test_flops_and_days():
    assert m.train_flops(70e9, 1.4e12) == pytest.approx(5.88e23), "Chinchilla-70B: 6 * 70e9 * 1.4e12"
    days = m.training_days(8.4e22, 1024, 312e12, 0.4)
    gpu_hours = days * 24 * 1024
    assert gpu_hours == pytest.approx(186_968, rel=1e-3), f"got {gpu_hours:.0f} A100-hours, expected ~1.87e5"
    assert m.training_days(1e21, 64, 1e15, 0.5) == pytest.approx(2 * m.training_days(1e21, 128, 1e15, 0.5)), (
        "twice the GPUs at the same MFU should halve the days"
    )
    assert m.training_days(86400e15, 1, 1e15, 1.0) == pytest.approx(1.0)


def test_kv_cache():
    per_token = 2 * 32 * 32 * 128 * 2  # K and V, layers, heads, head_dim, bf16 bytes
    assert m.kv_cache_bytes(1, 1, 32, 32, 128) == per_token == 512 * 1024
    assert m.kv_cache_bytes(8, 32768, 32, 32, 128) == 8 * 32768 * per_token
    assert m.kv_cache_bytes(1, 4096, 80, 8, 128) == 1_342_177_280, "70B-style GQA with 8 KV heads"
    assert m.kv_cache_bytes(1, 4096, 32, 32, 128, bytes_per_elem=1) == 2**30, "int8 cache halves the bytes"
    assert isinstance(m.kv_cache_bytes(1, 4096, 32, 32, 128), int)


def test_max_micro_batch():
    assert m.max_micro_batch(100, 20, 20) == 4, "exact fit counts: 20 + 4 * 20 == 100"
    assert m.max_micro_batch(99, 20, 20) == 3
    assert m.max_micro_batch(100, 100, 1) == 0, "no memory left for activations"
    assert m.max_micro_batch(100, 120, 1) == 0, "static state alone does not fit: return 0, not a negative number"
    got = m.max_micro_batch(80 * 10**9, 112 * 10**9 // 8, 3 * 10**9)
    assert got == 22 and isinstance(got, int), f"7B with FSDP on 8 x 80 GB, 3 GB/sample: got {got}, expected 22"
