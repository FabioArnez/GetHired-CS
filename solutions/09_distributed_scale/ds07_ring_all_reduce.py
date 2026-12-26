"""ds07 · Ring All-Reduce by Hand  (medium · 30 min)

Skills: reduce-scatter + all-gather, ring schedules, uneven chunks, communication volume     Similar: NCCL ring, ZeRO/FSDP
Why it matters: "How does torch FSDP work?" and "DDP vs FSDP: sketch the all-reduce" are reported by candidates
from NVIDIA Research ML-quiz rounds (Glassdoor), and "now scale it" questions at LLM and robotics labs lead to the
same place. The answer is this exercise: all-reduce = reduce-scatter + all-gather, each GPU sends about 2x the
gradient size whatever the number of GPUs, and FSDP simply runs the two halves at different times.

Problem
-------
Simulate N workers (ranks 0..N-1) connected in a ring, with NumPy only (no torch.distributed). Worker w may
only send to its RIGHT neighbour (w + 1) % N. Time advances in synchronous steps: in every step, EVERY worker
sends exactly one message. You "send" by copying a chunk from one worker's state into another's.

Chunks: a vector of length L is split into N chunks with np.array_split(v, N): chunk c of worker w's vector
is np.array_split(buffers[w], N)[c]. The first L % N chunks are one element longer, and chunks are empty
when L < N.

Log: record every message as a `Message(step, src, dst, chunk, numel)` (the NamedTuple below), where numel is
the number of elements in the message. Record empty messages too (numel 0).

1. `reduce_scatter_ring(buffers) -> (shards, log)`
   buffers: list of N 1-D arrays of the same length L >= 1; worker w starts with buffers[w].
   Run N - 1 steps. In each step every worker sends ONE chunk of its current partial sums to its right
   neighbour, which ADDS it to its own copy of that chunk. Choose the chunks so that, at the end, worker i
   holds chunk i fully reduced:   shards[i] == sum over w of np.array_split(buffers[w], N)[i].
2. `all_gather_ring(shards) -> (full, log)`
   Worker i starts with shards[i] = chunk i (1-D; lengths may differ, e.g. from np.array_split).
   Run N - 1 steps. In each step every worker sends one chunk it already has to its right neighbour, which
   STORES it. At the end every worker holds the whole vector: full[w] == np.concatenate(shards) for all w,
   each worker with its own array (no two workers share memory).
3. `all_reduce_ring(buffers) -> (full, log)`
   reduce_scatter_ring, then all_gather_ring on its shards: full[w] == sum(buffers) for every w.
   The log is the reduce-scatter log followed by the all-gather log, with the all-gather steps renumbered
   N - 1 .. 2N - 3 (the step counter keeps running): 2(N - 1) steps in total.

Within a step, messages may be logged in any order. Never modify the caller's arrays (np.array_split returns
VIEWS). With N = 1 there is nothing to send: return copies and an empty log.

Examples
--------
    bufs = [np.array([1., 2, 3, 4, 5]), np.array([10., 20, 30, 40, 50]), np.array([100., 200, 300, 400, 500])]
    # N = 3, L = 5: chunk 0 = [0:2], chunk 1 = [2:4], chunk 2 = [4:5]

    shards, log = reduce_scatter_ring(bufs)
    shards  ->  [array([111., 222.]), array([333., 444.]), array([555.])]
    log     ->  [Message(step=0, src=0, dst=1, chunk=2, numel=1),
                 Message(step=0, src=1, dst=2, chunk=0, numel=2),
                 Message(step=0, src=2, dst=0, chunk=1, numel=2),
                 Message(step=1, src=0, dst=1, chunk=1, numel=2),
                 Message(step=1, src=1, dst=2, chunk=2, numel=1),
                 Message(step=1, src=2, dst=0, chunk=0, numel=2)]

    full, log = all_reduce_ring(bufs)
    full      ->  three separate arrays, each [111., 222., 333., 444., 555.]
    len(log)  ->  12        # 2 (N - 1) = 4 messages per worker, steps 0..3

Aim for
-------
An honest simulation: data moves between workers only through the messages you log. Then say the cost out
loud: each worker sends 2 (N - 1) / N * L elements (about 2L, flat in N) in 2 (N - 1) steps, so
T = 2 (N - 1) alpha + 2 (N - 1) / N * L * beta   (alpha: latency per message, beta: seconds per element).
"""

from __future__ import annotations

from typing import NamedTuple

import numpy as np


class Message(NamedTuple):
    """One point-to-point transfer in the simulation."""

    step: int  # 0-based step (in all_reduce_ring the all-gather steps continue after the reduce-scatter ones)
    src: int  # sending worker
    dst: int  # receiving worker: always (src + 1) % N in a ring
    chunk: int  # index of the chunk being sent, 0..N-1
    numel: int  # number of elements in the message


# >>> HIDE
HINTS = [
    "Work backwards from the goal. Chunk i must end at worker i with all N contributions, picking up one "
    "contribution per hop around the ring: N - 1 hops in N - 1 steps, so it moves in EVERY step. Its last hop "
    "is (i - 1) -> i at step N - 2. Which worker sends chunk i at step 0?",
    "Chunk c starts at worker c + 1 and moves one worker to the right per step, so at step s worker w sends "
    "chunk (w - s - 1) % N. Check: every worker sends a different chunk in each step, so every link is busy. "
    "In words: after step 0, each worker forwards the chunk it has just received, plus its own contribution.",
    "state[w] = [c.copy() for c in np.array_split(buffers[w], N)] (copies: array_split returns views). Per "
    "step: first collect every message (payload = state[src][c].copy()) and log it, then deliver with "
    "state[dst][c] += payload. Worker i returns state[i][i].",
    "All-gather is the same ring without the addition: at step s worker w forwards chunk (w - s) % N (its own "
    "shard at step 0, then whatever arrived in the previous step) and the receiver stores it. For "
    "all_reduce_ring, add N - 1 to every all-gather step and concatenate the two logs.",
]
# <<< HIDE


def reduce_scatter_ring(buffers: list[np.ndarray]) -> tuple[list[np.ndarray], list[Message]]:
    # >>> SOLUTION
    n = len(buffers)
    # state[w][c]: worker w's private partial sum of chunk c. Copy, because np.array_split returns views and
    # "+=" on a view would write into the caller's array.
    state = [[c.copy() for c in np.array_split(np.asarray(b), n)] for b in buffers]
    log: list[Message] = []
    for step in range(n - 1):
        # Synchronous step: every worker sends at the same time, so build all messages before delivering any.
        outbox = []
        for src in range(n):
            dst = (src + 1) % n
            c = (src - step - 1) % n  # chunk c starts at worker c + 1 and ends, fully reduced, at worker c
            payload = state[src][c].copy()
            outbox.append((dst, c, payload))
            log.append(Message(step, src, dst, c, payload.size))
        for dst, c, payload in outbox:
            state[dst][c] += payload  # the receiver adds its own contribution to the running sum
    return [state[i][i] for i in range(n)], log
    # <<< SOLUTION


def all_gather_ring(shards: list[np.ndarray]) -> tuple[list[np.ndarray], list[Message]]:
    # >>> SOLUTION
    n = len(shards)
    # held[w][c]: worker w's copy of chunk c, or None until it has arrived.
    held: list[list[np.ndarray | None]] = [[None] * n for _ in range(n)]
    for w in range(n):
        held[w][w] = np.array(shards[w], copy=True)
    log: list[Message] = []
    for step in range(n - 1):
        outbox = []
        for src in range(n):
            dst = (src + 1) % n
            c = (src - step) % n  # own shard at step 0, then the chunk that arrived in the previous step
            payload = held[src][c].copy()
            outbox.append((dst, c, payload))
            log.append(Message(step, src, dst, c, payload.size))
        for dst, c, payload in outbox:
            held[dst][c] = payload  # no reduction: just store
    return [np.concatenate(h) for h in held], log  # concatenate allocates a fresh array per worker
    # <<< SOLUTION


def all_reduce_ring(buffers: list[np.ndarray]) -> tuple[list[np.ndarray], list[Message]]:
    # >>> SOLUTION
    shards, rs_log = reduce_scatter_ring(buffers)
    full, ag_log = all_gather_ring(shards)  # our reduce-scatter leaves chunk i on worker i: no relabelling
    offset = len(buffers) - 1  # the all-gather starts after the N - 1 reduce-scatter steps
    return full, rs_log + [Message(s + offset, src, dst, c, k) for s, src, dst, c, k in ag_log]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost (alpha-beta model: a message of k elements takes alpha + k * beta). In every step each of the N links
#   carries one chunk of ~L/N elements in parallel, so one step costs alpha + (L/N) beta. Reduce-scatter and
#   all-gather take N - 1 steps each:
#       T_ring = 2 (N - 1) alpha + 2 (N - 1) / N * L * beta.
#   The bandwidth term tends to 2 L beta: adding GPUs does not increase the per-GPU traffic. That is why
#   nccl-tests report "bus bandwidth" = algorithm bandwidth * 2 (N - 1) / N: it factors this term out.
# * Why it is bandwidth-optimal (intuition): in a reduce-scatter, each worker's contribution to every chunk it
#   does not own must leave it, possibly already combined with others, but still one chunk-sized message per
#   chunk: at least (N - 1) / N * L elements sent. In an all-gather, each worker must receive every chunk it
#   did not reduce: (N - 1) / N * L received. The ring meets 2 (N - 1) / N * L per worker, the known lower
#   bound for all-reduce (Patarasuk and Yuan, 2009; Chan et al., 2007). Compare: reduce to rank 0 and
#   broadcast back makes rank 0 receive (N - 1) L, a bottleneck that grows linearly with N.
# * The weakness is latency: 2 (N - 1) alpha grows linearly with N. For small tensors or thousands of GPUs the
#   ring is latency-bound. Fixes: bucket many small gradients into one big message (DDP's ~25 MB buckets, ds03);
#   tree all-reduce (NCCL's double binary trees: O(log N) alpha, still ~2 L beta with pipelining); recursive
#   halving/doubling (Rabenseifner: log2 N steps, optimal volume for power-of-two N); and hierarchical all-reduce:
#   reduce-scatter inside the node over NVLink, all-reduce the 1/g-sized shard across nodes over InfiniBand
#   (g = GPUs per node), all-gather inside the node. Real NCCL also slices each chunk to pipeline the ring.
# * Order of summation: each chunk is summed once, in ring order, then copied to everyone, so all ranks get
#   bitwise-identical results. But that order differs from np.sum and changes with N: results are
#   reproducible for a fixed world size, not across world sizes (hence allclose in the tests).
# * FSDP connection (the interview answer). DDP = every rank keeps everything and all-reduces gradients.
#   ZeRO-3 / FSDP = each rank stores only a 1/N shard of parameters, gradients and optimiser state, and uses
#   the two halves of the ring separately: before a block's forward, ALL-GATHER its parameters, compute, free
#   them; in backward, all-gather them again, compute the gradients, then REDUCE-SCATTER them so that rank i
#   receives the summed gradient of exactly the shard it owns and updates it locally (reduce-scatter ends with
#   rank i owning chunk i, as here and as in torch.distributed.reduce_scatter_tensor). Traffic: 2 all-gathers +
#   1 reduce-scatter = 3 (N - 1) / N * P elements, 1.5x DDP's 2 (N - 1) / N * P, for ~N times less memory for
#   the training state. ZeRO-1/2 shard only optimiser state (and gradients): reduce-scatter grads, update the
#   shard, all-gather the parameters = exactly one all-reduce split in two, the same traffic as DDP.
#   Prefetching the next block's all-gather during the current block's compute hides most of the cost.
# * Common bugs: mutating the caller's arrays through np.array_split views; running N steps instead of N - 1
#   (a chunk gets someone's contribution twice); the chunk index off by one (then worker i ends with chunk
#   i + 1: the classic Baidu write-up uses that convention, which is fine as long as all-gather knows it);
#   assuming L // N elements per chunk (wrong when N does not divide L); returning the same array object for
#   every worker (aliasing: one worker's update would change all of them).
# * Follow-ups: "1 KB tensor on 1024 GPUs?" latency-bound, use a tree or bucket it. "Why is all-reduce 2x the
#   data?" reduce-scatter + all-gather, (N - 1) / N each. "How does FSDP overlap communication?" prefetch the
#   next unit's all-gather (forward_prefetch / backward_prefetch), reduce-scatter as soon as a unit's grads are
#   ready. "Where does gradient compression or bf16 reduction fit?" it shrinks beta * L, not alpha.
# * Related: ds01 (bytes per parameter), ds02 (collectives in torch.distributed), ds03 (DDP by hand).
# <<< HIDE
