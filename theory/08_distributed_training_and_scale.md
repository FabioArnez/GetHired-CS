# Distributed Training and Scale

Back-of-envelope arithmetic, collectives, data/sharded/model parallelism, precision and memory techniques, throughput, reliability, batch-size scaling, and the statistics-across-ranks trap that bites SSL and world-model training.
Research-engineer loops expect you to do the arithmetic aloud (bytes, FLOPs, seconds) and to know exactly which tensor is communicated when.

## Memory and compute arithmetic

### Q1. Why does mixed-precision Adam training need about 16 bytes per parameter? `[core]`

<details><summary>Answer</summary>

2 (bf16/fp16 weights) + 2 (bf16/fp16 gradients) + 4 (fp32 master weights) + 4 (Adam first moment) + 4 (Adam second moment) = 16 bytes per parameter, before activations, buffers and fragmentation.
Examples: 1B parameters need 16 GB; 7B need 112 GB, which does not fit on one 80 GB GPU without sharding. Inference in bf16 needs only 2 bytes per parameter (plus KV cache).
Variants: fp32 training without master copies needs 4 + 4 + 8 = 16 as well; 8-bit optimiser states save about 6 bytes per parameter; SGD with momentum needs fewer.

*Practise: ds01*

</details>

### Q2. What determines activation memory, and what reduces it? `[core]`

<details><summary>Answer</summary>

Activation memory scales with micro-batch size $\times$ sequence length $\times$ hidden size $\times$ number of layers (times a model-dependent constant for all the intermediate tensors saved for backward), plus a term quadratic in sequence length per head if attention probabilities are materialised.
It often exceeds parameter memory for long sequences or large batches. Reducers: activation checkpointing, fused attention (FlashAttention stores only per-row statistics), smaller micro-batches with gradient accumulation, sequence/context parallelism, and lower-precision activations.

</details>

### Q3. Estimate the training time of a 7B-parameter model on 1T tokens with 256 GPUs. `[core]`

<details><summary>Answer</summary>

Use $C\approx6ND$ and divide by the achieved throughput.
$C = 6\times7\times10^9\times10^{12} = 4.2\times10^{22}$ FLOPs. Assume a peak of $10^{15}$ bf16 FLOP/s per GPU and 40% MFU: $256\times0.4\times10^{15}\approx1.0\times10^{17}$ FLOP/s. Time $\approx4.2\times10^{22}/1.0\times10^{17}\approx4.1\times10^5$ s, about 4.7 days.
State assumptions explicitly (peak, MFU, whether attention FLOPs are included), then sanity-check memory: 112 GB of states for 7B means sharding (FSDP/ZeRO) across GPUs.

*Practise: ds01*

</details>

### Q4. What are MFU and HFU? `[core]`

<details><summary>Answer</summary>

Model FLOPs utilisation: achieved useful model FLOPs per second (from the $6N$-per-token formula, plus attention if you include it) divided by the hardware peak. Hardware FLOPs utilisation also counts recomputation from activation checkpointing, so HFU $\ge$ MFU.
MFU is the honest metric for comparing training setups because recomputation does not produce progress. Well-tuned large dense runs often report MFU in the 30–50% range; lower values point to communication, data loading, small kernels or pipeline bubbles.

</details>

### Q5. What is arithmetic intensity, and how does the roofline model tell you whether an operation is compute- or memory-bound? `[core]`

<details><summary>Answer</summary>

Arithmetic intensity is FLOPs per byte moved from memory. The roofline says achievable throughput is $\min(\text{peak FLOP/s},\ \text{intensity}\times\text{bandwidth})$; the ridge point is peak/bandwidth, e.g. $10^{15}/(3\times10^{12})\approx330$ FLOP/byte for an accelerator with those (assumed) figures.
- Large matmul, $4096^3$ in bf16: $2\cdot4096^3\approx1.4\times10^{11}$ FLOPs over $3\cdot4096^2\cdot2\approx10^8$ bytes, about 1,400 FLOP/byte: compute-bound.
- Matrix–vector product (batch-1 decoding): about 1 FLOP/byte: memory-bound.
- Elementwise ops (activation, normalisation, residual add): well below 1 FLOP/byte: memory-bound, hence kernel fusion.

</details>

### Q6. Where can hidden memory spikes come from in LLM training? `[deep]`

<details><summary>Answer</summary>

- Output logits: batch $\times$ sequence $\times$ vocabulary in fp32. For 16k tokens per micro-batch and a 128k vocabulary: $2^{14}\times2^{17}\times4$ bytes $= 8$ GiB, plus the same again for the gradient; fix with chunked or fused cross-entropy.
- Attention probabilities if not fused ($O(n^2)$ per head).
- Temporary buffers in collectives (all-gathered parameters in FSDP, communication buckets).
- Allocator fragmentation with variable-length batches; mitigate with expandable segments or padding to fixed shapes.
- Optimiser step temporaries and gradient clipping (norm computation), and checkpoint saving (copies to CPU).

</details>

## Collectives

### Q7. Define the main collectives and how they compose. `[core]`

<details><summary>Answer</summary>

- Broadcast: one rank's tensor to all. Reduce: combine to one rank.
- All-reduce: every rank ends with the reduction (sum or mean) of all ranks' tensors (DDP gradients).
- Reduce-scatter: reduce, then each rank keeps a different $1/p$ shard (ZeRO-2/3 gradients).
- All-gather: each rank contributes a shard; every rank ends with the concatenation (FSDP parameters, gathered embeddings for contrastive losses).
- All-to-all: each rank sends a distinct chunk to every other rank (MoE token dispatch, switching sequence and head sharding).
Identity: all-reduce = reduce-scatter followed by all-gather, which is how bandwidth-optimal all-reduce is implemented and why ZeRO costs no more communication than DDP at stages 1–2.

*Practise: ds02*

</details>

### Q8. What does a ring all-reduce cost, and why is it bandwidth-optimal? `[core]`

<details><summary>Answer</summary>

Each rank sends and receives $2\frac{p-1}{p}S$ bytes for a tensor of $S$ bytes: $(p-1)$ reduce-scatter steps and $(p-1)$ all-gather steps, each moving $S/p$.
Time $\approx2(p-1)\alpha + 2\frac{p-1}{p}\frac{S}{\beta}$ with latency $\alpha$ per step and bandwidth $\beta$. The bandwidth term is almost independent of $p$, which is why data parallelism scales; the latency term grows with $p$, so small tensors are bucketed and large clusters use tree or hierarchical algorithms.
All-gather and reduce-scatter each cost half of this: $\frac{p-1}{p}S$ per rank.

*Practise: ds02*

</details>

### Q9. How does network topology affect parallelism choices? `[deep]`

<details><summary>Answer</summary>

Within a node, GPUs are connected by a fast interconnect (e.g. NVLink/NVSwitch) with much higher bandwidth than the inter-node network (InfiniBand or Ethernet with RDMA).
Consequences: put the most communication-intensive parallelism (tensor parallelism, with collectives in every layer) within a node; place pipeline stages and data-parallel replicas across nodes; use hierarchical collectives (reduce within node, then across nodes); use hybrid sharding (shard within a node, replicate across nodes) to keep FSDP's all-gathers on the fast links. Check that the collective library actually uses the topology (rail-aligned networking, correct environment settings).

</details>

### Q10. Why does adding GPUs not give linear speed-up? `[core]`

<details><summary>Answer</summary>

Communication and synchronisation overheads grow, and fixed serial parts do not shrink (Amdahl's law: with serial fraction $s$, speed-up is at most $1/(s + (1-s)/p)$).
- Strong scaling (fixed global batch): per-GPU work shrinks, so communication and kernel-launch overhead dominate.
- Weak scaling (fixed per-GPU batch, growing global batch): efficiency stays higher, but past the critical batch size more samples per step no longer reduce the number of steps proportionally.
- Stragglers: synchronous training runs at the speed of the slowest rank.
Measure scaling efficiency (throughput per GPU versus a single node) as you scale up.

</details>

## Data parallelism

### Q11. Walk through what DDP does in one training step. `[core]`

<details><summary>Answer</summary>

Each rank holds a full model replica (identical at start, via a broadcast from rank 0) and processes a different shard of the data. During backward, gradients are grouped into buckets and all-reduced (averaged) as soon as each bucket is ready, overlapping communication with the rest of the backward pass. After backward, every rank has identical averaged gradients and applies the same optimiser step, so replicas stay in sync without communicating weights.
Requirements: a distributed sampler giving disjoint shards, identical model construction, and care with anything computed from per-rank batch statistics (BatchNorm, contrastive negatives, distribution regularisers).

*Practise: ds03*

</details>

### Q12. How does gradient accumulation interact with DDP? `[core]`

<details><summary>Answer</summary>

Accumulate gradients over $k$ micro-batches before one optimiser step, giving an effective batch $k\times$ micro-batch $\times$ world size.
- Scale each micro-batch loss by $1/k$ (or divide the accumulated gradient) so the step matches a large-batch mean.
- With DDP, skip the all-reduce on the first $k-1$ micro-batches (`no_sync`) and synchronise only on the last; otherwise you pay $k\times$ communication.
- Not exactly equivalent to a large batch for anything that depends on batch statistics: BatchNorm sees micro-batches; in-batch negatives and SIGReg's empirical distribution are per micro-batch unless you cache embeddings.
- With token-level losses and variable lengths, normalise by the total number of tokens across micro-batches and ranks, not per micro-batch.

</details>

### Q13. How does DDP overlap communication with computation, and what can break the overlap? `[deep]`

<details><summary>Answer</summary>

Parameters are assigned to buckets (tens of MB by default) in roughly reverse order of use, because gradients become ready from the last layer backwards; each bucket's all-reduce is launched asynchronously as soon as all its gradients are ready, while backward continues on earlier layers.
What breaks it: parameters that receive no gradient in some steps (DDP waits for them unless configured to search for unused parameters, which costs a graph traversal); dynamic control flow changing the order; very small buckets (latency-bound) or very large ones (late start); synchronisation points such as `.item()` or printing losses every step; extra collectives inserted in the loss (they serialise with DDP's buckets unless placed carefully).

</details>

### Q14. Which random streams should be identical across ranks and which should differ? `[core]`

<details><summary>Answer</summary>

- Identical: model initialisation (or broadcast from rank 0), any randomness that defines a shared statistic, e.g. SIGReg's random projection directions, random masks that must match a global target, and the data-shuffling seed (so the distributed sampler can partition the same permutation).
- Different per rank: data augmentation, dropout masks, noise injection, and per-sample masking, otherwise ranks produce correlated samples and the effective batch is smaller than it looks.
- Resumption: save and restore every rank's RNG states (Python, NumPy, torch CPU and CUDA) and the sampler position.
A common bug is seeding every rank identically, so all ranks draw the same augmentations for their different data shards, or the same dropout masks.

*Practise: ds05*

</details>

### Q15. How should data loading be sharded across ranks and workers? `[core]`

<details><summary>Answer</summary>

Every sample should be seen once per epoch by exactly one rank, in a fresh order each epoch.
- Map-style datasets: a distributed sampler partitions a shared permutation by rank; call its epoch setter each epoch, otherwise every epoch repeats the same order.
- Iterable/streaming datasets: shard by (rank, worker) pair, e.g. assign shard files round-robin, and use a shuffle buffer.
- Uneven data: padding duplicates samples (fine for training, wrong for evaluation), or dropping the remainder.
- Resumption: record the epoch and the number of samples consumed so the loader can skip ahead deterministically.

</details>

## Sharded data parallelism

### Q16. What do ZeRO stages 1, 2 and 3 shard, and what does each cost? `[core]`

<details><summary>Answer</summary>

With $\Psi$ parameters, $N$ ranks, and 16 bytes per parameter split into 2 (weights), 2 (gradients) and 12 (fp32 master weights and Adam states):
- Stage 1, shard optimiser states: $2\Psi + 2\Psi + 12\Psi/N$ bytes per rank.
- Stage 2, also shard gradients (reduce-scatter instead of all-reduce): $2\Psi + 14\Psi/N$.
- Stage 3, also shard parameters (all-gather each layer's weights just before its forward and again before its backward, then free them): $16\Psi/N$.
Communication: stages 1–2 move the same volume as DDP (reduce-scatter plus all-gather of updated weights); stage 3 moves about 1.5$\times$ DDP (an all-gather in forward, another in backward, and a reduce-scatter of gradients), mostly hidden by prefetching.

</details>

### Q17. How does PyTorch FSDP work in practice? `[core]`

<details><summary>Answer</summary>

It implements ZeRO-3-style sharding: the model is wrapped into units (typically one per transformer block); each unit's parameters are sharded across ranks.
- Forward: all-gather the unit's full parameters, compute, free the gathered copy (reshard); prefetch the next unit's all-gather to overlap communication.
- Backward: all-gather again, compute gradients, reduce-scatter them so each rank keeps its gradient shard; the optimiser updates only the local shard.
- Options: mixed-precision policies for parameters, reductions and buffers; hybrid sharding (shard within a node, replicate across nodes); CPU offload; activation checkpointing per unit. Newer versions shard per parameter on distributed tensors, which composes with tensor parallelism.
- Pitfalls: wrapping granularity (too coarse wastes memory, too fine adds latency), sharded checkpoint formats, and operations that need full parameters outside forward (e.g. EMA or gradient-norm computation must work on shards).

</details>

### Q18. How do you choose between DDP, FSDP/ZeRO and model parallelism? `[core]`

<details><summary>Answer</summary>

Use the simplest strategy that fits in memory at good utilisation.
- Model, gradients and optimiser fit on one GPU with a reasonable micro-batch: DDP.
- Parameters fit but optimiser states do not, or you need a larger micro-batch: ZeRO-1/2 or FSDP with gradient and optimiser sharding.
- Model states do not fit: FSDP/ZeRO-3, with activation checkpointing.
- Single layers too large, or FSDP communication too slow at scale: add tensor parallelism within a node; pipeline parallelism across nodes for very deep models.
- Very long sequences: context/sequence parallelism. Mixture-of-experts: expert parallelism.
A 1B-parameter video world model is typically DDP or FSDP plus activation checkpointing; the harder problems are data loading and per-rank statistics.

</details>

## Model parallelism

### Q19. How does Megatron-style tensor parallelism split a transformer layer? `[core]`

<details><summary>Answer</summary>

Split the weight matrices so that each GPU computes part of every layer, arranged to need one collective per sub-block.
- MLP: the first linear layer is column-parallel (each rank holds a slice of the output features, so the elementwise activation stays local); the second is row-parallel (each rank holds the matching slice of input features and produces a partial sum); one all-reduce combines the partial outputs.
- Attention: heads are split across ranks (column-parallel Q, K, V projections), and the output projection is row-parallel with one all-reduce.
- So each layer needs two all-reduces in forward and two in backward, on activations of size batch $\times$ sequence $\times$ hidden, every layer: keep TP within a node with fast interconnect.
- Degree is limited by the number of heads and by efficiency of small matmuls.

</details>

### Q20. What is the pipeline bubble, and how do schedules reduce it? `[core]`

<details><summary>Answer</summary>

With $p$ stages and $m$ micro-batches per step, stages sit idle while the pipeline fills and drains. In a GPipe-style schedule the idle fraction of total time is $\frac{p-1}{m+p-1}$ (equivalently, bubble time is $\frac{p-1}{m}$ of the ideal compute time).
- More micro-batches shrink the bubble but increase activation memory in GPipe (all forwards before backwards).
- 1F1B (one forward, one backward, interleaved) bounds in-flight micro-batches to about $p$, cutting activation memory with the same bubble.
- Interleaved (virtual) stages assign several non-contiguous layer chunks per GPU, reducing the bubble at the cost of more communication; zero-bubble schedules split the backward into input-gradient and weight-gradient parts to fill idle slots.
- Load-balance stages (embedding and output layers are uneven).

</details>

### Q21. What are sequence parallelism and context parallelism? `[deep]`

<details><summary>Answer</summary>

- Sequence parallelism (with TP): the operations outside the tensor-parallel matmuls (LayerNorm, dropout, residual) are sharded along the sequence dimension instead of being replicated; the TP all-reduce becomes a reduce-scatter plus all-gather at the region boundaries, same volume, less activation memory.
- Context parallelism / ring attention: shard the sequence across devices for the whole model; for attention, pass key/value blocks around a ring while each device accumulates its queries' outputs with an online softmax, overlapping communication with computation.
- All-to-all variants (Ulysses-style): switch from sequence sharding to head sharding with an all-to-all before attention and back after; limited by the number of heads.
These make very long contexts (long videos, long documents) trainable when activations for one sequence exceed a GPU.

</details>

### Q22. What is expert parallelism, and what makes it hard? `[core]`

<details><summary>Answer</summary>

Experts of an MoE layer are placed on different devices; each token is sent to the devices holding its selected experts with an all-to-all (dispatch), processed, and returned with another all-to-all (combine).
Hard parts: all-to-all is latency- and bandwidth-heavy, especially across nodes; load imbalance makes some devices stragglers; capacity limits cause dropped tokens; the router's decisions depend on the batch, so behaviour differs between training and inference batching. Non-expert parameters are typically handled with data or tensor parallelism alongside.

*Practise: ar11*

</details>

### Q23. How are data, tensor, pipeline and context parallelism combined? `[deep]`

<details><summary>Answer</summary>

Arrange GPUs in a multi-dimensional device mesh with one axis per parallelism type, mapped to the network hierarchy: tensor (and often context/expert) parallelism on the innermost axis within a node, pipeline across nodes, and (sharded) data parallelism outermost.
The total GPU count is the product of degrees. Choose degrees by memory first (what must be split to fit), then communication (keep high-volume collectives on fast links), then efficiency (TP too high makes matmuls small; PP too high needs many micro-batches; DP too high pushes the global batch past the critical batch size). Validate with small-scale profiling before launching.

</details>

## Precision and memory techniques

### Q24. What changes about mixed precision in a distributed setting? `[core]`

<details><summary>Answer</summary>

- Reduction precision: all-reducing gradients in bf16 loses precision in large sums; reduce in fp32 (or bf16 with care) and keep master weights and optimiser states in fp32 (sharded).
- fp16 loss scaling must be synchronised: every rank must agree on skipping a step when any rank sees inf/NaN (all-reduce an overflow flag).
- Gradient clipping needs the global norm: all-reduce the squared norms of local shards (and account for replicated parameters under TP).
- Numerically sensitive regularisers should run in fp32: e.g. SIGReg's $\cos(tx)$ and $\sin(tx)$ on bf16 projections lose accuracy for large arguments.

</details>

### Q25. How does FP8 training work? `[deep]`

<details><summary>Answer</summary>

Matmul inputs are cast to 8-bit floats with per-tensor (or finer, block-wise) scaling factors, while accumulation, master weights, and most non-matmul operations stay in higher precision.
- Two formats: E4M3 (more mantissa, less range), typically for weights and activations; E5M2 (more range), typically for gradients.
- Scaling: choose each tensor's scale from its absolute maximum, either from the current tensor or from a history of recent maxima (delayed scaling); block-wise scaling handles outliers better.
- Risks: overflow or underflow from outliers, divergence late in training; monitor carefully and keep sensitive layers (embeddings, output head, normalisation) in higher precision.

</details>

### Q26. How does activation checkpointing trade compute for memory? `[core]`

<details><summary>Answer</summary>

Store only some activations (e.g. each block's input) during forward and recompute the rest during backward.
- Full checkpointing of every block costs about one extra forward pass, i.e. roughly 33% more compute ($8ND$ instead of $6ND$).
- With $L$ layers and checkpoints every $\sqrt L$ layers, activation memory drops from $O(L)$ to $O(\sqrt L)$.
- Selective checkpointing recomputes only cheap-to-compute but memory-heavy parts (e.g. attention internals), recovering most of the memory for little compute.
- Recomputed operations must be deterministic (e.g. dropout masks replayed with the same RNG state, which frameworks handle).

</details>

### Q27. What other techniques reduce memory when sharding is not enough? `[deep]`

<details><summary>Answer</summary>

- Offloading optimiser states (and possibly parameters) to CPU or NVMe, with the optimiser step on CPU; trades PCIe bandwidth for memory.
- 8-bit or factored optimiser states (blockwise-quantised Adam moments, Adafactor-style factorisation).
- Fused kernels: fused cross-entropy on chunks of the vocabulary, fused normalisation and activation, fused attention.
- Micro-batch reduction with gradient accumulation.
- Parameter-efficient fine-tuning (LoRA) when full training is not needed.

</details>

## Throughput and data pipelines

### Q28. GPU utilisation is low. How do you diagnose it? `[core]`

<details><summary>Answer</summary>

Profile first, then fix the dominant cause.
- Timeline profile (framework profiler or Nsight Systems): look for GPU idle gaps between steps (input pipeline), many tiny kernels (CPU/launch overhead), exposed communication (not overlapped), and synchronisation points.
- Data loading: measure step time with synthetic data; if it jumps, the loader is the bottleneck. Add workers, pinned memory, prefetching; move decoding and augmentation to the GPU; pre-process offline.
- CPU overhead: larger batches, compiled graphs or CUDA graphs, fused kernels.
- Host-device syncs: `.item()`, `.cpu()`, printing, data-dependent shapes; log asynchronously every $n$ steps.
- Communication: bucket sizes, overlap, topology, and whether parallelism degrees fit the network.

</details>

### Q29. Video decoding is the bottleneck in training a video world model. What do you do? `[core]`

<details><summary>Answer</summary>

Decode less, decode faster, and move data efficiently.
- Pre-process offline: re-encode to the training resolution and frame rate, cut into clips, store in large sharded archives (tar-based shards or similar) for sequential reads from object storage.
- Decode only what you need: seek to keyframes and sample clips near them; use short GOPs or intra-frame codecs for random access; or store pre-extracted frames (JPEG) or pre-computed latents when storage allows.
- Hardware decoding on the GPU (NVDEC-based loaders) to offload CPUs; balance the number of CPU workers per GPU.
- Keep a shuffle buffer across shards; overlap I/O with compute; cache hot data on local NVMe.
- Measure throughput in clips per second per GPU against the model's consumption rate, and size the pipeline to exceed it with margin.

</details>

### Q30. What causes stragglers in synchronous training, and how do you mitigate them? `[deep]`

<details><summary>Answer</summary>

Every collective waits for the slowest rank, so any per-rank slowdown stalls all ranks.
Causes: variable-length sequences or clips (uneven compute per batch), MoE load imbalance, slow or faulty nodes (thermal throttling, degraded links), data-loading hiccups, garbage collection or logging on one rank.
Mitigations: sequence packing or length bucketing so every rank has similar token counts; per-rank step-time monitoring to detect and evict bad nodes; asynchronous checkpoint writes; disabling automatic garbage collection and collecting at fixed steps; balanced MoE routing.

</details>

## Reliability and reproducibility

### Q31. What must a checkpoint contain to resume training exactly? `[core]`

<details><summary>Answer</summary>

Model weights (and EMA/teacher weights), optimiser states, learning-rate scheduler state, gradient scaler state (fp16), global step and epoch, data loader or sampler position, and RNG states for every rank (Python, NumPy, torch CPU and CUDA).
- At scale, save sharded checkpoints in parallel (each rank writes its shard) and asynchronously (copy to CPU, write in the background) to limit stalls.
- Use a format that can be resharded when resuming on a different number of GPUs.
- Test resumption: training from a restored checkpoint should reproduce the loss curve (bitwise if the setup is deterministic).
- Keep the last few checkpoints plus periodic long-term ones, and write atomically (temporary file, then rename) so a crash mid-write does not corrupt the latest one.

</details>

### Q32. How often should you checkpoint? `[deep]`

<details><summary>Answer</summary>

Balance the time spent writing checkpoints against the expected work lost on failure. Young's approximation gives the optimal interval $\tau\approx\sqrt{2CM}$, where $C$ is the time to write a checkpoint and $M$ the mean time between failures (Daly refines it).
The job's MTBF falls roughly inversely with the number of nodes, so large jobs need frequent, fast (asynchronous, sharded) checkpoints and automatic restart. Example: $C = 1$ minute and $M = 8$ hours gives $\tau\approx\sqrt{2\times1\times480}\approx31$ minutes.

</details>

### Q33. What makes distributed training non-deterministic, and how far can you get to reproducibility? `[core]`

<details><summary>Answer</summary>

Sources: floating-point addition is not associative, so different reduction orders (atomic-add kernels, different world sizes, different collective algorithms) change results; auto-tuned kernel selection; nondeterministic backward kernels for some operations (scatter/index-add, some convolutions and interpolations); data order; RNG streams.
Controls: fix seeds per rank, disable kernel auto-tuning, enable deterministic algorithms (with the required workspace setting for cuBLAS), fix the data order, keep the same world size and topology.
Bitwise reproducibility across different GPU counts is generally unattainable; aim for statistical reproducibility (multiple seeds, confidence intervals) and bitwise reproducibility only for debugging on a fixed configuration.

</details>

### Q34. A large run shows loss spikes or diverges. What are the causes and remedies? `[deep]`

<details><summary>Answer</summary>

Causes: learning rate too high for the current phase; bad or duplicated data batches; attention-logit growth (softmax saturation); output-logit drift; interactions between Adam's second-moment estimate and rare large gradients (a small $\beta_2$ adapts faster; $\epsilon$ too small amplifies noise); low-precision overflow.
Remedies: roll back to a checkpoint before the spike and skip the offending data; lower the learning rate or lengthen warm-up; gradient clipping; QK-normalisation; an auxiliary z-loss on the softmax normaliser; adjust $\beta_2$ and $\epsilon$; keep sensitive operations in fp32. Log per-layer gradient and activation norms and update-to-weight ratios to see which component blows up first.

</details>

## Batch size and learning rate

### Q35. How should the learning rate change when you scale the batch size? `[core]`

<details><summary>Answer</summary>

For SGD, the linear scaling rule (multiply the learning rate by $k$ when the batch grows by $k$) works up to a limit, with warm-up to avoid early instability. For Adam-type optimisers, square-root scaling is a common heuristic, supported by stochastic-differential-equation analyses of adaptive methods.
Beyond the critical batch size, larger batches stop reducing the number of steps proportionally, and returns vanish. Layer-wise adaptive methods (LARS for SGD, LAMB for Adam) scale each layer's update by the ratio of weight norm to update norm to push usable batch sizes higher. Always re-tune warm-up and weight decay when changing the batch size significantly, and retune rather than trust a rule at the extremes.

</details>

### Q36. What is the gradient noise scale, and how does it relate to the critical batch size? `[deep]`

<details><summary>Answer</summary>

The simple noise scale is $B_{\text{noise}} = \operatorname{tr}(\Sigma)/\Vert G\Vert^2$, where $G$ is the true gradient and $\Sigma$ the per-example gradient covariance: the batch size at which gradient noise is comparable to the signal.
Below it, doubling the batch nearly halves the number of steps (perfect data-parallel scaling); above it, larger batches mostly waste compute. It can be estimated during training from gradient norms at two batch sizes, and it typically grows as the loss decreases, which motivates increasing the batch size during training.

</details>

## Batch statistics across ranks

### Q37. What is the per-rank statistic versus sufficient statistic trap? `[core]`

<details><summary>Answer</summary>

Any loss that is a nonlinear function of batch-level statistics changes meaning under data parallelism: computing it per rank and averaging gives a loss over $n_{\text{local}}$ samples, not over the global batch.
Affected: BatchNorm statistics, in-batch negatives (InfoNCE), VICReg variance and covariance, Barlow Twins cross-correlation, DINO centring, SIGReg's empirical characteristic function, and evaluation metrics such as AUROC.
Fix: all-reduce the sufficient statistics (counts, sums, sums of squares or outer products, sums of $\cos$ and $\sin$), then evaluate the nonlinear function once; or all-gather the embeddings. Make sure the collective is autograd-aware if gradients must flow through it, and remember DDP averages gradients across ranks, which must be consistent with how the loss is normalised.

*Practise: ds05, ds06, ds04*

</details>

### Q38. How does SyncBN work, and when do you need it? `[core]`

<details><summary>Answer</summary>

Forward: each rank computes local $\sum x$, $\sum x^2$ and the count per channel; an all-reduce gives global mean and variance; every rank normalises with them. Backward: the input gradient needs the global $\sum g$ and $\sum g\hat x$, so a second all-reduce is required.
Needed when per-GPU batches are small (detection, segmentation, video, large models), because BN statistics from a few samples are noisy and train/eval mismatch grows. Cost: a synchronisation point per BN layer. Alternatives: GroupNorm or LayerNorm, which are batch-independent.

*Practise: ds06, np14*

</details>

### Q39. Why is averaging per-rank SIGReg losses different from computing SIGReg on the global batch? `[deep]`

<details><summary>Answer</summary>

The Epps–Pulley statistic is quadratic in the empirical characteristic function, so the mean of per-rank statistics is not the statistic of the pooled sample.
For a sample of size $n$, $\mathbb E\big\lvert\hat\varphi_n(t) - \varphi_0(t)\big\rvert^2 = \lvert\varphi(t) - \varphi_0(t)\rvert^2 + \frac{1 - \lvert\varphi(t)\rvert^2}{n}$. Both versions target the same population optimum, but the per-rank version has a noise floor $p$ times larger (it uses $n_{\text{local}} = n/p$), so the regulariser is noisier, has less power to detect deviations (especially in the tails), and its gradient is a different estimator.
Correct approach: share the random directions across ranks, all-reduce the sums of $\cos(tu^\top z)$ and $\sin(tu^\top z)$ and the counts, form the global $\hat\varphi$, compute the statistic once, in fp32, with an autograd-aware all-reduce so each rank's embeddings receive their share of the gradient.

*Practise: ds05, wm03*

</details>

### Q40. How do you implement large-batch contrastive learning with negatives gathered across GPUs, and get the gradients right? `[core]`

<details><summary>Answer</summary>

All-gather the embeddings so each rank can score its queries against all $N_{\text{global}}$ keys; the positive for local query $i$ sits at index $\text{rank}\times n_{\text{local}} + i$ in the gathered matrix.
Gradient correctness: the plain all-gather does not propagate gradients to other ranks' embeddings. Two correct patterns:
- Local rows, global columns, with an autograd-aware gather (whose backward reduce-scatters or all-reduces the gradient and returns each rank's slice), so every embedding receives gradients from its role as a negative on other ranks.
- Or compute the full global similarity matrix on every rank, replacing the local slice of the gathered tensor with the local tensor that requires gradients; each rank then captures all gradient contributions to its own embeddings, at the cost of redundant $O(N_{\text{global}}^2)$ compute.
Also: normalise the loss consistently with DDP's gradient averaging, compute logits in fp32, and watch memory for the $N\times N$ logit matrix.

*Practise: ds04, wm01*

</details>

### Q41. How can BatchNorm leak information in contrastive or momentum-encoder training? `[deep]`

<details><summary>Answer</summary>

If the query and its positive key are normalised with statistics from the same small per-GPU batch, the model can exploit batch statistics to identify the positive ("cheating" through BN) instead of learning good features, which shows up as a suspiciously easy pretext task and poor transfer.
MoCo addressed this by shuffling samples across GPUs before the key encoder's BN (so query and key batches have different statistics) and un-shuffling afterwards. Alternatives: SyncBN across the global batch, or normalisation layers without batch dependence (LayerNorm, GroupNorm), which is standard in ViT-based SSL.

</details>

### Q42. What goes wrong with metrics in distributed evaluation? `[core]`

<details><summary>Answer</summary>

- The distributed sampler pads the dataset (by repeating samples) to split it evenly, so naive per-rank metrics double-count some samples; gather predictions with sample indices and deduplicate, or use an unpadded sampler with uneven shards.
- Non-decomposable metrics (AUROC, AUPR, mAP, median errors) must be computed on gathered predictions, not averaged across ranks.
- Decomposable metrics can use sufficient statistics: accuracy (correct count, total), NLL (sum, count), binned ECE (per-bin counts, confidence sums and correct counts).
- Ensure the model is in eval mode on every rank and BN running statistics are consistent across ranks.

</details>

### Q43. How do EMA teachers and other auxiliary weight copies behave in distributed training? `[core]`

<details><summary>Answer</summary>

Under DDP all replicas have identical weights after each step, so each rank can update its own EMA copy locally and they stay identical with no communication (as long as updates are applied at the same steps).
Under FSDP/ZeRO-3, keep the EMA sharded the same way as the parameters and update it shard-by-shard; gathering full weights just for the EMA wastes memory. Save the EMA in checkpoints and restore it on resumption; evaluate with the EMA weights when that is the deployed model.

*Practise: wm04*

</details>
