# Training plan

Ten weeks from "new to LeetCode-style practice" to interview mode, plus 7-day sprints to run as soon as a
specific interview is booked. ★ marks the must-do items when time is short.

This plan is the default schedule. Find out what the loop of your company contains, and give those parts more weight.

---

## 0. If a topic is new: learn it first

The plan below assumes you have met each data structure, pattern and model before. Where you have not, take its lesson
first: **Learn** in the GUI, or `python gym.py learn`. The lessons cover how Python runs code, cost (Big-O), the
built-in structures, the first four pattern families (hashing, two pointers and sliding windows, stacks and
queues, binary search), then linked lists, recursion, trees and heaps, and then sorting and intervals, graphs,
backtracking, dynamic programming, and greedy passes, matrices and bits. That is the first part: 62 lessons, about
45 hours. The second part covers NumPy (shapes, broadcasting, selecting, vectorising, gradients), PyTorch (tensors,
autograd, modules, training) and architectures (transformers, model families): 33 lessons, about 28 hours. The
parts do not depend on each other. Seven lessons are labs in which you build a structure yourself, and eleven are marked
as going deeper and can wait: without those the whole course is about 64 hours. To spread the lessons over the
time you have, set a plan (`python gym.py learn --plan --hours 5 --weeks 8`, for one part with `--part tensors`): it
tells you what to do each week and whether it fits. If you are not sure where to start, take the placement check first
(`python gym.py learn --placement`, about 15 minutes, one check per part): it proposes which modules to study in
full, which to open check-first and which to skip, and you can overrule it. Do one lesson in place of that day's
algorithm block or ML block, then meet the same idea in the gym the next day through the exercises the lesson names.
Lesson questions come back on the same 3 / 7 / 21 / 60-day rhythm as the redos, and Today lists them. Once a few pattern
lessons are behind you, the mixed "which technique fits?" practice (`python gym.py learn --patterns`) trains the
step that a lesson cannot: choosing the technique when nothing tells you which one it is.

The rules under "How to practise" are for the gym. In a lesson there is no clock, hints are not held back, and
guessing before you know the answer is the method, not a failure.

## 1. The daily session (≈ 90 min, 5 days a week)

In the GUI (`python gym.py gui`), the **Today** page builds this checklist for you and ticks items off as you go.

| Block | Time | What |
|---|---|---|
| Warm-up | 10 min | `python gym.py review` → redo one due exercise from a fresh stub (`start ID --fresh`), **or** `python gym.py quiz --n 5` |
| Algorithms | 35–40 min | 1–2 problems from this week's algorithm lane |
| ML coding | 35–40 min | 1 exercise from this week's ML lane |
| Close | 5 min | Read the reference solution and Notes of what you solved (`gym.py solution ID`), even when you passed. Write one line in your own words about the trick. |

**Weekend (≈ 2 h, once):** one mock round (`python gym.py mock --n 2 --minutes 45`), one ML mock (pick a solved ★ ML
exercise, `start ID --fresh`, no hints, target time), and 20 quiz cards.

### How to practise (this matters more than the number of problems)

1. **Interview conditions.** Plain editor, **AI completion off** (Copilot, Cursor Tab and the like). You will not have it in the room.
2. **Speak before you type.** Clarify → examples → brute force → optimise → code → trace an example by hand → complexity.
   `exercises/01_algorithms/README.md` has the script.
3. **Struggle budget.** Work for the target time before the first hint. After the last hint, 10 more minutes, then read the
   solution — and schedule a redo (the gym does it automatically: a pass that used hints comes back in 2 days).
   The first time you meet an exercise the target is longer if you told Learn that the material is new to you
   (twice the printed time, or one and a half times if you are comfortable in Python). Redos use the printed time.
4. **Redo beats new.** Spaced repetition (`gym.py review`) turns "I understood it" into "I can produce it under pressure".
   A problem is learned when you pass it cleanly, on time, twice, days apart.
5. **Narrate shapes** in ML exercises: say the shape of every tensor out loud. Interviewers grade this.
6. **Test by hand before running.** Running the tests is the last step, as in an interview without execution.

---

## 2. Ten-week programme

Algorithm lane on the left, ML lane on the right. Theory: 5 quiz cards a day from the listed banks
(`python gym.py quiz <topic> --core` first).

| Week | Algorithms lane | ML lane | Theory |
|---|---|---|---|
| 1 | py01–py14 (two days), then 01 arrays & hashing: ★alg01–★alg08, alg84 | NumPy: ★np01, ★np02, ★np03, np04, ★np05, np06 · PyTorch: ★pt01, ★pt02, ★pt03, pt04 | 01 ML fundamentals |
| 2 | 02 two pointers ★alg09–alg13 · 03 sliding window ★alg14, ★alg15, alg16, ★alg17, alg18 | ★np07, ★np08, np09, ★np10, np11, ★np12, np13 · pt05–★pt07, pt08, ★pt17 (Tensor Puzzles I) | 02 probability & statistics |
| 3 | 04 stack ★alg19, ★alg20, alg21, ★alg22, ★alg23, alg24 · 05 binary search ★alg25–★alg30 | ★pt09, ★pt10, pt11, ★pt12, ★pt13, pt14–pt16, pt18 (Tensor Puzzles II) | 03 linear algebra & calculus |
| 4 | 06 linked lists ★alg31–alg36 (★alg35 LRU), alg85 · 07 trees ★alg37–alg41, alg86 | Transformers: ★ar01, ★ar02, ★ar03, ★ar04, ★ar05, ★ar06, ★ar07, ar08, ★ar09 | 04 deep learning & LLMs |
| 5 | 07 trees ★alg42–★alg46 · 08 heaps ★alg47–★alg49 | SSL & world models I: ★wm01, ★wm02, ★np22, ★wm03, ★wm04, wm05, wm06, ★wm09 | 05 SSL & world models |
| 6 | 09 intervals ★alg50–alg53 · 10 graphs ★alg54–★alg57, alg87, alg88 | World models II: wm07, ★wm08, wm10, ★wm11, ★wm12, ★wm13, wm14, ★ar16 | 05 (continue) |
| 7 | 10 graphs alg58–★alg61, alg89 · 11 backtracking ★alg62–alg66 | Uncertainty: ★un01, un02, ★un03, ★un04, un05, un06, ★un07, ★un08, un09, ★un10, un11, ★un12, ★un13, un14, un15 | 06 uncertainty & safety |
| 8 | 12 dynamic programming ★alg67–★alg75, alg90, alg91 (read the DP guide first) | Scale: ★ds01, ★ds02, ds03, ★ds04, ★ds05, ds06 · Debugging: ★db01–db06 | 08 distributed & scale |
| 9 | 13 greedy/trie/matrix/bits alg76–alg83, alg92, alg93 · redo every ↻ | RL & control: ★rl01, rl02, rl03, ★rl04, ★rl05, rl06, rl07, rl08, ★rl09, rl10, ★rl11, rl12 · db07–db11 | 07 RL & robotics |
| 10 | Interview mode: one mock a day (`mock --n 2 --minutes 45`) | Remaining: ar10–ar15, ar17–ar19, np14–np24, rl13–rl16, ds07, ar20 · one ML mock a day from ★ items | 09 system design (one prompt a day, out loud, 30 min) |

Practical engineering (pe01–pe11: class design in progressive levels) fits in any week's algorithm lane; do pe01–pe05 before a research-engineer loop; pe06–pe11 are extra reps.

After week 10: keep one algorithm mock and one ML redo per day until the interviews are done; `gym.py review` decides
what to redo.

---

## 3. Sprints (run the one that fits as soon as an interview is booked)

Each sprint is 7 days of the daily session, with the lanes replaced by the list below. Keep one algorithm medium a
day in every sprint.

### World models and model safety

Live PyTorch in a world-model stack (SIGReg, a LeWM step, CEM/MPPI with constraints, then "make it correct under DDP"),
plus theory questions about your own research. LeetCode is insurance only.

| Day | Exercises | Quiz |
|---|---|---|
| 1 | np19 Gaussians/KL · np22 Epps–Pulley · **wm03 SIGReg** | 05 [core] |
| 2 | wm04 EMA · **wm08 LeWM step** · wm09 RankMe · **db05 collapsing JEPA** | 05 |
| 3 | **wm11 CEM** · wm12 MPPI · **wm13 constraints (augmented Lagrangian)** · db08 CEM bugs | 05 |
| 4 | ds01 memory arithmetic · ds02 collectives · ds07 ring all-reduce · ds04 distributed InfoNCE · **ds05 DDP-correct SIGReg** | 08 |
| 5 | wm05 masking · wm06 multi-block masks · wm07 EMA-JEPA step · ar16 AdaLN-zero · ar02 MHA | 04 |
| 6 | un08, un09 conformal · un10 bootstrap & seeds · un13 spectral quantisation noise · wm14 ensemble epistemic cost | 06 |
| 7 | Mock: wm03, wm11 and ds05 from fresh stubs, 45 min each, no hints, narrating shapes | 05, 06, 08 (20 cards) |

### Language models and robot policies

LLM and VLA-flavoured implementation plus solid software engineering.

| Day | Exercises |
|---|---|
| 1 | ar01, ar02, ar03 (sliding-window mask), ar07 RMSNorm/SwiGLU |
| 2 | ar06 RoPE, ar08 GQA, ar09 KV cache |
| 3 | ar05 tiny GPT, ar10 decoding, ar19 beam search, ar18 BPE |
| 4 | ar11 MoE (top-2 routing), ar13 LoRA, ar20 speculative decoding, pt09 optimisers, pt10 schedules |
| 5 | rl12 action chunking, **rl15 flow-matching action head** (be ready to explain a diffusion policy), rl05 PPO, rl11 rotations, ar12 ViT |
| 6 | ds01 memory/FLOPs, pt15 accumulation & checkpoints, db02 broken attention, db11 leaking gradients |
| 7 | Mock: ar05 + ar09 fresh (45 min each); 09 system design: "VLA training and evaluation pipeline" |

### Reliability, control and perception

Evaluation, robustness and uncertainty; production-quality code; control and perception for robotics.

| Day | Exercises |
|---|---|
| 1 | un01 ECE, un02 temperature scaling, un03 AUROC/FPR95, un11 risk–coverage |
| 2 | un04 MI, un05 MC dropout, un06 deep ensembles, un07 OoD scores |
| 3 | un08 conformal, un10 bootstrap & seed budgets, un12 fake quant/STE |
| 4 | np16 IoU/NMS, np15 conv im2col, pt14 hooks, ar12 ViT |
| 5 | rl08 PID, rl09 Kalman, rl14 EKF, rl10 LQR, rl11 rotations, rl13 arm kinematics/IK |
| 6 | db03 unstable losses, db04 leaky pipeline, db07 wrong modes, db10 broadcasting, db12 mixed precision |
| 7 | Mock: 2 algorithm mediums (45 min) + 09 system design: "safety case for an ML perception component" and "runtime monitoring for a drone fleet" |

### Breadth quizzes and research depth

Breadth quizzes (maths, statistics, ML, CS) plus coding; research depth in the talk.

| Day | Exercises | Quiz |
|---|---|---|
| 1 | np02, np03, np12 MLP backprop | 02 probability (20 cards) |
| 2 | np19 Gaussians/KL, np24 numerical KL, np23 matrix inversion, np21 Monte Carlo | 03 linear algebra & calculus (20) |
| 3 | np10 PCA/SVD, np20 GMM/EM, ar14 VAE/ELBO | 01 ML fundamentals (20) |
| 4 | ar02, ar05, ar15 DDPM | 04 deep learning (20) |
| 5 | rl01 GAE, rl02 value iteration, rl05 PPO | 07 RL (20) |
| 6 | pe02 file system, pe04 sync to a flaky DB, pe05 bounded queue (reported practical rounds) + 1 algorithm medium | 05, 06 (20) |
| 7 | Mock: `mock --n 2 --minutes 45` + a 30-minute rapid-fire quiz across all banks (`quiz --core --n 30`) | — |

### Algorithm rounds without running code

Two LeetCode mediums in ~45 minutes per coding round, without running code, is a classic format; plus a research
talk and ML/research design. Algorithms get most of the sprint.

| Day | Exercises (algorithms lane doubled) |
|---|---|
| 1 | alg06, alg08, alg23, alg24 |
| 2 | alg30, alg41, alg43, alg45 |
| 3 | alg47, alg48, alg50, alg53 |
| 4 | alg09, alg36, alg82, alg83 |
| 5 | alg56, alg59, alg60, alg70 |
| 6 | ML lane: ar02, ar05, wm01, un03 |
| 7 | Two mocks: `mock --n 2 --minutes 40` twice, reading code aloud instead of running it |

---

## 4. Readiness checks

You are interview-ready for a track when:

* **Algorithms:** 4 of 5 random mediums (`gym.py mock --n 1`) solved in ≤ 25 min without hints, with the complexity
  stated before running the tests.
* **ML coding:** every ★ item in tracks 04–05 (or the sprint's list) passes from a fresh stub within its target time,
  twice, on different days.
* **Theory:** ≥ 80% "yes" on `quiz <bank> --core` for the banks your target company emphasises.
* **Talk:** you can present your research in 30 minutes and answer the ten hardest questions about it that you can
  think of.

`python gym.py progress` shows the counts; `python gym.py review` shows what has gone stale.
