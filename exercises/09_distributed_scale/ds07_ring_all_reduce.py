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


def reduce_scatter_ring(buffers: list[np.ndarray]) -> tuple[list[np.ndarray], list[Message]]:
    # TODO: your code here
    raise NotImplementedError


def all_gather_ring(shards: list[np.ndarray]) -> tuple[list[np.ndarray], list[Message]]:
    # TODO: your code here
    raise NotImplementedError


def all_reduce_ring(buffers: list[np.ndarray]) -> tuple[list[np.ndarray], list[Message]]:
    # TODO: your code here
    raise NotImplementedError
