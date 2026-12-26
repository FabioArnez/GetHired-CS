# Tracks and theory

[← Back to the README](../README.md)

| # | Track | Exercises | What it trains |
|---|---|---|---|
| 00 | [Python warm-ups](../exercises/00_python_warmups/) | py01–py14 | The Python idioms and standard library that LeetCode-style answers rely on |
| 01 | [Algorithms](../exercises/01_algorithms/) | alg01–alg93 | 13 patterns, from hashing to DP; each folder has a pattern guide |
| 02 | [NumPy](../exercises/02_numpy/) | np01–np24 | Broadcasting, vectorisation, classic ML from scratch, matrix inversion, numerical KL, the Epps–Pulley statistic |
| 03 | [PyTorch basics](../exercises/03_pytorch_basics/) | pt01–pt18 | Tensors, autograd, modules, training loops, optimisers, losses, normalisation, Tensor Puzzles |
| 04 | [Architectures](../exercises/04_architectures/) | ar01–ar20 | Attention, transformers, RoPE, GQA, KV cache, decoding, beam search and speculative decoding, MoE, ViT, LoRA, VAE, DDPM, BPE |
| 05 | [SSL & world models](../exercises/05_ssl_world_models/) | wm01–wm14 | InfoNCE, VICReg, SIGReg, EMA-JEPA and LeWM steps, CEM/MPPI, constrained and epistemic planning |
| 06 | [Uncertainty & reliability](../exercises/06_uncertainty_reliability/) | un01–un15 | Calibration (classification and regression), recalibration, OoD scores, conformal prediction, bootstrap, quantisation noise |
| 07 | [RL, control & robotics](../exercises/07_rl_control/) | rl01–rl16 | GAE, PPO, DQN, SAC, PID, Kalman/EKF, LQR, rotations, arm kinematics/IK, camera geometry, action chunking, a flow-matching policy |
| 08 | [Debugging](../exercises/08_debugging/) | db01–db12 | Find the planted bugs in scripts that look plausible |
| 09 | [Distributed & scale](../exercises/09_distributed_scale/) | ds01–ds07 | Collectives, data parallelism, distributed InfoNCE, DDP-correct SIGReg, ring all-reduce, memory arithmetic |
| 10 | [Practical engineering](../exercises/10_practical_engineering/) | pe01–pe11 | Class-design rounds in CodeSignal-style levels: KV store with TTL and transactions, in-memory file system, profiler traces, syncing to a flaky DB, a thread-safe queue, duplicate files, a concurrent crawler, rate limiters, a task scheduler, streaming statistics, a JSON parser |

Plus [theory/](../theory/): eleven question banks with collapsible answers (ML fundamentals, probability & statistics,
linear algebra & calculus, deep learning & LLMs, SSL & world models, uncertainty & safety, RL & robotics, distributed
training, ML system design, and small programs in C++ and in Rust). Drill them with `python gym.py quiz`.
