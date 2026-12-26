# 05 · SSL & world models

This track covers self-supervised representation learning and latent world models: the losses that stop
representations from collapsing, the JEPA training steps built on them, and the planners that use a trained latent
model. A coding round at a world-model lab could plausibly ask you to *implement SIGReg, write a LeWorldModel
training step, or write a CEM planner with constraints in PyTorch, and then make it correct under DDP*. Each of
these has an exercise here, and the DDP follow-ups are in `09_distributed_scale` (ds04, ds05).

The toy models live in the tests: tiny MLP encoders on low-dimensional "frames", and point-mass or linear latent
dynamics whose optimal plans are known. The tests check mechanics exactly: which tensors carry gradients, when the EMA
runs, which axis a statistic averages over, which candidates become elites. Nothing trains for long, and every file
runs in about a second on a CPU.

```bash
python gym.py start wm03     # read the problem, start the clock
python gym.py hint wm03      # one hint at a time
python gym.py test wm03      # run the tests on your attempt
python gym.py solution wm03  # the reference, with Notes: complexity, pitfalls, follow-ups
```

## Exercises

| ID | Exercise | Time | What it drills |
|---|---|---|---|
| wm01 | Symmetric InfoNCE (CLIP Loss) | medium · 20 min | Cosine logits, `arange` labels, both directions, temperature; alignment vs uniformity |
| wm02 | VICReg Loss | medium · 25 min | Variance hinge on the std, off-diagonal covariance, which term stops which collapse |
| wm03 | SIGReg: The Sliced Epps–Pulley Regulariser | hard · 35 min | LeWM's SIGReg forward: random unit directions, ECF vs Gaussian CF, quadrature weights, × N |
| wm04 | EMA Target Network and Momentum Schedule | easy · 20 min | `deepcopy`, frozen target, `torch._foreach_*` EMA, buffers, cosine momentum ramp |
| wm05 | Random Token Masking with argsort and gather | medium · 25 min | Per-sample permutations via `argsort(noise)`, `gather`, inverse permutation, MAE unshuffle |
| wm06 | Multi-Block Mask Collator | hard · 40 min | I-JEPA-style target blocks and a context block with the targets cut out; ragged → stacked |
| wm07 | EMA-JEPA Training Step (V-JEPA Style) | hard · 40 min | Context encoder → predictor at target positions; `no_grad` layer-normed targets; L1; EMA after the step |
| wm08 | LeWM-Style JEPA Training Step (No EMA, SIGReg) | hard · 40 min | NaN actions, context/target windows, NO stop-gradient, SIGReg per time step, loss composition |
| wm09 | Collapse Diagnostics: Per-Dimension Std and RankMe | medium · 20 min | Label-free health checks for complete and dimensional collapse |
| wm10 | Latent Rollouts and Error Growth | medium · 25 min | Open-loop vs teacher-forced prediction, per-horizon error curves, compounding error |
| wm11 | CEM Planner in Latent Space | hard · 40 min | Batched CEM: candidate 0 = mean, `topk(largest=False)`, refit with a std floor; MPC |
| wm12 | MPPI Planner | medium · 30 min | Temperature-weighted averaging, stable softmax, warm start by shifting the plan |
| wm13 | Constrained Planning: Penalty, Rejection, Augmented Lagrangian | hard · 40 min | Three ways to keep a plan out of an obstacle, and the dual update |
| wm14 | Ensemble Disagreement as an Epistemic Planning Cost | medium · 30 min | `stack_module_state` + `vmap(functional_call)`, variance across members, uncertainty-aware cost |

**Suggested order.** Collapse and regularisers first (wm01 → wm02 → wm09 → wm03), then the two training steps (wm04 →
wm05 → wm06 → wm07, then wm08), then planning (wm10 → wm11 → wm12 → wm13 → wm14).

**Short on time?** Do wm03, wm08, wm11 and wm13, then ds05 (DDP-correct SIGReg). Redo wm03 and wm08 from fresh stubs
(`python gym.py reset wm03`) until you can write each in under 20 minutes while explaining every line.

---

## The JEPA family: two ways to avoid collapse

A **joint-embedding predictive architecture (JEPA)** encodes an input x and a target y, then predicts the target's
*embedding* from the input's embedding: minimise `D(pred(enc(x)), enc(y))` in latent space, not in pixel space. For
world models, x is the current observation (plus actions) and y is a future observation. Because the encoder is
trained too, the loss has a trivial minimiser: map everything to a constant. The two lineages differ in how they rule
that out.

| | V-JEPA lineage (I-JEPA, V-JEPA, V-JEPA 2) | LeJEPA lineage (LeJEPA, LeWM, LeVJEPA) |
|---|---|---|
| Target | EMA copy of the encoder, under `no_grad` (stop-gradient) | the same encoder, gradients flow into the target |
| Anti-collapse | training dynamics: the slow teacher cannot be dragged to a constant | an explicit loss term, SIGReg, which a collapsed embedding violates |
| Prediction task | masked latent prediction: context tokens → target-block tokens | LeWM: frames + actions at t → embedding at t + n_preds |
| Target processing | layer norm on the teacher's features; L1 (V-JEPA) or L2 (I-JEPA) | no teacher-side normalisation; MSE on the (projected) embeddings |
| Extra hyper-parameters | momentum schedule, teacher/student asymmetry | λ (about 0.09 in the LeWM reference config), number of projections |
| Exercises | wm04, wm05, wm06, wm07 | wm03, wm08 |

Around them: contrastive methods (CLIP, SimCLR; VL-JEPA uses a bidirectional InfoNCE to align with text) avoid
collapse with negatives (wm01). VICReg-style regularisers (VICReg; PLDM for planning) constrain the batch's variance and
covariance (wm02). SIGReg is the distributional version: it matches every 1-D projection of the embeddings to N(0, 1),
not only the first two moments.

### Collapse types

- **Complete collapse**: every input maps to (nearly) the same embedding. Per-dimension std → 0, mean pairwise
  cosine → 1, RankMe → 1. The prediction loss is then trivially zero.
- **Dimensional collapse**: embeddings vary, but only within a low-dimensional subspace. Per-dimension std can look
  healthy (one direction spread over every coordinate still gives std > 0 everywhere), but the covariance spectrum is
  concentrated and RankMe ≪ D. It wastes capacity and hurts downstream probes.

wm09 builds the diagnostics. In world models, compute them per time step, on both encoded and predicted latents.

### Anti-collapse toolbox

| Tool | Mechanism | Stops | Cost / caveat | Exercise |
|---|---|---|---|---|
| Contrastive InfoNCE | Log-sum-exp over negatives pushes all embeddings apart (a uniformity / entropy term) | Complete; partly dimensional | Needs many negatives → large or gathered batches (ds04) | wm01 |
| VICReg | Hinge on per-dimension std, plus decorrelation of dimensions | Complete (variance), dimensional (covariance) | O(D²) covariance; only first and second moments | wm02 |
| EMA target + stop-gradient | Asymmetric slow teacher; the student cannot move its own targets | Complete (dynamically) | Second network; momentum schedule; not a property of the loss | wm04, wm07 |
| SIGReg | Epps–Pulley test of each random 1-D projection against N(0, 1), via characteristic functions | Complete, dimensional and scale mismatch | A batch statistic: needs shared projections and reduced sums under DDP (ds05) | wm03, wm08 |

Two things to say out loud about SIGReg: the statistic is multiplied by the batch size N, so it is O(1) for Gaussian
embeddings and O(N) for collapsed ones, and λ is therefore tied to N. It is also a squared *mean* over samples, so DDP
must reduce the characteristic-function sums *before* squaring. Averaging per-rank statistics gives the wrong answer.

---

## Planning with a latent world model

Once the encoder `enc` and the action-conditioned predictor `f` are trained, planning happens entirely in latent
space:

```text
z_goal = enc(goal_observation)
loop (model predictive control, MPC):
    z0   = enc(current_observation)
    plan = argmin over a_{0:H-1} of  cost(f-rollout(z0, a), z_goal)       # CEM / MPPI / gradient
    execute plan[0] (or the first few actions), observe, replan
```

LeWM's reference cost is the squared distance between the **last** predicted embedding and the goal embedding (wm11).

**Optimisers.**
- **CEM** (wm11). Sample candidates from N(mean, std), roll them out, keep the `k` lowest-cost elites, refit mean and
  std, repeat. Keep candidate 0 equal to the current mean and put a floor under the std. Defaults in a common PushT
  setting: 300 samples, 30 elites, 30 iterations, horizon 5.
- **MPPI** (wm12). Replace hard elites with soft weights `softmax(−(cost − min cost) / temperature)` and average all
  samples. Usually the noise std stays fixed and the next plan is warm-started from the shifted previous one.
- **Gradient-based**. The rollout is differentiable (wm10), so you can run Adam on the action sequence. It is fast in
  smooth landscapes, prone to local minima, and exploits model errors readily. stable-worldmodel ships CEM, MPPI,
  iCEM, gradient and Lagrangian solvers.

**Constraints** (wm13), with c(z) ≤ 0 meaning feasible:
- *Penalty*: add `w · Σ relu(c)²`. Simple, but the weight must match the scale of the task cost.
- *Rejection / feasibility-first ranking*: any feasible sample beats any infeasible one, and infeasible samples are
  ranked by violation. Return a checked sample, because the mean of feasible samples can be infeasible when the
  feasible set is non-convex.
- *Augmented Lagrangian* (stable-worldmodel's `LagrangianSolver` form):
  `L = cost + Σ λᵢ cᵢ + ρ Σ max(0, cᵢ)²`, with the dual step `λ ← max(0, λ + ρ c)` and ρ growing between outer steps.
  The multipliers learn how hard each constraint pushes back.

**Epistemic costs** (wm14). A planner searches for low predicted cost, so it will find the places where the model is
wrong in its favour. Penalising ensemble disagreement (`+β·disagreement`) keeps plans where the model is trustworthy.
Rewarding it (`−β·disagreement`) drives exploration, which is the epistemic-value term of expected free energy in
active inference. State which sign you want and why.

**Practical traps.**
- A terminal-only cost is degenerate when H·A > D: many action sequences reach the same final latent. The first action
  of the plan is then poorly determined, so executing only that action and replanning makes the agent wander. The fixes
  are to execute the whole plan before replanning (as in the LeWM PushT evaluation config), add a running or effort
  cost, or warm-start (wm11, wm12).
- Open-loop error compounds with the horizon, while teacher-forced error does not (wm10). Keep horizons short and
  replan.

---

## Shape conventions used in this track

| Tensor | Shape | Where |
|---|---|---|
| Paired embeddings | `(B, D)` or `(N, D)` | wm01, wm02, wm09 |
| Sequence embeddings, batch-major | `emb (B, T, D)` | wm08 (encoder output), wm10 |
| Time-major input to SIGReg | `proj (T, B, D)` = `emb.transpose(0, 1)`; statistic averaged over the batch axis `-3` inside | wm03, wm08 |
| Tokens / patches | `x (B, N, D)`; index tensors `(B, n)` of token positions; gather with `idx[..., None].expand(-1, -1, D)` | wm05, wm06, wm07 |
| Patch grid index | flat index `r * W + c` on an H × W grid | wm06 |
| Planning candidates | `(B, S, H, A)`: environments × samples × horizon × action dim; costs `(B, S)`; plan `(B, H, A)` | wm11, wm12, wm13 |
| Ensemble predictions | `(K, N, D)`: members × batch × latent | wm14 |
| Dynamics / predictor call | `f(z (N, D), a (N, A)) -> (N, D)`; flatten `(B, S)` or `(B, H)` into N | wm10, wm11, wm12 |

Say the shape of every tensor as you write it. Most bugs in these exercises are an average over the wrong axis.

---

## Related tracks

- `09_distributed_scale`: ds04 (distributed InfoNCE with a differentiable all_gather) and ds05 (DDP-correct SIGReg)
  are the "now scale it" follow-ups to wm01 and wm03 / wm08.
- `04_architectures`: attention and transformer blocks, for the encoders and predictors used here.
- `06_uncertainty_reliability`: calibration and OoD scores, the other half of the epistemic-cost story in wm14.
