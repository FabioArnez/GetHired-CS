# 09 · Distributed & scale

This track trains the answer to "now scale it". In a research-scientist or research-engineer loop, that question
usually follows a modelling exercise: *take your run from 1 to 64 GPUs; make SIGReg correct under DDP; gather
negatives across ranks with correct gradients; what is the memory budget?*

You cannot rent 64 GPUs to practise, but the correctness questions do not need them. The tests here start 2 or 3 CPU
processes with a real `torch.distributed` process group (gloo backend, via `gymlib.distributed.run_distributed`).
The collectives are the ones you would call on NCCL. A test passes when your multi-process result equals a
single-process run on the concatenated global batch: the same loss values, parameters and gradients to 1e-5. This is
also the check to run on a real cluster before trusting a scaled-up job.

```bash
python gym.py start ds05     # read the problem
python gym.py test ds05      # spawns 2 processes, ~2 s
```

## Exercises

| ID | Exercise | Time | What it drills |
|---|---|---|---|
| ds01 | Memory and Compute Arithmetic | medium · 25 min | Parameter counts, 16 bytes/param, 6ND, GPU-days at a given MFU, KV cache, max micro-batch |
| ds02 | Collectives 101 | medium · 25 min | `all_reduce`, `all_gather`, `broadcast`, exact means over uneven shards |
| ds03 | Data Parallelism by Hand | medium · 30 min | DDP from scratch: broadcast, bucketed gradient averaging, why averaging and not summing |
| ds04 | Differentiable all_gather and Distributed InfoNCE | hard · 40 min | A custom `autograd.Function` around a collective; global negatives; the loss-scale convention |
| ds05 | DDP-Correct SIGReg | hard · 40 min | Reduce characteristic-function sums, share projections, global N, gradient scale under DDP |
| ds06 | SyncBatchNorm Statistics | medium · 30 min | Sum / sum of squares / count, uneven shards, float64 accumulation, unbiased running variance |
| ds07 | Ring All-Reduce by Hand | medium · 30 min | Reduce-scatter + all-gather, message counts, why ring is bandwidth-optimal, the FSDP connection |

Suggested order: ds01 → ds02 → ds03 → ds04 → ds05 → ds06. For the world-model sprint of [PLAN.md](../../PLAN.md), do ds01, ds02, ds04 and ds05 on one
day, then redo ds05 from a fresh stub in a mock.

---

## The scale answer

### Data parallelism (DDP)

Every GPU holds a full replica of the model and a different shard of the batch. After backward, gradients are
averaged across GPUs with an all-reduce, so every replica applies the same update and the replicas stay identical.
They start identical because DDP broadcasts rank 0's parameters and buffers at construction. With equal shard sizes,
the averaged gradient equals the full-batch gradient: data parallelism changes the speed, not the maths (ds03).

What makes DDP fast: gradients are grouped into buckets (about 25 MB, in reverse order of use). An autograd hook
launches a bucket's all-reduce as soon as its last gradient is ready, so communication overlaps the rest of backward.
In practice:

- `DDP(model, device_ids=[local_rank])` after `init_process_group("nccl")`, one process per GPU, launched by `torchrun`
  or `srun`.
- `find_unused_parameters=True` if some parameters get no gradient in a step. Otherwise the reducer waits forever for
  their bucket.
- `broadcast_buffers=True` (the default) overwrites every rank's buffers with rank 0's before each forward.
- `model.no_sync()` for gradient accumulation (see below).

DDP stores 16 bytes per parameter on every GPU, so it works only while the model, its gradients and the optimiser
state fit on one GPU.

### ZeRO stages and FSDP / FSDP2

ZeRO removes the redundancy of storing the same training state W times. Per-GPU bytes per parameter for AdamW in mixed
precision (2 weights + 2 gradients + 12 optimiser):

| Scheme | What is sharded | Bytes/param per GPU | 7B model on 8 GPUs | Communication vs DDP |
|---|---|---|---|---|
| DDP | nothing | 16 | 112 GB | 1× (all-reduce) |
| ZeRO-1 | optimiser state | 4 + 12/W | 38.5 GB | 1× (reduce-scatter + all-gather) |
| ZeRO-2 | + gradients | 2 + 14/W | 26.3 GB | 1× |
| ZeRO-3 / FSDP | + parameters | 16/W | 14 GB | ~1.5× (parameters all-gathered in forward and again in backward) |

All-reduce = reduce-scatter + all-gather. ZeRO-1/2 split them: each rank reduce-scatters the gradients, updates only
its shard of the optimiser state, then all-gathers the updated parameters. This costs the same bandwidth as DDP.

FSDP is PyTorch's ZeRO-3. FSDP2 (`fully_shard`) shards each parameter along dim 0 as a DTensor. Wrap each transformer
block, then the root:

```python
from torch.distributed.fsdp import fully_shard, MixedPrecisionPolicy

mp = MixedPrecisionPolicy(param_dtype=torch.bfloat16, reduce_dtype=torch.float32)
for block in model.blocks:
    fully_shard(block, mp_policy=mp)   # one all-gather / reduce-scatter unit per block
fully_shard(model, mp_policy=mp)
```

Before a block's forward, its parameters are all-gathered. They are freed after the forward, gathered again for
backward, and the gradients are reduce-scattered. The next block's all-gather is prefetched so that communication
overlaps compute. The unit of wrapping sets the peak memory: one full block at a time on top of the shards. HSDP shards
within a node and replicates across nodes, which trades memory for cheaper inter-node traffic.

### Tensor, pipeline, sequence and expert parallelism

**Tensor parallelism (TP, Megatron).** Split individual matmuls across GPUs. In the MLP, the first linear layer is
split by columns (each GPU holds part of d_ff, and the activation is applied locally). The second is split by rows,
and one all-reduce sums the partial outputs. Attention is split by heads the same way. The cost is two all-reduces of
the activations per layer in forward and two in backward, on the critical path (no overlap). So TP stays inside a
node on NVLink, usually at degree ≤ 8. It divides weights, gradients, optimiser state *and* most activations.

**Pipeline parallelism (PP).** Split the layers into p stages on different GPUs and feed m micro-batches through
them. Stages exchange only activations point to point, so PP tolerates slow inter-node links. The price is the
bubble: an idle fraction (p − 1)/(m + p − 1) for GPipe and 1F1B. 1F1B keeps at most p micro-batches of activations in
flight. Interleaved schedules (v virtual stages per GPU) shrink the bubble by v, and zero-bubble schedules split the
backward pass to fill it.

**Sequence and context parallelism (SP/CP).** Megatron-SP shards the LayerNorm and dropout regions between the TP
regions along the sequence. The all-reduce becomes a reduce-scatter plus an all-gather, at the same cost, and those
activations are divided by the TP degree. For long contexts, context parallelism shards the sequence itself. Ring
attention keeps each GPU's query block and passes key/value blocks around a ring, accumulating attention with an
online softmax. DeepSpeed-Ulysses uses an all-to-all to switch from sequence-sharded to head-sharded for attention,
then back.

**Expert parallelism (EP).** In a mixture-of-experts layer, the experts live on different GPUs. A router picks the
top-k experts per token. An all-to-all dispatches tokens to the experts' owners, and another all-to-all brings the
outputs back (the same happens again in backward). This needs a capacity factor (tokens over capacity are dropped or
rerouted) and load balancing (an auxiliary loss or a router bias), or one hot expert stalls the step.

Large runs combine them. The Llama 3 405B run used TP 8 inside a node, PP across nodes, data parallelism (FSDP-style)
over the rest, and CP for the long-context stage.

### Mixed precision

| Format | Exponent / mantissa bits | Range | Needs loss scaling |
|---|---|---|---|
| fp32 | 8 / 23 | ~1e±38 | no |
| bf16 | 8 / 7 | same as fp32 | no |
| fp16 | 5 / 10 | max 65504, normal min 6e-5 | yes |

- **fp16**: small gradients underflow to zero. Dynamic loss scaling (`torch.amp.GradScaler`) multiplies the loss by
  S (e.g. 2^16), unscales the gradients before clipping and the optimiser step, and skips the step and halves S when
  it finds inf/NaN. It grows S again after N clean steps.
- **bf16**: has fp32's range, so no scaling is needed, but only ~3 significant digits. An update of 1e-5 relative to a
  weight is below bf16's resolution (2^-8 ≈ 0.4%) and would be lost. That is why the optimiser keeps fp32 master
  weights (the 4 + 4 + 4 bytes).
- **autocast**: runs matmuls in bf16 and keeps reductions (softmax, norms, losses and, in SIGReg, the cos/sin sums)
  in fp32. FSDP's `reduce_dtype=torch.float32` does the same for gradient reduction.
- **fp8** (H100 and later): training uses per-tensor or per-block scaling factors (Transformer Engine, DeepSeek-V3).

### Activation checkpointing

Keep only each block's input and recompute the block's internals during backward
(`torch.utils.checkpoint.checkpoint(block, x, use_reentrant=False)`). Activation memory drops from L × (a full layer's
activations) to L × (one input) + one layer's activations. The compute cost is one extra forward, roughly 8ND hardware
FLOPs instead of 6ND (MFU counts 6ND, HFU counts 8ND). Selective checkpointing recomputes only what is cheap to
recompute and expensive to store, such as the attention softmax and dropout masks.

### Gradient accumulation

Run k micro-batches, divide each loss by k, then take one optimiser step. The global batch is micro × k × W. Under
DDP, wrap the first k − 1 backward passes in `model.no_sync()` so that only the last one all-reduces. FSDP2 has
`set_requires_gradient_sync(False)`, which keeps unsharded gradients and so costs memory. Watch the normalisation: with
variable-length sequences, divide by the total number of tokens across all micro-batches and ranks. The mean of
per-micro-batch means is not the token mean, and summing k of them makes the loss k times larger. Frameworks have
shipped exactly this bug.

### Memory arithmetic (ds01)

- **Training state**: about 16 bytes/parameter for AdamW in mixed precision (bf16 weights 2 + bf16 gradients 2 + fp32
  master 4 + Adam m 4 + v 4), *before activations*. 7B → 112 GB, which does not fit on one 80 GB GPU for training.
  With FSDP over 8 GPUs it is 14 GB each.
- **Inference**: 2 bytes/parameter in bf16 (7B → 14 GB), plus the KV cache: 2 × layers × kv_heads × head_dim ×
  bytes per token. For Llama-2-7B that is 0.5 MiB per token, so 16 GiB for one 32k-token sequence. That is the case
  for GQA, MQA and paged attention.
- **Activations**: per transformer layer, about s·b·d·(34 + 5·a·s/d) bytes in bf16 without recomputation. The second
  term is the attention matrix, which FlashAttention never stores. Activations, not weights, usually decide the
  micro-batch.
- **Compute**: 6ND FLOPs. Time = 6ND / (GPUs × peak × MFU). A 7B model on 2T tokens needs 8.4e22 FLOPs, about 1.9e5
  A100-hours at 40% MFU (Llama-2 reported 1.84e5).
- **A world model with tens of millions of parameters**: the training state is under 1 GB, so plain DDP is the right
  tool. Memory is all activations: frames × batch × tokens per frame. The levers are micro-batch, checkpointing and
  sequence length, not sharding.

### What collectives cost

With a ring over W ranks, bandwidth B per rank, and a message of S bytes per rank:

| Collective | Bytes sent per rank | Time (bandwidth term) |
|---|---|---|
| all-reduce | 2 (W − 1)/W · S ≈ 2S | ≈ 2S / B, independent of W |
| reduce-scatter | (W − 1)/W · S ≈ S | ≈ S / B |
| all-gather (output S) | (W − 1)/W · S ≈ S | ≈ S / B |
| all-to-all | (W − 1)/W · S | ≈ S / B, but many small messages |
| broadcast | ≈ S (pipelined) | ≈ S / B |

The latency term grows with W for rings (2(W − 1) steps), which is why NCCL switches to trees at scale. For orders of
magnitude, NVLink on H100 is ~450 GB/s per direction per GPU, and an InfiniBand NDR NIC is 400 Gb/s = 50 GB/s, one
per GPU on a typical 8-GPU node.

Worked example: data-parallel 7B in bf16 with 16k tokens per GPU per step.

- Gradients: 14 GB. The all-reduce moves ~28 GB per GPU, about 0.56 s at 50 GB/s.
- Compute: 6 × 7e9 × 16384 ≈ 6.9e14 FLOPs, about 1.7 s at 40% MFU on an H100.
- Communication is smaller than compute, so bucketed overlap can hide it. Shrink the per-GPU batch and that stops
  being true.

### Common correctness traps

1. **Averaging per-rank statistics instead of reducing sufficient statistics** (ds02, ds05, ds06). A mean of per-rank
   means is wrong for uneven shards. A mean of per-rank *nonlinear* statistics (SIGReg's squared ECF error, VICReg's
   variance hinge, BatchNorm's variance, accuracy on uneven shards) is wrong even for even shards. All-reduce the sums
   (Σx, Σx², Σcos, Σsin, correct, total, count) and apply the nonlinearity once. With N the *global* batch.
2. **Different random projections per rank** (ds05). Anything that defines *the function being computed* must be
   identical on every rank: SIGReg's directions, masks shared across the batch, a learnable temperature. Derive it
   from a shared seed such as the global step, with a private `torch.Generator`. Anything that should differ (data
   augmentation, dropout, per-sample masks) is seeded per rank. Never reset the global RNG to a shared seed inside
   the loss: every rank would then draw the same augmentations.
3. **Non-differentiable `all_gather`** (ds04). `dist.all_gather` is invisible to autograd. Gathered negatives then act
   as constants, and the loss value is unchanged, so nothing looks wrong. Use a Function whose backward sums the
   incoming gradients across ranks and keeps the local slice.
4. **Gradient scale through collectives** (ds04, ds05). With the SUM-backward convention, each rank gets
   d(Σ_k L_k)/dx_r and DDP's averaging produces the global-batch gradient. An identity backward (the detach trick) or
   an averaging backward silently divides a regulariser's weight λ by W. The run behaves differently on 64 GPUs than
   on 1.
5. **BatchNorm with small per-GPU batches** (ds06). With 2 images per GPU the batch statistics are noise, and in
   contrastive learning they leak information within the GPU (SimCLR). Use SyncBN
   (`nn.SyncBatchNorm.convert_sync_batchnorm`) or a batch-independent norm.
6. **EMA teacher consistency under sharding**. The teacher must be updated on every rank, after the optimiser step,
   with the momentum computed from the global step (not the micro-step). Under DDP it stays identical if it starts
   from the broadcast student and is never wrapped in DDP itself. Under FSDP it is sharded like the student and
   updated shard by shard: elementwise, no communication. Gather a full state dict only for evaluation or
   checkpoints. Keep the EMA in fp32: bf16 cannot resolve the 0.1% change of a 0.999-momentum update.
7. **Seeding samplers per epoch**. `DistributedSampler(shuffle=True)` needs `sampler.set_epoch(epoch)`, or every epoch
   sees the same order. It pads shards to equal size by repeating samples, so exact evaluation needs all-reduced
   counts or de-duplication. Data-loader workers need seeds that differ by rank and worker, or augmentations repeat
   across GPUs.
8. **Rank-dependent control flow**. A collective reached by some ranks but not others hangs the job. Typical causes: a
   NaN skip on one rank, evaluation on rank 0 that calls a collective, early stopping decided locally. Decide on rank
   0 and broadcast the decision. Clip gradients with the *global* norm after the reduction. Log all-reduced losses,
   not rank 0's shard (ds03).

### "Take your run from 1 to 64 GPUs"

A structure for the answer (8 nodes × 8 GPUs):

1. **Launch**: `torchrun`/`srun`, one process per GPU, `init_process_group("nccl")`, device from `LOCAL_RANK`.
2. **Decide the parallelism with ds01 arithmetic**. If 16 bytes/param + activations fit on one GPU, use DDP.
   Otherwise, FSDP2 per block, plus activation checkpointing if activations are the problem. TP/PP only when a
   single block or layer does not fit, or when the batch cannot grow any more.
3. **Batch and optimisation**: at a fixed per-GPU batch, the global batch grows 64×. Either keep it (smaller per-GPU
   batch, gradient accumulation to compensate) or retune: learning-rate scaling (linear for SGD, closer to √ for
   Adam) with warmup.
4. **Make the losses global**: SIGReg reduces ECF sums with shared projections and a global N. Contrastive losses use
   a differentiable gather. BatchNorm becomes SyncBN or LayerNorm. The EMA teacher is updated identically on every
   rank.
5. **Data**: `DistributedSampler` + `set_epoch`, per-rank augmentation seeds, and a shared seed for anything that
   defines the objective.
6. **Metrics and checkpoints**: all-reduced sums and counts. Rank-0 saving under DDP, sharded (distributed
   checkpoint) under FSDP, including optimiser, scheduler, sampler and RNG states. Test the resume.
7. **Verify before scaling**: a 2-process run against a 1-process run on the same global batch, comparing losses and
   gradients to 1e-5 (what these tests do). Then measure scaling: throughput per GPU and MFU at 8, 16 and 64 GPUs,
   and find the bottleneck (data loading, exposed communication, stragglers).

### "What is the largest job you have run?"

Answer honestly, then show that you know the mechanics. Something like:

> "The largest jobs I have run myself were ⟨N GPUs over k nodes⟩ on a Slurm cluster, with DDP launched by
> ⟨torchrun/srun⟩, for ⟨duration⟩. I have not operated thousand-GPU runs. What I can do is reason about them: for
> my world model the training state is under a gigabyte, so DDP is enough and activations set the micro-batch. The
> parts that break at scale are global-batch statistics and gradient scaling: making SIGReg reduce the
> characteristic-function sums with shared projections, and gathering negatives with a gradient-carrying all_gather.
> I have checked those implementations against single-process runs. At thousands of GPUs the new problems are
> operational: failures every few hours (frequent sharded checkpoints and automatic restarts), stragglers, network
> topology, and loss spikes."

Fill in your real numbers. Do not round up. Interviewers probe the details, and "I have verified the multi-GPU
gradients against a single-process run" is a stronger signal than a large number.

---

Debugging tips for real clusters: `TORCH_DISTRIBUTED_DEBUG=DETAIL` reports mismatched collectives,
`NCCL_DEBUG=INFO` shows the topology NCCL picked, and a hung job is almost always a collective that some rank never
reached. Gloo (used here) and NCCL share the API. NCCL runs one GPU per process and is what you use on GPUs.
