"""ds01 · Memory and Compute Arithmetic  (medium · 25 min)

Skills: parameter counting, bytes per parameter, 6ND, MFU, KV cache     Similar: Kaplan 2020, Chinchilla 2022
Why it matters: "does a 7B model fit on one 80 GB GPU for training?", "how many GPU-days for this run?"
and "how large is the KV cache at 32k context?" open most scale conversations. Interviewers expect the
arithmetic in a minute, with the assumptions said out loud, before any talk of FSDP or parallelism.

Problem
-------
Six small pure-Python functions (no torch needed). GB means 10**9 bytes throughout (not GiB).

1. `transformer_params(vocab, d_model, n_layers, mlp_ratio=4, tied=True) -> int`
   Parameters of a decoder-only transformer with exactly this inventory (no biases in the linear
   layers, no learned position embeddings, e.g. RoPE):
     * token embedding: vocab * d_model; plus an output head of the same size when tied=False;
     * per block: attention Q, K, V, O projections: 4 * d_model**2 (plain multi-head, no GQA);
                  MLP up and down projections: 2 * d_model * d_ff, with d_ff = int(mlp_ratio * d_model);
                  two LayerNorms, each with a gain and a bias: 2 * (2 * d_model);
     * a final LayerNorm: 2 * d_model.
2. `training_memory_gb(n_params, param_bytes=2, grad_bytes=2, optim_bytes=12) -> float`
   Weights + gradients + optimiser state, before activations. The defaults are AdamW in mixed
   precision: bf16 weights (2) and gradients (2), plus an fp32 master copy and Adam's m and v
   (4 + 4 + 4 = 12). Hence the "16 bytes per parameter" rule.
3. `train_flops(n_params, n_tokens) -> float`: the 6 * N * D rule for one training run.
4. `training_days(flops, n_gpus, peak_flops, mfu) -> float`: wall-clock days when each GPU sustains
   mfu * peak_flops FLOP/s (MFU = model FLOPs utilisation, typically 0.3 to 0.5).
5. `kv_cache_bytes(batch, seq_len, n_layers, n_kv_heads, head_dim, bytes_per_elem=2) -> int`:
   keys AND values, for every layer, KV head, position and sequence of the batch.
6. `max_micro_batch(budget_bytes, static_bytes, act_bytes_per_sample) -> int`: the largest integer b
   with static_bytes + b * act_bytes_per_sample <= budget_bytes; 0 if not even one sample fits.

Examples
--------
    transformer_params(100, 8, 2)                       ->  2416
    transformer_params(100, 8, 2, tied=False)           ->  3216
    training_memory_gb(7e9)                             ->  112.0        # 7B params * 16 bytes
    train_flops(7e9, 2e12)                              ->  8.4e22       # 7B params, 2T tokens
    training_days(8.4e22, 1024, 312e12, 0.4)            ->  7.61         # 1024 A100s at 40% MFU
    kv_cache_bytes(1, 4096, 32, 32, 128)                ->  2147483648   # Llama-2-7B, 4k context: 2 GiB
    max_micro_batch(80 * 10**9, 14 * 10**9, 2 * 10**9)  ->  33

Aim for
-------
One line each. Then say the orders of magnitude out loud: 7B params -> 14 GB of bf16 weights, 112 GB
of training state (so one 80 GB GPU is not enough without sharding), ~1.9e5 A100-hours for 2T tokens.
"""

from __future__ import annotations


def transformer_params(vocab: int, d_model: int, n_layers: int, mlp_ratio: float = 4, tied: bool = True) -> int:
    # TODO: your code here
    raise NotImplementedError


def training_memory_gb(
    n_params: float, param_bytes: float = 2, grad_bytes: float = 2, optim_bytes: float = 12
) -> float:
    # TODO: your code here
    raise NotImplementedError


def train_flops(n_params: float, n_tokens: float) -> float:
    # TODO: your code here
    raise NotImplementedError


def training_days(flops: float, n_gpus: int, peak_flops: float, mfu: float) -> float:
    # TODO: your code here
    raise NotImplementedError


def kv_cache_bytes(
    batch: int, seq_len: int, n_layers: int, n_kv_heads: int, head_dim: int, bytes_per_elem: int = 2
) -> int:
    # TODO: your code here
    raise NotImplementedError


def max_micro_batch(budget_bytes: int, static_bytes: int, act_bytes_per_sample: int) -> int:
    # TODO: your code here
    raise NotImplementedError
