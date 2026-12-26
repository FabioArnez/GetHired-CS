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

# >>> HIDE
HINTS = [
    "Write each count as a product and name every factor: e.g. the KV cache is 2 (K and V) * layers * "
    "kv_heads * head_dim * positions * batch * bytes.",
    "transformer_params = embeddings + n_layers * (attention + MLP + 2 norms) + final norm. Only the "
    "embedding term changes with tied: the untied head adds another vocab * d_model.",
    "Days = flops / (n_gpus * peak_flops * mfu) / 86400. The 6 in 6ND is 2 FLOPs per parameter per token "
    "for the forward matmuls and 4 for the backward (gradients w.r.t. activations AND weights).",
    "max_micro_batch: (budget - static) // per_sample, clamped at 0. Use integers to avoid 31.999... -> 31.",
]
# <<< HIDE


def transformer_params(vocab: int, d_model: int, n_layers: int, mlp_ratio: float = 4, tied: bool = True) -> int:
    # >>> SOLUTION
    d = d_model
    d_ff = int(mlp_ratio * d)
    embeddings = vocab * d * (1 if tied else 2)  # the untied output head is another vocab x d matrix
    attention = 4 * d * d  # W_q, W_k, W_v, W_o
    mlp = 2 * d * d_ff  # up (d -> d_ff) and down (d_ff -> d)
    norms = 2 * (2 * d)  # two LayerNorms per block, gain + bias each
    return embeddings + n_layers * (attention + mlp + norms) + 2 * d  # + final LayerNorm
    # <<< SOLUTION


def training_memory_gb(
    n_params: float, param_bytes: float = 2, grad_bytes: float = 2, optim_bytes: float = 12
) -> float:
    # >>> SOLUTION
    return n_params * (param_bytes + grad_bytes + optim_bytes) / 1e9
    # <<< SOLUTION


def train_flops(n_params: float, n_tokens: float) -> float:
    # >>> SOLUTION
    return 6.0 * n_params * n_tokens  # 2 (forward) + 4 (backward) FLOPs per parameter per token
    # <<< SOLUTION


def training_days(flops: float, n_gpus: int, peak_flops: float, mfu: float) -> float:
    # >>> SOLUTION
    seconds = flops / (n_gpus * peak_flops * mfu)
    return seconds / 86400.0
    # <<< SOLUTION


def kv_cache_bytes(
    batch: int, seq_len: int, n_layers: int, n_kv_heads: int, head_dim: int, bytes_per_elem: int = 2
) -> int:
    # >>> SOLUTION
    return 2 * batch * seq_len * n_layers * n_kv_heads * head_dim * bytes_per_elem  # 2 = keys and values
    # <<< SOLUTION


def max_micro_batch(budget_bytes: int, static_bytes: int, act_bytes_per_sample: int) -> int:
    # >>> SOLUTION
    free = budget_bytes - static_bytes
    return max(0, free // act_bytes_per_sample)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * What the 16 bytes are: bf16 weights 2 + bf16 grads 2 + fp32 master weights 4 + Adam m 4 + Adam v 4.
#   Pure fp32 Adam is also 16 (4 + 4 + 8): mixed precision does not shrink the training state, it
#   speeds up the matmuls and halves the ACTIVATION memory. Inference in bf16 needs 2 bytes/param
#   (7B -> 14 GB), int8 1, int4 0.5, plus the KV cache.
# * Sharding the 16 bytes over W GPUs (per-GPU bytes/param): DDP 16; ZeRO-1 (optimiser) 4 + 12/W;
#   ZeRO-2 (+ grads) 2 + 14/W; ZeRO-3 / FSDP (+ weights) 16/W. A 7B model on 8 GPUs with FSDP:
#   112 / 8 = 14 GB each, leaving ~60 GB of an 80 GB card for activations -> max_micro_batch.
# * Activations (Korthikanti et al. 2022, bf16, no recomputation): about s*b*d*(34 + 5*a*s/d) bytes
#   per layer (s seq len, b micro-batch, d width, a heads). The 5*a*s/d term is the attention matrix,
#   which FlashAttention never materialises. Full activation checkpointing keeps only each block's
#   input (2*s*b*d bytes per layer) and recomputes the rest: +1 forward, i.e. ~8ND instead of 6ND
#   hardware FLOPs. MFU counts the model's 6ND only; HFU counts the recomputation too.
# * Where 6ND comes from: a matmul with an (m x n) weight costs 2mn FLOPs per token forward; the
#   backward needs the gradient w.r.t. the input (2mn) and w.r.t. the weight (2mn). Attention adds
#   ~6 * n_layers * seq_len * d per token (fwd + bwd), negligible unless seq_len is large vs d.
# * Chinchilla: compute-optimal D ~ 20 N. With C = 6ND this gives N ~ sqrt(C / 120).
#   Llama-2-7B (2T tokens, ~184k A100-hours reported) is far past compute-optimal on purpose:
#   inference cost depends on N, so over-training a small model is cheaper to serve.
# * KV cache: Llama-2-7B needs 0.5 MiB per token (2 * 32 * 32 * 128 * 2 bytes), so a 32k context is
#   16 GiB per sequence: this is why GQA (fewer KV heads), MQA, MLA, paged attention and KV
#   quantisation exist. kv_cache_bytes(1, 4096, 80, 8, 128) = 1.34e9: a 70B model with 8 KV heads
#   caches less per token than the 7B model with 32.
# * mlp_ratio for SwiGLU: three matrices of d x h equal two matrices with ratio 1.5 * h / d. Llama-2-7B
#   (h = 11008) -> ratio 4.03125, and the formula gives 6.74e9 parameters, as published.
# * GPU numbers to know: A100 312 TFLOP/s bf16 dense, H100 SXM ~989; 80 GB HBM; good large runs
#   reach 35-55% MFU. Always say GB vs GiB (7% apart) and dense vs sparse peak FLOPs.
# * Follow-ups: "why not a bigger micro-batch?" (activations, then use gradient accumulation);
#   "where is the rest of the memory?" (fragmentation, NCCL buffers, CUDA context ~1-2 GB,
#   temporary buffers of the optimiser step). Related: ds02 collectives, ds03 DDP by hand.
# <<< HIDE
