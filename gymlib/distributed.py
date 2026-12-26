"""Run a function on N CPU processes with a real torch.distributed (gloo) process group.

Used by the 09_distributed_scale tests, so multi-GPU code can be practiced on a laptop::

    from gymlib.distributed import run_distributed

    def _per_rank(rank, world_size, x):          # defined at top level of the test file
        return m.my_function(x.chunk(world_size)[rank])

    def test_something():
        outs = run_distributed(__file__, "_per_rank", world_size=2, args=(x,))
        # outs[r] is what rank r returned

Each rank re-imports the given file by path, so `_per_rank` can use the module-level `m`.
Return values travel back through torch.save, so return tensors / numbers / dicts of them.
"""

from __future__ import annotations

import datetime
import tempfile
import time
from pathlib import Path

RANK_TIMEOUT_S = 60  # a collective that never completes (mismatched calls) fails instead of hanging
TOTAL_TIMEOUT_S = 180


def _worker(rank: int, world_size: int, file: str, fn_name: str, work_dir: str) -> None:
    import random

    import numpy as np
    import torch
    import torch.distributed as dist

    from gymlib.loader import load_file

    torch.set_num_threads(1)
    # Deterministic but different on each rank, so "every rank drew the same random numbers" is never an accident.
    random.seed(1234 + rank)
    np.random.seed(1234 + rank)
    torch.manual_seed(1234 + rank)
    dist.init_process_group(
        "gloo",
        init_method=f"file://{work_dir}/rendezvous",
        rank=rank,
        world_size=world_size,
        timeout=datetime.timedelta(seconds=RANK_TIMEOUT_S),
    )
    try:
        module = load_file(file)  # before loading args, so classes defined in the test file can be unpickled
        args = torch.load(Path(work_dir) / "args.pt", weights_only=False)  # a private copy per rank
        result = getattr(module, fn_name)(rank, world_size, *args)
        torch.save(result, Path(work_dir) / f"rank{rank}.pt")
    finally:
        dist.destroy_process_group()


def run_distributed(file: str | Path, fn_name: str, world_size: int = 2, args: tuple = ()) -> list:
    import torch
    import torch.multiprocessing as mp

    with tempfile.TemporaryDirectory() as work_dir:
        torch.save(tuple(args), Path(work_dir) / "args.pt")
        ctx = mp.spawn(
            _worker,
            args=(world_size, str(Path(file).resolve()), fn_name, work_dir),
            nprocs=world_size,
            join=False,
        )
        deadline = time.monotonic() + TOTAL_TIMEOUT_S
        while not ctx.join(timeout=1):  # raises if a rank failed
            if time.monotonic() > deadline:
                for proc in ctx.processes:
                    proc.terminate()
                raise TimeoutError(f"ranks did not finish within {TOTAL_TIMEOUT_S} s (mismatched collectives?)")
        return [torch.load(Path(work_dir) / f"rank{r}.pt", weights_only=False) for r in range(world_size)]
