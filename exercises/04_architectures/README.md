# Track 04 · Architectures

Implement the building blocks of modern models from scratch in PyTorch: attention and its masks, the transformer
block, a tiny GPT, the Llama/Mistral ingredients (RoPE, RMSNorm, SwiGLU, GQA, KV cache), decoding, and the wider
toolbox (MoE, ViT, LoRA, VAE, DDPM, AdaLN-Zero, LSTM, BPE).

These are the "implement X live" questions of LLM and world-model labs. The maths is rarely the hard part. What
interviewers watch is whether you can produce a correct, shape-consistent implementation under time pressure while
explaining it, and whether you can answer the follow-ups (cost, memory, stability, what production systems do).

Conventions for the whole track:

- **Boolean masks use True = "may attend"**, like `F.scaled_dot_product_attention`. `nn.MultiheadAttention`'s
  `attn_mask` and `key_padding_mask` use the opposite (True = blocked). Converting is a `~`.
- Tensors are batch-first: `(B, T, D)` activations and `(B, H, T, Dh)` per-head tensors.
- Tests compare your code with PyTorch references (`F.scaled_dot_product_attention`, `nn.MultiheadAttention`,
  `nn.LayerNorm`, `nn.RMSNorm`, ...) after copying your weights into them, so keep the attribute names the problem
  statement asks for.

## How to approach "implement X live"

1. **Pin down the interface before coding (1-2 min).** Inputs, outputs and their shapes; batch-first or not; the mask
   convention; is there a bias; what happens at the edges (empty mask row, `T > block_size`). Say these out loud.
   Interviewers often leave them vague on purpose to see whether you ask.
2. **Write the shapes first.** Before any code, write the shape flow as comments, then fill in one line per comment:
   ```python
   # x (B, T, D) -> q, k, v (B, H, T, Dh)
   # scores (B, H, T, T) -> weights (B, H, T, T) -> out (B, H, T, Dh) -> (B, T, D)
   ```
3. **Use tiny, all-different dims.** `B, T, D, H = 2, 3, 8, 2` (so `Dh = 4`). If every dim is different, a wrong
   `transpose` or `view` fails loudly instead of silently producing a tensor of the right size. Put
   `assert out.shape == (B, T, D)` after each step while developing.
4. **Compare with a reference.** Load your weights into the PyTorch module and use `torch.testing.assert_close`. When
   no reference exists, test invariants: a causal model's early outputs must not change when you change a later token;
   a pre-LN block with zeroed output projections is the identity; cached decoding equals the full forward; RoPE
   preserves norms.
5. **Narrate.** Say what each line does and why ("scale by `1/sqrt(Dh)` so the logits stay O(1)"). When you make a
   choice, name the alternative ("I use `repeat_interleave`, so query heads 0-3 share KV head 0"). Silence is the most
   common way strong candidates underperform.
6. **Close with complexity and follow-ups.** Time and memory in terms of `B, T, D, H, L`, then what you would change
   in production (FlashAttention, fused kernels, preallocated caches, mixed precision).

Pitfalls that come up again and again:

| Pitfall | Symptom | Fix |
|---|---|---|
| `view` after `transpose` | `RuntimeError: view size is not compatible` | `.reshape(...)` or `.contiguous().view(...)` |
| Softmax over the wrong dim | rows do not sum to 1 over the keys | `softmax(dim=-1)` on `(..., T, S)` scores |
| Mask polarity flipped | model attends only to padding / the future | say the convention; `~mask` between APIs |
| Missing `1/sqrt(Dh)` | trains slowly, attention nearly one-hot | `scores / math.sqrt(Dh)` |
| `torch.arange(T)` on the CPU | device mismatch on GPU | `torch.arange(T, device=x.device)` |
| `is_causal=True` with a KV cache | decoded tokens see only the first key | bottom-right mask, `tril(diagonal=T_past)` (ar09) |
| Copying tied weights instead of sharing | embedding and head drift apart | `lm_head.weight = tok_emb.weight` (ar05) |

## Anatomy of a decoder-only transformer

```
token ids (B, T)
    |
    v
token embedding (V x D)  +  position embedding (T_max x D)      GPT-2: learned table
                                                                Llama: none; RoPE rotates
                                                                q and k inside attention
    |
    v   x (B, T, D): the residual stream
+------------------------- repeat N times (one block) -------------------------+
|                                                                              |
|   x ---+---> Norm ---> Attention (causal, H heads) ---> (+) ---> x           |
|        |                                                 ^                   |
|        +-------------------- residual -------------------+                   |
|                                                                              |
|   x ---+---> Norm ---> MLP (GELU 4D, or SwiGLU) ------> (+) ---> x           |
|        |                                                 ^                   |
|        +-------------------- residual -------------------+                   |
|                                                                              |
+------------------------------------------------------------------------------+
    |
    v
final Norm                      (pre-norm blocks never normalise the stream itself)
    |
    v
LM head (D x V)                 (often tied to the token embedding)
    |
    v
logits (B, T, V)  --> cross-entropy with the next token (training)
                  --> sampling (generation, ar10)
```

GPT-2 style: LayerNorm, learned positions, GELU MLP, tied head, biases. Llama/Mistral style: RMSNorm (ar07), RoPE
(ar06), SwiGLU (ar07), grouped-query attention (ar08), no biases, untied head.

## Cheat sheet: parameters, FLOPs, memory

Notation: `L` layers, `D` model width, `H` query heads, `KV` key/value heads, `Dh = D / H`, `V` vocabulary, `T`
sequence length, `N` parameters.

**Parameters per block**

| Component | GPT-2 style (with biases) | Llama style (no biases) |
|---|---|---|
| Attention (q, k, v, out) | `4 D² + 4 D` | `2 D² + 2 D² · KV/H` (GQA) |
| MLP | `8 D² + 5 D` (hidden `4 D`) | `3 D · h`, with `h ≈ 8D/3` rounded up, so `≈ 8 D²` |
| Norms | `4 D` (2 LayerNorms) | `2 D` (2 RMSNorms) |
| **Block total** | **`12 D² + 13 D`** | **`≈ 12 D²`** with MHA |

- Whole model: `N ≈ 12 · L · D²` plus embeddings (`V · D`, doubled if the head is untied, plus `T_max · D` for learned
  positions).
- GPT-2 small (`L=12, D=768, V=50257, T_max=1024`, tied): `85.1M + 38.6M + 0.8M ≈ 124M`.
- Llama 2 7B (`L=32, D=4096, h=11008, V=32000`, untied): `32 · (4 · 4096² + 3 · 4096 · 11008) + 2 · 32000 · 4096
  ≈ 6.48B + 0.26B = 6.74B`.

**Compute**

- Forward pass: `≈ 2 N` FLOPs per token (one multiply and one add per weight), plus attention: `≈ 4 · L · T · D` per
  token for `q kᵀ` and `weights @ v` (half of that with a causal kernel that skips masked tiles).
- Training (forward + backward): `≈ 6 N` FLOPs per token. Total training compute `C ≈ 6 · N · tokens`.
- Attention per layer and sequence: `O(T² · D)` time and `O(T²)` memory per head for the weights, unless
  FlashAttention avoids storing them. It dominates the matmuls once `T` exceeds about `6 D`.

**Memory**

- Weights: 2 bytes per parameter in bf16 (7B → about 14 GB).
- Mixed-precision training with Adam: about 16 bytes per parameter (bf16 weights and grads, fp32 master weights and
  two moments), before activations.
- KV cache (ar09):

  ```
  KV bytes = 2 (K and V) · L · KV · Dh · T · B · bytes_per_elem
  ```

  Llama-2-7B-like (32 layers, 32 KV heads, `Dh=128`, fp16): 512 KiB per token, 2 GiB for one 4096-token sequence,
  64 GiB for a batch of 32. Mistral 7B uses GQA with 8 KV heads (ar08): 128 KiB per token, 4× less.
- Decoding is memory-bandwidth bound. Each new token reads all the weights and the whole KV cache, so at batch size 1
  tokens/s ≈ memory bandwidth / (weight bytes + cache bytes).

## Exercises

Difficulty and target times are in `python gym.py list 04`.

| ID | Title | What it trains |
|---|---|---|
| ar01 | Scaled Dot-Product Attention | The attention equation, `1/sqrt(Dh)`, bool masks, `is_causal`, fully masked rows |
| ar02 | Multi-Head Attention | Splitting and merging heads, cross-attention, matching `nn.MultiheadAttention` |
| ar03 | Attention Masks: Causal, Padding, Sliding Window, Block-Causal | Masks from `arange` comparisons; Mistral's window; frame-causal video world models |
| ar04 | Pre-LN Transformer Block | Residual and norm wiring, fused QKV, the `12 D² + 13 D` count, pre-LN vs post-LN |
| ar05 | Tiny GPT | Embeddings, weight tying, init and the `log V` initial loss, causality, overfitting a toy sequence |
| ar06 | Rotary Position Embeddings (RoPE) | Rotate-half RoPE, relative-position property, context extension |
| ar07 | RMSNorm and SwiGLU Feed-Forward | The Llama/Mistral norm and MLP, the `8D/3` hidden-size rule |
| ar08 | Grouped-Query Attention | Sharing KV heads, MHA and MQA as special cases, KV-cache savings |
| ar09 | KV Cache for Incremental Decoding | Cached decoding equal to the full forward, offset causal masks, cache memory |
| ar10 | Decoding: Greedy, Temperature, Top-k, Top-p | Sampling from logits, truncation, the quality/diversity trade-off |
| ar11 | Sparse Mixture-of-Experts with Top-2 Routing | Routers, top-k dispatch, load balancing, compute vs parameter count |
| ar12 | Vision Transformer | Patch embedding, class token or pooling, positional embeddings for images |
| ar13 | LoRA Linear Layer | Low-rank adapters, scaling, zero init, merging into the base weight |
| ar14 | Variational Autoencoder and the ELBO | Reparameterisation trick, KL term, the ELBO as a loss |
| ar15 | DDPM: Noise Schedule, Training Loss, Sampling Step | Forward process in closed form, epsilon-prediction, one reverse step |
| ar16 | AdaLN-Zero Conditioning | Conditioning a transformer on time/class/action (DiT), zero-init gates |
| ar17 | LSTM Cell from Scratch | Gates and cell state; why the additive cell update helps gradients flow |
| ar18 | Byte-Pair Encoding Tokeniser | Merge learning and encoding, why tokenisation matters for LLMs |
| ar19 | Beam Search Decoding | Batched beams, finished hypotheses, length normalisation, an exact stopping rule |
| ar20 | Speculative Decoding | Draft-then-verify sampling, the accept/reject rule, why the output distribution is exactly the target's |

**Suggested order.** Core path: ar01 → ar02 → ar03 → ar04 → ar05. Then the modern LLM stack: ar07 → ar06 → ar08 →
ar09 → ar10. The rest can be done in any order. For world-model and robotics roles, prioritise ar03 (block-causal
masks), ar12, ar14, ar15 and ar16. For LLM labs, prioritise ar08-ar11, ar13 and ar18.

**Mock round.** Once the core path is green, redo ar05 from an empty file (block included) in 45 minutes, narrating
as you go, then add a KV cache to it.
