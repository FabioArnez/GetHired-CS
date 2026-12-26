# Theory question banks

Eleven banks of interview questions with collapsible answers, drilled as flashcards with `python gym.py quiz`.
Banks 01–09 hold model answers. Banks 11 and 12 hold small C++ and Rust programs ("does it
compile, and what does it print?"). They are offered to those who work in that language (`gym.py lang cpp`), or when you ask for
them by name (`gym.py quiz rust`).

## How to use them

1. **Answer out loud first, then open the answer.** Say the one-sentence answer, then the derivation or mechanism,
   as you would in a verbal quiz. Only then expand "Answer" (or press Enter in `gym.py quiz`). Recognising an answer
   is not the same as producing it.
2. **`[core]` means know it cold**: it comes up in most loops, and a slow or partial answer costs you.
   **`[deep]`** is for research-heavy rounds and follow-ups: know the idea, and derive the details on demand.
3. **Mark yourself honestly.** In `gym.py quiz` you answer y/n after each card; next time, missed cards come
   first, then cards you have never seen, then the ones you have not seen for longest.
4. **Close the loop with code.** A `*Practise: id*` line at the end of an answer names the exercises that train the
   same idea (`python gym.py start <id>`).
5. **Write a bank of your own** for what only you can answer: your research talk, the choices behind your papers, and the
   behavioural questions. A file `theory/10_<topic>.md` in the format of the others is picked up by itself. Never say a number
   you cannot trace to an experiment you can describe.

Some questions open with an italic note that says where they come from: *Reported* (first-hand candidate report),
*Official* (company page or posting), *Secondary source, unverified* (prep-site reconstruction), *Generic canon*
(books and standard material) or *Constructed* (practice question by analogy).

## Commands

```bash
python gym.py quiz --list              # question counts and your record per bank
python gym.py quiz <topic> --core      # core cards from one bank (start here)
python gym.py quiz <topic> --n 10      # ten cards, missed ones first
python gym.py quiz --core --n 30       # rapid-fire mix across all banks
```

`<topic>` matches any part of the file name: `ml`, `prob`, `linear`, `llm`, `world`, `uncertainty`, `rl`, `scale`,
`design`, `cpp`, `rust`.

## The banks

| File | Topic | Questions | Core |
|---|---|---:|---:|
| [01_ml_fundamentals.md](01_ml_fundamentals.md) | Generalisation, regularisation, losses, metrics, optimisation, classical models | 51 | 45 |
| [02_probability_statistics.md](02_probability_statistics.md) | Conditioning, distributions, estimation, information theory, testing, Monte Carlo, puzzles | 52 | 42 |
| [03_linear_algebra_calculus.md](03_linear_algebra_calculus.md) | Spectral view, identities, least squares, matrix calculus, convexity, numerics | 50 | 38 |
| [04_deep_learning_and_llms.md](04_deep_learning_and_llms.md) | Building blocks, transformers, efficient inference, LLM training, adaptation, generative and multimodal models | 58 | 43 |
| [05_ssl_and_world_models.md](05_ssl_and_world_models.md) | SSL families, JEPA, SIGReg, energy-based models, world models, planning, free energy | 48 | 34 |
| [06_uncertainty_reliability_safety.md](06_uncertainty_reliability_safety.md) | Calibration, ensembles, OoD, conformal, shift, adversarial robustness, LLM reliability, assurance | 55 | 36 |
| [07_rl_and_robotics.md](07_rl_and_robotics.md) | MDPs, policy gradients, offline RL, imitation, VLAs, sim-to-real, control, kinematics and geometry | 50 | 35 |
| [08_distributed_training_and_scale.md](08_distributed_training_and_scale.md) | Memory and compute arithmetic, collectives, DDP/FSDP, model parallelism, reliability, statistics across ranks | 43 | 30 |
| [09_ml_system_design.md](09_ml_system_design.md) | Open-ended design prompts: robotics and world models, LLM systems, safety and deployment | 13 | 11 |
| [11_cpp.md](11_cpp.md) | C++: copies and references, numbers, containers, algorithms, lambdas | 28 | 22 |
| [12_rust.md](12_rust.md) | Rust: ownership, borrowing, numbers and indexes, collections, types | 27 | 22 |
| **Total** | | **475** | **358** |

## How the banks map to the gym tracks

| Bank | Pairs with | Notes |
|---|---|---|
| 01 ML fundamentals | 02 NumPy (np07–np11), 03 PyTorch basics (pt04, pt07, pt09, pt10), un03 | Classical models and metrics from scratch; optimisers and schedules |
| 02 Probability & statistics | 02 NumPy (np18–np22), un04, un10 | Sampling, Gaussians and KL, Monte Carlo, Epps–Pulley, bootstrap |
| 03 Linear algebra & calculus | 02 NumPy (np10, np12–np14, np19) | PCA/SVD, manual backprop, gradient checking, Cholesky |
| 04 Deep learning & LLMs | 04 Architectures (ar01–ar18), 08 Debugging (db01, db03, db07, db10), pt05, pt11 | Every architecture card has a matching implementation drill |
| 05 SSL & world models | 05 SSL & world models (wm01–wm14), np22, ds05 | JEPA-style models, from the loss to the planner |
| 06 Uncertainty & safety | 06 Uncertainty & reliability (un01–un13), wm14 | Calibration, OoD, conformal, quantisation noise |
| 07 RL & robotics | 07 RL, control & robotics (rl01–rl12), wm11–wm14 | Returns, PPO, control, rotations, action chunking |
| 08 Distributed & scale | 09 Distributed & scale (ds01–ds06), pt15 | Collectives and DDP-correct statistics run on a laptop |
| 09 System design | Draws on tracks 05–07 and 09 | No code: one prompt a day, aloud, 30–40 minutes |
| 11 C++, 12 Rust | 01 Algorithms (alg01–alg93) in that language; lesson modules 00c and 00r | Say it before you look; every answer is checked by the compiler (`tooling_tests/test_flashcards.py`) |

A card may hold text or a program between its question and its answer; the program is shown with the question. In banks 11 and
12 the answer starts with **It prints** `...`, **It does not compile** (with the error's number in Rust), **It panics** or **It is
undefined**, which is what the test checks.

The ten-week programme in [PLAN.md](../PLAN.md) schedules banks 01–09 week by week, five cards a day.
