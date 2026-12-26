# Deep Learning and LLMs

Architectures and training of modern networks: normalisation, attention and its efficient variants, LLM training and post-training, adaptation and quantisation, generative models (VAEs, diffusion, flows), and ViT, CLIP and vision-language connectors.
Expect "why" follow-ups on every design choice: why $\sqrt d$, why pre-LN, why GQA, why the KL penalty. Rehearse the one-sentence reason first.

## Building blocks

### Q1. What does backpropagation cost relative to the forward pass, and what does it store? `[core]`

<details><summary>Answer</summary>

Backpropagation is reverse-mode automatic differentiation: one backward pass costs about twice the forward FLOPs, so a training step is about three forward passes.
For each matmul $Y = XW$, the backward computes both $\partial L/\partial X = GW^\top$ and $\partial L/\partial W = X^\top G$, each as expensive as the forward product. This gives the $2 + 4 = 6$ FLOPs per parameter per token behind the $6ND$ rule.
It stores the forward activations needed by each vector–Jacobian product; activation memory, not parameter memory, often dominates, which motivates activation checkpointing.

</details>

### Q2. Compare ReLU, GELU, SiLU/Swish, tanh and sigmoid, and explain gated units such as SwiGLU. `[core]`

<details><summary>Answer</summary>

- Sigmoid and tanh saturate (sigmoid's derivative is at most $1/4$), so deep stacks suffer vanishing gradients; sigmoid is also not zero-centred. They remain useful as gates.
- ReLU $\max(0,x)$: cheap, non-saturating for $x > 0$, sparse; units can "die" if pushed permanently negative.
- GELU $x\Phi(x)$ and SiLU $x\sigma(x)$: smooth, non-monotone near zero, standard in transformers.
- GLU variants: $\operatorname{SwiGLU}(x) = (\operatorname{SiLU}(xW_1)\odot xV)W_2$; a multiplicative gate improves quality at matched compute, and the hidden width is usually reduced (about $\frac83d$) to keep the parameter count equal to a $4d$ MLP.

*Practise: ar07*

</details>

### Q3. Why do residual connections make deep networks trainable? `[core]`

<details><summary>Answer</summary>

They add an identity path, $x_{l+1} = x_l + F_l(x_l)$, so gradients reach early layers without passing through every nonlinearity.
$\frac{\partial x_L}{\partial x_l} = \prod_{k=l}^{L-1}\Big(I + \frac{\partial F_k}{\partial x_k}\Big)$ contains the identity term, so the gradient does not vanish even if each $\partial F_k/\partial x_k$ is small.
Other views: the network behaves like an ensemble of many paths of different lengths; each block learns a small correction. Initialising the last layer of each branch to zero (or small) makes every block start as the identity, which stabilises deep training (e.g. AdaLN-zero, scaled residual projections).

*Practise: ar16*

</details>

### Q4. Compare BatchNorm, LayerNorm and RMSNorm. `[core]`

<details><summary>Answer</summary>

They differ in which axis the statistics are computed over.
- BatchNorm: per feature, across the batch (and spatial positions). Great for CNNs; depends on batch size, behaves differently at train and eval, leaks information across samples, needs SyncBN when per-GPU batches are small, and is awkward with variable-length sequences and autoregressive decoding.
- LayerNorm: per token, across features: $y = g\odot\frac{x - \mu}{\sqrt{\sigma^2+\epsilon}} + b$. Batch-independent, identical at train and test; standard in transformers.
- RMSNorm: drops mean-centring and bias, $y = g\odot x/\sqrt{\frac1d\sum_ix_i^2 + \epsilon}$. Cheaper and empirically as good in LLMs.
- GroupNorm: per sample over channel groups; a batch-independent choice for vision with small batches.

*Practise: np14, pt13, ar07*

</details>

### Q5. How does an LSTM mitigate vanishing gradients? `[core]`

<details><summary>Answer</summary>

Its cell state is updated additively through gates, so gradients can flow over many steps when the forget gate is near 1.
$f_t, i_t, o_t = \sigma(\cdot)$, $\tilde c_t = \tanh(\cdot)$, $c_t = f_t\odot c_{t-1} + i_t\odot\tilde c_t$, $h_t = o_t\odot\tanh(c_t)$.
$\partial c_t/\partial c_{t-1} = \operatorname{diag}(f_t)$ (plus indirect terms), so the product over time is controlled by learned gates rather than a fixed weight matrix's spectrum. Initialising the forget-gate bias positive (e.g. 1) helps early training. Exploding gradients are still handled by clipping.

*Practise: ar17*

</details>

### Q6. What should the cross-entropy loss be at initialisation for a $V$-class model, and why check it? `[core]`

<details><summary>Answer</summary>

About $\log V$ (e.g. $\ln 50{,}000\approx10.8$ for a 50k vocabulary; $\ln 10\approx2.3$ for 10 classes).
With small initial logits the softmax is near uniform, so the NLL of any label is $\log V$. A much larger value means logits are too large at init (poor output-layer scaling), which wastes early steps; a much smaller one suggests leakage (e.g. a causal mask bug lets the model see the target).
Pair it with "overfit one batch" as the first two sanity checks of any training script.

*Practise: db01*

</details>

### Q7. A network does not converge. How do you debug it? `[core]`

<details><summary>Answer</summary>

*Generic canon: deep-learning training checklists. The "debug a broken training loop" variant is reported by a secondary source for NVIDIA.*

Go from cheap to expensive and from data to model, changing one thing at a time.
1. Sanity checks: the loss at initialisation should be about $\log C$ for $C$ classes; the model must overfit one small batch to near-zero loss (if it cannot, it is a bug, not a hyperparameter).
2. The training loop: `zero_grad()` every step; `backward()` before `step()`; `train()` versus `eval()` modes (dropout, BatchNorm); the scheduler stepping per step or per epoch as intended; the optimiser actually holding the model's parameters (e.g. created before the model was replaced or wrapped); no stray `detach()` or `no_grad`.
3. Data: look at inputs and labels after the full pipeline (augmentation, normalisation); labels still aligned with inputs after shuffling; the right loss inputs (a softmax before `CrossEntropyLoss` is a classic); shapes and dtypes of targets (silent broadcasting between shapes $(N,)$ and $(N,1)$ in MSE); leakage if the result looks too good.
4. Optimisation: a learning-rate range test, warm-up, per-layer gradient norms (zero suggests dead units or a detached graph; exploding suggests a learning rate that is too high, so clip), the update-to-weight ratio; NaNs usually come from $\log 0$, division by zero or fp16 overflow (use fused stable losses, bf16 or loss scaling).
5. Architecture and initialisation: normalisation layers, residual connections, initialisation scale, the output layer's scale.
6. Only then tune hyperparameters, and compare against a known-good baseline on the same data.

*Practise: db01, db03, db07, db10, pt07*

</details>

## Attention and transformers

### Q8. Write scaled dot-product attention and explain the $\sqrt{d_k}$. `[core]`

<details><summary>Answer</summary>

$\operatorname{Attention}(Q,K,V) = \operatorname{softmax}\Big(\frac{QK^\top}{\sqrt{d_k}} + M\Big)V$, with an additive mask $M$ of $0$ or $-\infty$.
If the components of $q$ and $k$ are independent with mean 0 and variance 1, then $q^\top k = \sum_{i=1}^{d_k}q_ik_i$ has variance $d_k$. Without scaling, logits grow like $\sqrt{d_k}$, the softmax saturates towards one-hot, and its Jacobian $\operatorname{diag}(p) - pp^\top$ becomes nearly zero, so gradients vanish. Dividing by $\sqrt{d_k}$ keeps logit variance about 1 at initialisation.

*Practise: ar01*

</details>

### Q9. What is the time and memory complexity of self-attention, and when does attention dominate a transformer block's FLOPs? `[core]`

<details><summary>Answer</summary>

$O(n^2d)$ time and $O(n^2)$ memory for the score matrix per head (unless fused); the projections and MLP are $O(nd^2)$.
Per layer, forward FLOPs are about $24nd^2$ for the QKV/output projections and a $4d$ MLP, plus $4n^2d$ for $QK^\top$ and the attention-weighted sum of $V$. Attention dominates when $n\gtrsim6d$.
FlashAttention removes the $O(n^2)$ memory but not the $O(n^2)$ compute; sub-quadratic alternatives include sliding windows, linear attention and state-space models.

</details>

### Q10. Why use multiple attention heads? `[core]`

<details><summary>Answer</summary>

Each head attends with its own projections in a $d/h$-dimensional subspace, so the layer can mix several relation patterns (syntax, position, coreference) at the same total cost as one full-width head.
Implementation: project to $Q,K,V$ of width $d$, reshape to $(B, h, n, d/h)$, attend per head, concatenate, apply the output projection $W_O$.
A single softmax can only produce one weighted average per query; multiple heads allow several. Many heads are prunable after training, suggesting redundancy.

*Practise: ar02*

</details>

### Q11. How do causal and padding masks work, and what goes wrong with fully masked rows? `[core]`

<details><summary>Answer</summary>

Masks set disallowed logits to $-\infty$ (or a large negative number) before the softmax, so those positions receive zero weight.
- Causal: query $i$ may attend to keys $j\le i$ (lower-triangular allowed region).
- Padding: mask keys that are padding tokens; combine with causal by logical AND of the "allowed" masks.
- Fully masked row (e.g. a query that is itself padding): softmax of all $-\infty$ is $0/0 = $ NaN. Use a finite large negative value, or zero the output for those rows.
- Know your convention: some APIs use True = "may attend", others True = "masked out".
- Large negative constants must respect the dtype: $-10^9$ overflows fp16; use the dtype's minimum.

*Practise: ar03*

</details>

### Q12. Pre-LN versus post-LN transformers: what is the difference and why did pre-LN win? `[core]`

<details><summary>Answer</summary>

Post-LN (original transformer) normalises after the residual addition, $x \leftarrow \operatorname{LN}(x + F(x))$; pre-LN normalises the branch input, $x\leftarrow x + F(\operatorname{LN}(x))$, keeping a clean identity path.
- Post-LN: gradients near the output are large at initialisation, so it needs careful warm-up and becomes unstable in deep models; when it trains, final quality can be good.
- Pre-LN: stable, trains without long warm-up, standard in LLMs. Downsides: the residual stream's norm grows with depth, so later layers contribute relatively less; a final LayerNorm before the output head is required.
- Variants address both: sandwich norm, scaled initialisation, QK-norm (normalising queries and keys to stop attention-logit growth).

</details>

### Q13. Encoder-only, decoder-only and encoder–decoder transformers: when is each used? `[core]`

<details><summary>Answer</summary>

- Encoder-only (BERT-style): bidirectional attention, trained with masked-token objectives; strong representations for classification and retrieval; not natural for generation.
- Decoder-only (GPT-style): causal attention with next-token prediction; one objective covers generation and in-context learning; KV caching makes inference efficient. Dominant for LLMs.
- Encoder–decoder (T5-style): bidirectional encoder plus causal decoder with cross-attention; natural for input-to-output tasks (translation, speech recognition).
Vision and multimodal models mix these: ViT encoders, VLMs that project image tokens into a decoder-only LLM, VLAs that add action outputs.

</details>

### Q14. Why do transformers need positional information? Compare sinusoidal and learned embeddings. `[core]`

<details><summary>Answer</summary>

Self-attention is permutation-equivariant: permuting input tokens permutes the outputs identically, so without positions "dog bites man" equals "man bites dog".
- Sinusoidal (added to inputs): $PE_{(p,2i)} = \sin(p/10000^{2i/d})$, $PE_{(p,2i+1)} = \cos(p/10000^{2i/d})$. Multiple frequencies; a fixed offset corresponds to a rotation of each frequency pair, a linear map, so relative positions are easy to express. No parameters.
- Learned absolute embeddings: flexible, but undefined beyond the trained length and poor at extrapolation.
- Relative schemes (T5 bias, RoPE, ALiBi) inject positions into the attention scores and generalise better across lengths.

</details>

### Q15. How does RoPE work, and how is it used to extend context length? `[core]`

<details><summary>Answer</summary>

RoPE rotates each pair of query/key dimensions by an angle proportional to the position, so the dot product depends only on the relative offset.
For pair $i$ with frequency $\theta_i = b^{-2i/d}$ (commonly $b = 10000$), position $m$ applies a 2-D rotation $R_{m\theta_i}$. Since rotations compose, $\langle R_mq, R_nk\rangle = \langle q, R_{n-m}k\rangle$.
- Applied to $q$ and $k$ only, not to $v$; no parameters; long-range scores decay on average.
- Context extension: position interpolation (rescale positions to fit the trained range), or increasing the base / frequency-dependent scaling (NTK-aware, YaRN), usually with a short fine-tune on long sequences.

*Practise: ar06*

</details>

### Q16. What is ALiBi? `[deep]`

<details><summary>Answer</summary>

Attention with Linear Biases adds $-m_h\cdot(i - j)$ to the logit of query $i$ and key $j\le i$, with a fixed head-specific slope $m_h$ (a geometric sequence across heads) and no positional embeddings.
Closer tokens are favoured with a different recency scale per head. It was proposed for train-short, test-long extrapolation, and it is simple and parameter-free. RoPE with scaling became the more common choice in large LLMs.

</details>

### Q17. Walk through a decoder-only LLM from tokens to logits, and count its parameters. `[core]`

<details><summary>Answer</summary>

*Reported: Google DeepMind research-scientist loop, "explain transformers in the context of LLMs" (candidate report on Glassdoor). The parameter count is the check expected when you code the block.*

Tokens, embeddings, $L$ identical pre-norm blocks, a final norm, the unembedding, then logits over the vocabulary; trained with next-token cross-entropy under a causal mask.
1. A BPE tokeniser maps text to ids; an embedding table $E\in\mathbb R^{V\times d}$ gives vectors; positions enter through RoPE inside attention, with no learned position table.
2. Each block: $h\leftarrow h+\operatorname{Attn}(\operatorname{RMSNorm}(h))$, then $h\leftarrow h+\operatorname{MLP}(\operatorname{RMSNorm}(h))$. Attention projects to $Q, K, V$, applies the causal mask and $\operatorname{softmax}(QK^\top/\sqrt{d_h})V$ per head, then an output projection. The MLP is SwiGLU: $W_{\text{down}}\big(\operatorname{SiLU}(W_{\text{gate}}h)\odot W_{\text{up}}h\big)$.
3. A final RMSNorm, then logits $hE^\top$ (tied) or $hW_{\text{out}}^\top$; the softmax sits inside the loss at training time and inside the sampler at inference.

Parameter count, ignoring norms and biases:
- Attention with $n_h$ query heads and $n_{kv}$ key–value heads of size $d_h = d/n_h$: $d^2$ each for $Q$ and the output, $2d\,n_{kv}d_h$ for $K$ and $V$; $4d^2$ with full multi-head attention.
- MLP: a $4d$ GELU MLP has $8d^2$; SwiGLU has three matrices, so its hidden size is set to about $\frac83d$ to keep about $8d^2$.
- Per block about $12d^2$; in total about $12Ld^2+Vd$ (another $Vd$ if the output matrix is untied). For $d = 4096$ and $L = 32$: $12\cdot32\cdot4096^2\approx6.4$B, plus the embedding tables.
- Training compute is about $6ND$; the KV cache holds $2Ln_{kv}d_h$ values per token.
Design choices to justify: pre-norm for stability, RMSNorm for cost, SwiGLU for quality at equal parameter count, RoPE for relative positions and context extension, GQA for KV-cache size.

*Practise: ar04, ar05, ar07*

</details>

## Efficient inference

### Q18. What does the KV cache store, and how big is it? `[core]`

<details><summary>Answer</summary>

During autoregressive decoding, the keys and values of all previous tokens for every layer, so each new token computes only its own $q, k, v$ instead of recomputing the prefix.
Memory per token $= 2\times n_{\text{layers}}\times n_{\text{kv heads}}\times d_{\text{head}}\times$ bytes per element.
Example: 32 layers, 32 KV heads of dimension 128 (full MHA, $d = 4096$), fp16: $2\times32\times4096\times2 = 512$ KiB per token, so a 4k-token sequence needs 2 GiB, and a batch of 32 such sequences needs 64 GiB, more than the weights of a 7B model.
Levers: GQA/MQA, KV-cache quantisation, sliding windows, paged allocation, prefix sharing.

*Practise: ar09, ds01*

</details>

### Q19. What are MQA and GQA, and why are they used? `[core]`

<details><summary>Answer</summary>

They share key/value heads across query heads: MQA uses one KV head for all query heads; GQA uses $g$ groups, each sharing one KV head ($1 < g < h$).
The KV cache and the memory traffic per decoded token shrink by $h/g$, which speeds memory-bound decoding. GQA keeps quality close to full MHA; MQA can lose some quality. An existing MHA checkpoint can be converted by mean-pooling the KV heads within each group and briefly continuing training.
Implementation: repeat (or broadcast) each KV head across its group of query heads before the attention product.

*Practise: ar08*

</details>

### Q20. Why is prefill compute-bound and decoding memory-bandwidth-bound? `[core]`

<details><summary>Answer</summary>

Prefill processes many prompt tokens in parallel, so each weight loaded from memory is used for many tokens (high arithmetic intensity); decoding produces one token per sequence per step, so every weight and the whole KV cache are read to do very little compute.
- Decode latency lower bound per step $\approx$ (bytes of weights + KV cache read) / memory bandwidth.
- Batching many sequences reuses each weight read, raising throughput until compute or KV-cache memory limits.
- Hence: weight-only quantisation speeds decoding; GQA and KV quantisation cut cache traffic; speculative decoding turns sequential steps into a parallel verification.

</details>

### Q21. What is sliding-window attention, and what are attention sinks? `[deep]`

<details><summary>Answer</summary>

Each token attends only to the previous $W$ tokens: cost $O(nW)$ and a rolling KV cache of size $W$; stacking $L$ layers gives an effective receptive field of up to about $L\cdot W$ tokens.
It is often interleaved with full-attention layers or combined with a few global tokens to keep long-range retrieval.
Attention sinks: trained LLMs put large attention mass on the first few tokens regardless of content (the softmax needs somewhere to put probability). A naive rolling window that evicts those tokens can degrade sharply; keeping the initial tokens in the cache alongside the window restores stable streaming generation.

</details>

### Q22. Explain the idea behind FlashAttention. `[core]`

<details><summary>Answer</summary>

It computes exact attention without materialising the $n\times n$ score matrix in GPU main memory (HBM), by tiling $Q$, $K$, $V$ into on-chip SRAM and using an online softmax.
Online softmax for a query row, processing key blocks one at a time with running maximum $m$, normaliser $\ell$ and output $o$:
$m' = \max(m, \max_js_j)$, $\ell' = \ell e^{m - m'} + \sum_je^{s_j - m'}$, $o' = oe^{m - m'} + \sum_je^{s_j - m'}v_j$; at the end divide $o$ by $\ell$.
- Memory is $O(n)$; speed comes from far fewer HBM reads and writes (attention is memory-bound), not fewer FLOPs.
- The backward pass recomputes attention blocks from $Q$, $K$, $V$ and the saved per-row log-sum-exp instead of storing the probabilities.

*Practise: ar01*

</details>

### Q23. What are paged attention and continuous batching? `[deep]`

<details><summary>Answer</summary>

Two serving techniques that raise throughput for variable-length requests.
- Paged attention: the KV cache is stored in fixed-size blocks addressed through a block table (like virtual-memory pages), which removes the fragmentation and over-reservation of contiguous per-request buffers and allows sharing prefixes (copy-on-write) between requests.
- Continuous (iteration-level) batching: the scheduler adds and removes sequences at every decoding step rather than waiting for a whole batch to finish, so short requests do not wait for long ones and the GPU stays full.
Together they let a server fit many more concurrent sequences in the same memory.

</details>

### Q24. How does speculative decoding work, and why is the output distribution unchanged? `[deep]`

<details><summary>Answer</summary>

A cheap draft model proposes $k$ tokens; the target model scores all of them in one parallel forward pass; tokens are accepted left to right by a rejection rule that makes the result exactly distributed as the target.
Rule: for a drafted token $x\sim q$, accept with probability $\min(1, p(x)/q(x))$; on the first rejection, sample a replacement from the normalised residual $\max(0, p - q)$ and stop. If all $k$ are accepted, sample one extra token from $p$.
The speed-up depends on the acceptance rate (how well $q$ matches $p$) and on the draft being much cheaper; the saving comes from turning sequential memory-bound steps into one parallel verification.

</details>

### Q25. Compare decoding strategies: greedy, beam search, temperature, top-k, top-p and min-p. `[core]`

<details><summary>Answer</summary>

- Greedy: argmax each step; deterministic, prone to repetition.
- Beam search: keep the $B$ best partial sequences by log-probability; good for tasks with one correct output (translation, ASR); in open-ended generation it produces bland, repetitive text.
- Temperature: sample from $\operatorname{softmax}(z/T)$; $T < 1$ sharpens, $T > 1$ flattens.
- Top-k: sample among the $k$ most likely tokens; a fixed $k$ is too loose for peaked distributions and too tight for flat ones.
- Top-p (nucleus): smallest set with cumulative probability at least $p$; adapts to the shape.
- Min-p: keep tokens with probability at least $p_{\min}$ times that of the top token.
- Also repetition/frequency penalties, and constrained decoding for structured output (grammars, JSON).

*Practise: ar10*

</details>

### Q26. How can you cut attention's quadratic cost for long sequences, and what does each approach give up? `[deep]`

<details><summary>Answer</summary>

*Secondary source, unverified: DataInterview's Google DeepMind guide.*

Exact attention costs $O(n^2d)$ FLOPs; FlashAttention removes the $O(n^2)$ memory traffic but not the FLOPs, so long contexts need a change in what is computed.
- Sliding-window attention: each token attends to the previous $w$ tokens, $O(nwd)$; stacking $L$ layers gives a receptive field of about $Lw$, and the KV cache becomes a rolling buffer of size $w$ (Mistral 7B used this). It loses direct long-range access, so it is often mixed with global layers or tokens.
- Sparse patterns: local plus strided plus a few global tokens (Longformer- and BigBird-style); near-linear cost, harder kernels.
- Linear attention: replace $\exp(q^\top k)$ by a kernel $\phi(q)^\top\phi(k)$, so $\sum_j\phi(q_i)^\top\phi(k_j)v_j = \phi(q_i)^\top\big(\sum_j\phi(k_j)v_j^\top\big)$, computed in $O(nd^2)$ with a $d\times d$ running state for causal decoding (a linear RNN). It loses the sharp, content-based selection of the softmax and is weaker at exact recall and copying.
- State-space models and gated linear recurrences (Mamba-style selective SSMs and relatives): a fixed-size state, parallel scans for training, constant memory per generated token. Same limitation: a fixed state must compress the whole past, so hybrids interleave a few attention layers.
- KV compression: evicting or merging cache entries (keeping attention sinks and heavily attended tokens), low-rank latent caches (MLA), retrieval over past chunks.
Say which regime you are in: attention dominates a block's FLOPs only when $n\gtrsim6d$; below that the MLP costs more.

*Practise: ar03*

</details>

### Q27. How does beam search work, and why does it need length normalisation? `[core]`

<details><summary>Answer</summary>

*Generic canon.*

Keep the $B$ best partial sequences; at each step extend each by every token ($B\cdot V$ candidates), score by cumulative log-probability, keep the top $B$; move hypotheses that emit EOS to a finished list; stop when the best finished hypotheses cannot be beaten by any live one, or at a maximum length.
- Cost per step: a batched forward pass over $B$ sequences and a top-$B$ over $B\cdot V$ scores; after each step the KV cache must be reordered (gathered) by the parent-beam indices.
- Length bias: every token adds a negative log-probability, so shorter hypotheses win. Normalise the score by $\lvert y\rvert^\alpha$ with $\alpha\in[0,1]$ tuned on validation data, or use the GNMT penalty $\big((5+\lvert y\rvert)/6\big)^\alpha$, or add a per-token bonus.
- Beam search approximates the most likely sequence, which suits tasks with one correct output (translation, speech recognition, constrained decoding). In open-ended generation the most likely sequence is bland and repetitive, and larger beams can make quality worse.
- Diverse beam search penalises similarity between groups of beams.

</details>

## LLM training

### Q28. How does byte-pair encoding work, and what artefacts does tokenisation cause? `[core]`

<details><summary>Answer</summary>

Start from bytes (or characters) and repeatedly merge the most frequent adjacent pair into a new token until the vocabulary reaches its target size; encoding applies the learned merges in order.
- Byte-level BPE has no unknown tokens.
- Vocabulary size trades sequence length (compute) against embedding/softmax size and rare-token training signal.
- Artefacts: digits split inconsistently (arithmetic), words split differently with or without a leading space, poor compression for under-represented languages (more tokens per word means higher cost and shorter effective context), difficulty with character-level tasks such as spelling.

*Practise: ar18*

</details>

### Q29. What do scaling laws say, and what was the Chinchilla result? `[core]`

<details><summary>Answer</summary>

Pretraining loss falls as a smooth power law in parameters $N$, data $D$ and compute $C$, over many orders of magnitude, when the other factors are not bottlenecks.
Chinchilla: for a fixed compute budget $C\approx6ND$, the loss-optimal allocation scales $N$ and $D$ in roughly equal proportion with compute, which works out to roughly 20 training tokens per parameter; earlier large models were under-trained for their size.
Practice since then: models are often trained on far more tokens than compute-optimal, because inference cost scales with $N$, so a smaller model trained longer is cheaper to serve. Scaling laws are also used to tune hyperparameters on small models and extrapolate.

</details>

### Q30. Derive the $6ND$ estimate of training FLOPs. `[core]`

<details><summary>Answer</summary>

Each parameter participates in one multiply–add per token in the forward pass (2 FLOPs), and the backward pass costs about twice the forward (4 FLOPs), giving $6$ FLOPs per parameter per token, so $C\approx6ND$.
It ignores the attention score computation (about $4n d$ FLOPs per token per layer forward, significant only for long contexts), embeddings, and recomputation from activation checkpointing (which adds another forward, giving about $8ND$ in hardware FLOPs). Inference costs about $2N$ FLOPs per generated token.

*Practise: ds01*

</details>

### Q31. How does a mixture-of-experts layer work, and what are its failure modes? `[core]`

<details><summary>Answer</summary>

A router picks, for each token, the top-$k$ of $E$ expert MLPs and combines their outputs weighted by the router's (renormalised) probabilities; total parameters grow with $E$ while active compute per token grows with $k$.
- Load balancing: without it, the router collapses onto a few experts. Typical auxiliary loss: $\alpha E\sum_if_iP_i$, where $f_i$ is the fraction of tokens dispatched to expert $i$ and $P_i$ the mean router probability for it. Some recent designs use bias-adjusted routing instead of an auxiliary loss.
- Capacity: each expert processes at most (capacity factor $\times$ tokens/$E$); overflow tokens are dropped (passed through the residual), which makes outputs depend on other tokens in the batch.
- Stability: router z-loss penalises large router logits; routing in fp32.
- Systems: expert parallelism needs all-to-all communication for dispatch and combine; imbalance creates stragglers; inference needs all expert weights in memory.

*Practise: ar11*

</details>

### Q32. Contrast pretraining, supervised fine-tuning, RLHF and DPO. `[core]`

<details><summary>Answer</summary>

- Pretraining: next-token prediction on huge unlabelled corpora; learns knowledge and general capabilities.
- SFT: next-token loss on curated prompt–response demonstrations (loss usually only on response tokens); teaches format and instruction following.
- RLHF: fit a reward model on human preference pairs with the Bradley–Terry model $P(y_w\succ y_l) = \sigma(r(x,y_w) - r(x,y_l))$, then optimise the policy (e.g. PPO) to maximise reward minus $\beta \mathrm{KL}(\pi\Vert\pi_{\text{ref}})$.
- DPO: optimises the same KL-regularised objective directly on preference pairs, with no reward model or RL loop:

$$\mathcal L_{\text{DPO}} = -\log\sigma\Big(\beta\log\frac{\pi_\theta(y_w\mid x)}{\pi_{\text{ref}}(y_w\mid x)} - \beta\log\frac{\pi_\theta(y_l\mid x)}{\pi_{\text{ref}}(y_l\mid x)}\Big).$$

</details>

### Q33. Why does RLHF include a KL penalty to the reference model, and how does DPO follow from it? `[deep]`

<details><summary>Answer</summary>

The reward model is only accurate near the data it was trained on, so unconstrained optimisation finds outputs that exploit its errors (reward over-optimisation); the KL term keeps the policy near the reference model, preserves fluency and diversity, and limits drift.
The KL-regularised objective $\max_\pi\mathbb E[r(x,y)] - \beta \mathrm{KL}(\pi\Vert\pi_{\text{ref}})$ has the closed-form optimum $\pi^\star(y\mid x) = \pi_{\text{ref}}(y\mid x)e^{r(x,y)/\beta}/Z(x)$.
Inverting gives $r(x,y) = \beta\log\frac{\pi^\star(y\mid x)}{\pi_{\text{ref}}(y\mid x)} + \beta\log Z(x)$; substituting into Bradley–Terry, $Z(x)$ cancels in the difference between the two responses, which gives the DPO loss.

</details>

### Q34. What is GRPO, and what is RL from verifiable rewards? `[deep]`

<details><summary>Answer</summary>

RL with verifiable rewards trains on tasks whose outcome can be checked automatically (unit tests, exact maths answers), avoiding a learned reward model and its exploitation.
GRPO (group relative policy optimisation) samples a group of $G$ responses per prompt, scores them, and uses the group-normalised reward $(r_i - \operatorname{mean}(r))/\operatorname{std}(r)$ as each response's advantage, with a PPO-style clipped objective and a KL term; no value network is needed.
Issues: sparse rewards on hard prompts (all-zero groups give no signal), length biases, reward hacking of weak verifiers, and entropy collapse.

</details>

### Q35. What is teacher forcing, and what is exposure bias? `[core]`

<details><summary>Answer</summary>

Teacher forcing trains an autoregressive model by conditioning each step on the ground-truth prefix, so all positions train in parallel.
Exposure bias: at inference the model conditions on its own (possibly wrong) outputs, a distribution it never saw in training, so errors can compound. It is the sequence-model analogue of covariate shift in behaviour cloning and of compounding error in world-model rollouts.
Mitigations: scheduled sampling, sequence-level training (RL fine-tuning), multi-step rollout losses for dynamics models.

</details>

### Q36. Top-k routing in a mixture-of-experts layer is not differentiable. How do gradients reach the router? `[deep]`

<details><summary>Answer</summary>

*Secondary source, unverified: Mistral-focused prep sites, turned into a maths question.*

The discrete choice of experts gets no gradient; the router learns through the continuous gate values that weight the selected experts' outputs, plus auxiliary losses.
- Output $y = \sum_{i\in\operatorname{TopK}(x)}g_i(x)E_i(x)$ with $g$ the softmax of the router logits. Since $\partial y/\partial g_i = E_i(x)$ for selected experts, the task gradient raises the gates of experts whose outputs reduce the loss and lowers the others; when the softmax is taken over all experts before selection, its Jacobian also moves the logits of unselected experts.
- The selected set is piecewise constant in the logits: its derivative is zero almost everywhere and undefined at ties, so the gradient says nothing about switching to an expert that was not chosen.
- Edge case: with $k = 1$ and gates renormalised over the chosen expert only, $g = 1$ exactly and the router receives no task gradient at all; Switch Transformer therefore scales the chosen expert's output by its full softmax probability.
- Auxiliary signals: the load-balancing loss $\alpha E\sum_if_iP_i$ is differentiable through the mean router probabilities $P_i$ (the dispatch fractions $f_i$ are treated as constants); the router z-loss; or bias-adjusted routing without an auxiliary loss.
- Alternatives: noisy top-$k$ gating for exploration, straight-through or Gumbel-softmax estimators, soft MoE (each expert slot processes a weighted mixture of tokens), expert-choice routing (experts pick tokens).

*Practise: ar11, pt05*

</details>

### Q37. What are multi-head latent attention and multi-token prediction, as used in DeepSeek-V3? `[deep]`

<details><summary>Answer</summary>

*Reported: Google DeepMind research-scientist loop, "training approach of large models like Gemini, DeepSeek" (candidate report on Glassdoor).*

Two efficiency ideas from the DeepSeek-V2/V3 line, used alongside a fine-grained mixture of experts and RL post-training.
- Multi-head latent attention (MLA): instead of caching per-head keys and values, cache one small latent vector per token, $c_t = W_{\text{DKV}}h_t$, and reconstruct keys and values with up-projections. At inference the up-projections can be absorbed into the query and output projections, so attention works directly against the cached latents; the cache shrinks to roughly the size of a GQA cache with few groups while every head keeps its own keys and values. RoPE would block the absorption (the rotation sits between the two projections), so a small separate key component carries the rotary position ("decoupled RoPE"), shared across heads.
- Multi-token prediction (MTP): extra sequential modules predict tokens further ahead; each combines the previous depth's representation with the embedding of the next true token, which keeps the causal chain, and adds a weighted loss. It densifies the training signal per token; at inference the modules can be dropped or used as a draft model for speculative decoding.
- Other ingredients of the same recipe worth naming: auxiliary-loss-free load balancing (a per-expert bias on routing scores, adjusted according to load), shared experts plus many small routed experts, FP8 mixed-precision training, and GRPO with verifiable rewards for the reasoning model (DeepSeek-R1).
The common thread: these designs attack inference memory bandwidth (the KV cache) and the amount of training signal per token.

</details>

## Adaptation and compression

### Q38. How does LoRA work, and what does QLoRA add? `[core]`

<details><summary>Answer</summary>

LoRA freezes the pretrained weight $W_0$ and learns a low-rank update: $W = W_0 + \frac{\alpha}{r}BA$, with $A\in\mathbb R^{r\times d_{\text{in}}}$ randomly initialised and $B\in\mathbb R^{d_{\text{out}}\times r}$ initialised to zero so training starts from the pretrained function.
- Trainable parameters drop from $d_{\text{out}}d_{\text{in}}$ to $r(d_{\text{in}} + d_{\text{out}})$; optimiser state shrinks accordingly; adapters are small and swappable.
- At deployment, merge $BA$ into $W_0$: no inference overhead.
- Premise: fine-tuning updates have low intrinsic rank.
- QLoRA: keep the frozen base in 4-bit (NormalFloat4) with double quantisation of the scales, backpropagate through it into bf16 LoRA adapters, and use paged optimisers to absorb memory spikes; this makes fine-tuning large models feasible on one GPU.

*Practise: ar13*

</details>

### Q39. Explain quantisation basics: PTQ versus QAT, symmetric versus asymmetric, per-tensor versus per-channel. `[core]`

<details><summary>Answer</summary>

Uniform quantisation maps $x$ to integers $q = \operatorname{clamp}(\operatorname{round}(x/s) + z, q_{\min}, q_{\max})$ and back to $\hat x = s(q - z)$, with scale $s$ and zero point $z$.
- Symmetric ($z = 0$) suits roughly zero-centred weights; asymmetric suits one-sided activations (after ReLU).
- Granularity: per-tensor (one scale), per-channel (one per output channel, standard for weights), per-group (blocks of e.g. 64–128 weights, common for 4-bit LLM weights). Finer granularity means less error and more scale overhead.
- PTQ (post-training): calibrate scales on a small dataset; cheap; can fail at low bit-widths.
- QAT: simulate quantisation in the forward pass (fake-quant) during training, pass gradients with the straight-through estimator; recovers accuracy at low bit-widths but costs training.
- Error sources: rounding error (about $s^2/12$ variance per element when the error is roughly uniform) versus clipping error; choosing the range trades one for the other.

*Practise: un12*

</details>

### Q40. Why are LLM activations hard to quantise, and what are the fixes? `[deep]`

<details><summary>Answer</summary>

A few hidden channels carry activations orders of magnitude larger than the rest (systematic outliers that emerge at scale), so a per-tensor activation scale wastes almost all integer levels on them.
Fixes:
- Mixed-precision decomposition (LLM.int8()): keep outlier channels in fp16, the rest in int8.
- SmoothQuant: move scale from activations into weights with a per-channel factor $s_j = \max\lvert X_j\rvert^\alpha/\max\lvert W_j\rvert^{1-\alpha}$, i.e. $XW = (X\operatorname{diag}(s)^{-1})(\operatorname{diag}(s)W)$.
- Rotations (e.g. Hadamard transforms, as in QuaRot/SpinQuant-style methods): an orthogonal rotation spreads outlier energy across channels without changing the function.
- Weight-side methods: GPTQ (quantise column by column using second-order information from calibration activations to compensate error); AWQ (protect salient weight channels identified by activation magnitude via scaling).

</details>

### Q41. Weight-only versus weight-and-activation quantisation: which speeds up what? `[deep]`

<details><summary>Answer</summary>

Weight-only quantisation (e.g. 4-bit weights, bf16 activations) mainly speeds memory-bound decoding by cutting the bytes read per token; the matmul still runs in higher precision after dequantisation.
Weight-and-activation quantisation (W8A8, FP8) lets the matmul itself run on low-precision tensor cores, which speeds compute-bound prefill and large-batch serving, but it is harder because of activation outliers.
KV-cache quantisation is a third axis, important for long contexts and large batches.

</details>

### Q42. What is the straight-through estimator? `[core]`

<details><summary>Answer</summary>

A surrogate gradient for non-differentiable operations such as rounding: use the true operation in the forward pass but treat it as the identity (often only inside the clipping range) in the backward pass.
Rounding has zero derivative almost everywhere, so exact gradients would stop learning. STE is biased but works well in QAT, binary networks and VQ-VAEs (where codebook lookups pass encoder gradients straight through). Learned step-size methods also learn the quantisation scale with a similar surrogate.

*Practise: un12*

</details>

### Q43. How does mixed-precision training work? `[core]`

<details><summary>Answer</summary>

Run matmuls and most activations in bf16 or fp16 on tensor cores, while keeping master weights, optimiser states and sensitive reductions in fp32.
- fp16 needs loss scaling: multiply the loss by $S$ so small gradients do not underflow, unscale before clipping and the optimiser step, and use dynamic scaling (halve $S$ and skip the step on inf/NaN, grow it periodically).
- bf16 has fp32's exponent range, so loss scaling is usually unnecessary; its coarse mantissa is why master weights stay in fp32 (small updates would otherwise round away).
- Keep softmax, normalisation statistics and the loss in fp32; autocast handles most of this.

</details>

### Q44. How does knowledge distillation work, and why multiply by $T^2$? `[core]`

<details><summary>Answer</summary>

Train a student to match the teacher's softened distribution, $\mathcal L = (1-\lambda)\operatorname{CE}(y, p_s) + \lambda T^2 \mathrm{KL}\big(\operatorname{softmax}(z_t/T)\Vert\operatorname{softmax}(z_s/T)\big)$.
High temperature exposes the "dark knowledge" in the teacher's relative probabilities of wrong classes. The gradient of the soft term with respect to the student logits scales like $1/T^2$, so multiplying by $T^2$ keeps its magnitude comparable across temperatures.
LLM variants: on-policy distillation (student generates, teacher scores), sequence-level distillation, reverse-KL objectives.

</details>

### Q45. What is catastrophic forgetting, and how do you mitigate it when fine-tuning? `[core]`

<details><summary>Answer</summary>

*Secondary source, unverified: DataInterview's Google DeepMind guide.*

Training on a new task or distribution overwrites parameters that encoded earlier capabilities, so performance on the old data drops sharply: gradient descent has no incentive to preserve anything the new loss does not measure.
- Replay or co-training: mix old or generic data into the fine-tuning set (VLAs are co-trained with web vision-language data to keep language grounding). The most reliable remedy when old data are available.
- Regularise towards the old model: L2 to the pretrained weights; EWC adds $\frac\lambda2\sum_iF_i(\theta_i-\theta_i^\star)^2$ with Fisher information $F_i$, so important parameters move less; distillation (a KL term to the old model's outputs, as in learning without forgetting).
- Parameter isolation: freeze the backbone and train adapters, LoRA or task heads; LoRA has been reported to forget less than full fine-tuning but also to learn less.
- Optimisation: a smaller learning rate, fewer steps, layer-wise learning-rate decay, early stopping on held-out old tasks.
- Weight interpolation between pretrained and fine-tuned weights (WiSE-FT-style) often recovers robustness.
Measure it: keep an evaluation suite for the old capabilities and report the trade-off, not only new-task accuracy.

*Practise: ar13, pt11*

</details>

## Generative models

### Q46. Derive the VAE's evidence lower bound. `[core]`

<details><summary>Answer</summary>

For any $q(z\mid x)$:

$$\log p(x) = \underbrace{\mathbb E_{q}[\log p(x\mid z)] - \mathrm{KL}\big(q(z\mid x)\Vert p(z)\big)}_{\text{ELBO}} + \mathrm{KL}\big(q(z\mid x)\Vert p(z\mid x)\big).$$

Since the last KL is non-negative, the ELBO is a lower bound, tight when $q$ equals the true posterior. (Alternatively, apply Jensen to $\log\mathbb E_q[p(x,z)/q(z\mid x)]$.)
Training: encoder outputs $\mu,\sigma$; sample $z = \mu + \sigma\odot\epsilon$ (reparameterisation) for the reconstruction term; the Gaussian KL is closed-form. The ELBO equals reconstruction ("accuracy") minus complexity, the same structure as the negative variational free energy.

*Practise: ar14*

</details>

### Q47. What is posterior collapse, and what is the role of $\beta$ in a $\beta$-VAE? `[deep]`

<details><summary>Answer</summary>

Posterior collapse: $q(z\mid x)\approx p(z)$ for all $x$, so the latent carries no information; it happens when a powerful decoder (e.g. autoregressive) can model $x$ alone and the KL term pushes the posterior to the prior.
Remedies: KL annealing (warm-up $\beta$ from 0), free bits (no penalty below a KL budget per dimension), weaker decoders, $\delta$-VAE-style constraints.
$\beta$-VAE multiplies the KL by $\beta$: $\beta > 1$ encourages factorised, more disentangled latents at the cost of reconstruction; $\beta < 1$ keeps more information. It is a rate–distortion trade-off.

</details>

### Q48. Describe DDPM: the forward process, the training objective and sampling. `[core]`

<details><summary>Answer</summary>

Forward process: add Gaussian noise over $T$ steps with $q(x_t\mid x_{t-1}) = \mathcal N(\sqrt{1-\beta_t}x_{t-1},\beta_tI)$, which has the closed form $q(x_t\mid x_0) = \mathcal N(\sqrt{\bar\alpha_t}x_0,(1-\bar\alpha_t)I)$ with $\bar\alpha_t = \prod_{s\le t}(1-\beta_s)$.
Training: sample $t$ and $\epsilon$, form $x_t = \sqrt{\bar\alpha_t}x_0 + \sqrt{1-\bar\alpha_t}\epsilon$, minimise $\Vert\epsilon - \epsilon_\theta(x_t,t)\Vert^2$ (a reweighted ELBO).
Sampling: from $x_T\sim\mathcal N(0,I)$, iterate $x_{t-1} = \frac{1}{\sqrt{\alpha_t}}\Big(x_t - \frac{\beta_t}{\sqrt{1-\bar\alpha_t}}\epsilon_\theta(x_t,t)\Big) + \sigma_tz$.
Deterministic samplers (DDIM) and higher-order ODE solvers need far fewer steps.

*Practise: ar15*

</details>

### Q49. How does diffusion relate to score matching? `[deep]`

<details><summary>Answer</summary>

Predicting the noise is equivalent to estimating the score of the noised data distribution: $\nabla_{x_t}\log q(x_t\mid x_0) = -\epsilon/\sqrt{1-\bar\alpha_t}$, so $s_\theta(x_t,t) = -\epsilon_\theta(x_t,t)/\sqrt{1-\bar\alpha_t}$.
Denoising score matching shows that regressing onto this conditional score recovers the marginal score $\nabla\log p_t(x)$ in expectation. In the continuous-time (SDE) view, sampling integrates a reverse SDE that uses the score; the probability-flow ODE with the same marginals gives deterministic sampling and exact likelihoods. Tweedie's formula links the optimal denoiser to the score: $\mathbb E[x_0\mid x_t] = \big(x_t + (1-\bar\alpha_t)\nabla\log p_t(x_t)\big)/\sqrt{\bar\alpha_t}$.

</details>

### Q50. What is classifier-free guidance? `[core]`

<details><summary>Answer</summary>

Train one model both conditionally and unconditionally (drop the condition to a null token with some probability), then at sampling time extrapolate from the unconditional towards the conditional prediction:
$\tilde\epsilon = \epsilon_\theta(x_t,\varnothing) + w\big(\epsilon_\theta(x_t,c) - \epsilon_\theta(x_t,\varnothing)\big)$, where $w = 1$ is plain conditional sampling and $w > 1$ amplifies the condition.
In score terms this samples approximately from $p(x)p(c\mid x)^w$, sharpening towards samples the implicit classifier finds typical of $c$: higher fidelity and prompt adherence, lower diversity, and oversaturation at large $w$. It costs two forward passes per step (batched). Conventions differ: some papers write the scale as $1 + w$.

</details>

### Q51. What are flow matching and rectified flow? `[deep]`

<details><summary>Answer</summary>

Learn a velocity field $v_\theta(x,t)$ whose ODE transports noise to data, by regressing onto the velocity of a simple interpolation path.
With linear interpolation $x_t = (1-t)x_0 + tx_1$ (noise $x_0$, data $x_1$), the conditional target is $x_1 - x_0$: minimise $\mathbb E\Vert v_\theta(x_t,t) - (x_1 - x_0)\Vert^2$; the minimiser is the marginal velocity field that generates the right marginal densities.
Advantages: simulation-free training, straighter paths (fewer sampling steps, further straightened by reflow), a unified view with diffusion (which corresponds to particular paths and weightings). Used for images and increasingly for robot action heads.

</details>

### Q52. Compare GANs, VAEs, normalising flows and diffusion models. `[core]`

<details><summary>Answer</summary>

- GANs: sharp samples and one-step generation; unstable adversarial training, mode collapse, no likelihood.
- VAEs: stable, fast, meaningful latent space, an ELBO; samples tend to be blurrier with Gaussian decoders.
- Flows: exact likelihood and invertibility; architecture constrained by tractable Jacobians.
- Diffusion/flow matching: excellent quality and mode coverage, stable regression training, flexible conditioning; slow iterative sampling (mitigated by distillation, consistency models, better solvers).
Latent diffusion combines them: an autoencoder compresses images, and diffusion runs in its latent space.

</details>

## Vision and multimodal

### Q53. How does a Vision Transformer process an image? `[core]`

<details><summary>Answer</summary>

Split the image into $P\times P$ patches, flatten and linearly embed each, add position embeddings, optionally prepend a [CLS] token, and run a standard transformer encoder; classify from [CLS] or the mean of patch tokens.
Token count is $HW/P^2$ (224×224 with $P = 16$ gives 196), so cost grows quadratically with resolution. Changing resolution at test time requires interpolating position embeddings.
ViTs have weak spatial priors, so they need large datasets, strong augmentation, distillation or self-supervised pretraining (DINO, MAE, I-JEPA) to beat CNNs at small scale.

*Practise: ar12*

</details>

### Q54. What inductive biases do CNNs have that ViTs lack, and when does that matter? `[core]`

<details><summary>Answer</summary>

CNNs build in locality, weight sharing and translation equivariance (with pooling giving approximate invariance) and a hierarchy of receptive fields; ViTs learn spatial relations from data and have global receptive fields from the first layer.
With little data, CNN biases generalise better; with large data or strong pretraining, ViTs match or exceed them and scale more smoothly. Hybrids add convolutional stems or local windows (Swin), and dense tasks (detection, segmentation) benefit from multi-scale features.
Robustness differs by model and training recipe, so claims such as "ViTs are more robust" must be checked for the specific shift.

</details>

### Q55. How is CLIP trained, and how does zero-shot classification work? `[core]`

<details><summary>Answer</summary>

Two encoders (image and text) are trained on image–caption pairs with a symmetric contrastive loss: in a batch of $N$ pairs, the $N\times N$ matrix of cosine similarities times a learned logit scale (inverse temperature) is trained with cross-entropy towards the diagonal, in both directions.
Zero-shot: embed prompts such as "a photo of a {class}" for each class and predict the class whose text embedding is most similar to the image embedding.
- Large batches supply many negatives, so training is usually distributed with gathered embeddings.
- Known weaknesses: compositionality and counting, a "modality gap" between image and text embeddings, sensitivity to prompt wording; the learned logit scale is large, so small perturbations of cosine similarity (e.g. from quantisation) can move probabilities noticeably.

*Practise: wm01, ds04*

</details>

### Q56. What is AdaLN-zero conditioning in diffusion transformers? `[deep]`

<details><summary>Answer</summary>

Each block's LayerNorm has no learned affine parameters; instead, an MLP on the conditioning vector (timestep and class/text embedding) regresses a shift, a scale and a gate for each sub-layer: $x\leftarrow x + g\odot F\big(\operatorname{LN}(x)\odot(1 + s) + b\big)$.
"Zero": the regression layer is initialised to output zeros, so every gate is zero and every block starts as the identity, which stabilises training. It is cheaper than cross-attention for global conditioning and is also used for action or timestep conditioning in world models and policies.

*Practise: ar16*

</details>

### Q57. How do vision-language models connect a vision encoder to an LLM? `[core]`

<details><summary>Answer</summary>

*Constructed practice question.*

A pretrained vision encoder (a ViT, often CLIP- or SigLIP-trained) turns the image into patch features; a connector maps them into the LLM's input space; the LLM attends to them alongside the text.
- Projection (LLaVA-style): a linear layer or small MLP maps each patch feature to a token embedding. Simple and strong, but the number of visual tokens equals the number of patches, so resolution drives context length and cost.
- Learned-query resampling (BLIP-2's Q-Former, Flamingo's Perceiver Resampler): a fixed set of learned queries cross-attends to the patch features and outputs a small, fixed number of visual tokens. Cheaper, but fine detail (text, small objects) can be lost.
- Cross-attention inside the LLM (Flamingo): new gated cross-attention layers are interleaved with frozen LLM layers; tanh gates initialised at zero make the model start as the unchanged LLM; visual features never occupy the context window.
- Token budget versus resolution: tile high-resolution images into crops plus a thumbnail, merge neighbouring patches (pooling or pixel shuffle), or use native-resolution encoders with 2-D position encodings.
- Training: typically align the connector first with encoder and LLM frozen (captioning data), then instruction-tune more of the model.
Reliability angle: visual hallucination, where the language prior overrides weak visual evidence.

</details>

### Q58. Build a network that outputs the sum of the digits in several MNIST images. How do you make it generalise to sums it has never seen? `[core]`

<details><summary>Answer</summary>

*Reported: Helsing AI-engineer take-home (candidate report on Glassdoor). The candidate reported a rejection despite a working solution, so explain the design choices, not only the code.*

Factor the problem: one shared digit classifier per image, then exact arithmetic on its output distributions, trained end to end from the sum label alone.
- Perception: the same CNN on every image (weight sharing) outputs $p_j(d)$ for $d\in\{0,\dots,9\}$.
- Arithmetic: the distribution of a sum of independent digits is the convolution of the per-image distributions, $p(S = s) = \sum_{d_1+d_2 = s}p_1(d_1)p_2(d_2)$, iterated for more images; train with $-\log p(S = s_{\text{true}})$. This is differentiable, needs no digit labels, and can output any sum, including ones absent from training.
- Contrast with the naive baseline: concatenate the images and classify the sum directly. A classifier cannot output a sum it never saw, and it must learn addition from examples, entangling perception with arithmetic; regressing the sum is ordinal but has the same entanglement.
- A variable number of images: a permutation-invariant set model (DeepSets-style sum of per-image embeddings) or the convolution chain.
- Learning signal: the sum constrains the digits only jointly, so training is slower than with digit labels; start with two images, then add more. Check digit accuracy against the MNIST labels as a diagnostic.
- Evaluation: held-out sums, held-out digit pairs, more images than seen in training, and calibration of $p(S)$.
This is the classic "MNIST addition" neuro-symbolic benchmark (DeepProbLog).

</details>
