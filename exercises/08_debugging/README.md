# Track 08 · Debugging

A debugging round hands you a plausible-looking script and a symptom ("the loss is stuck", "the
model collapses", "eval is worse than train"), and asks you to find and fix the bugs while talking.
Interviewers are not grading luck. They grade **method**: a hypothesis for each symptom, the cheapest
experiment that confirms or kills it, and a fix you can justify.

Each exercise here is a short PyTorch or NumPy snippet with a stated number of planted bugs. The file in
`exercises/08_debugging/` contains the buggy code; fix it in place, without changing signatures or
hyper-parameters, until `python gym.py test <id>` passes. The docstring describes the intended
behaviour and what was observed, never the cause. Hints (`python gym.py hint <id>`) go from "where to
look" to "what is wrong"; the reference solution's Notes list every bug, its symptom, how to find it
methodically, and the fix.

**How to train with it.** Before reading the code line by line, spend two minutes writing down the
likely causes of each symptom (the table below helps). Then test the cheapest hypothesis first. Say
out loud what you expect each check to show. That habit is exactly what interviewers look for.

---

## A systematic method

Work from the outside in: make the failure reproducible, check the plumbing, then the maths.

1. **Reproduce with a fixed seed.** `torch.manual_seed(0)`, `np.random.default_rng(0)`, a tiny dataset,
   CPU, float32 (or float64 for gradient checks). A bug you cannot reproduce cannot be bisected.
   If results change between identical runs, that is itself the first bug to find (see the table).

2. **Check shapes and dtypes at every boundary.** Write the expected shape next to each line and
   assert it where tensors cross function boundaries. Use non-square test shapes (N=5, D=3, C=7) and
   batch size 1: broadcasting turns shape bugs into wrong numbers instead of errors (db01, db10).
   ```python
   assert pred.shape == y.shape, (pred.shape, y.shape)
   ```

3. **Check the loss at initialisation.** With C balanced classes and a small random init, cross-entropy
   starts near `log C` (0.69 for 2 classes, 2.30 for 10). Much higher: logits too large or labels wrong.
   Stuck exactly there: the model output does not reach the loss, or it is squashed (double softmax).
   For regression, the initial MSE is about var(y) plus the variance of the initial predictions.

4. **Overfit one small batch.** 8 to 32 examples, no regularisation, a few hundred steps: the training
   loss must go to about zero. If it does not, the bug is in the model, loss or optimiser step, not in
   the data scale or the hyper-parameters.

5. **Does every parameter get a gradient, and only those that should?** After `loss.backward()`:
   ```python
   for n, p in model.named_parameters():
       print(n, p.requires_grad, None if p.grad is None else p.grad.norm().item())
   ```
   `None` where you expected a gradient means a detach, a `.data`, a no_grad block or a
   non-differentiable op in between. A gradient where you expected none means a missing freeze or
   stop-gradient (db11). For any hand-written op, run `torch.autograd.gradcheck` in float64.

6. **Do parameters change after a step, by a sensible amount?** Clone before, compare after. No
   change: a missing `opt.step()` or parameters not in the optimiser. Frozen parameters that do change:
   the freeze did not work. A ratio `||update|| / ||weights||` around 1e-3 per step is typical for Adam.

7. **Check train/eval modes.** `model.train()` before training steps, `model.eval()` for evaluation
   (dropout off, BatchNorm uses running statistics). `torch.no_grad()` is not `eval()`. Snapshot the
   buffers around anything that "only reads" the model (db07); remember that EMA teachers and
   MC dropout need deliberate, partial mode settings (db06, db07).

8. **Compare with a reference implementation.** `F.scaled_dot_product_attention`, `F.cross_entropy`,
   `nn.MultiheadAttention`, `F.layer_norm`, `torch.logsumexp`, or a slow brute-force loop written from
   the definition (db02, db03, db09). Numerical agreement on random inputs catches bugs that no
   invariant does (for example a wrong scaling constant).

9. **Test invariants and limits.** Probabilities sum to one; a causal model's past does not depend on
   its future; a regulariser is small on data it should accept and large on data it should reject
   (db05); lam = 0 or 1, momentum = 0 or 1, T = 1, p = 0 recover known special cases (db06, db09).

10. **Bisect the pipeline.** Data -> preprocessing -> model -> loss -> optimiser -> evaluation. Replace
    one stage at a time by a trivially correct version (synthetic data with a known answer, a linear
    model, a reference loss) until the symptom disappears. Data whose values encode their provenance
    (`obs[e, t] = 100 * e + t`) make indexing and alignment bugs readable (db04).

11. **Look at the data.** Plot a few inputs with their targets, check label balance, check that
    augmentations did what you think, check value ranges after normalisation. Many "model" bugs are
    data bugs.

When you have found a bug, **turn the check that found it into a test** before fixing it, then fix,
then confirm the test passes. In an interview, say this sentence; it signals engineering maturity.

---

## Symptom -> likely causes

| Symptom | Likely causes, most common first | First checks |
|---|---|---|
| **Loss is nan / inf** | log of a probability that underflowed to 0 (`log(softmax)`, BCE via `sigmoid` then `log`); exp overflow without the max shift; division by a zero std or norm; learning rate too high (divergence, then overflow); NaN in the inputs (missing values, padding); fully masked attention rows (softmax over all -inf) | `torch.isfinite` on inputs first, then on each intermediate; `torch.autograd.set_detect_anomaly(True)`; log max abs logit per step; test losses on extreme inputs (db03, db05) |
| **Loss stuck at log C** | model output never reaches the loss (wrong tensor, detached); double softmax (softmax fed to `F.cross_entropy`); no `opt.step()` or parameters not in the optimiser; labels shuffled independently of inputs; learning rate 0 or effectively 0 | loss at init, overfit one batch, parameters change after a step, gradient norms (db01, db04) |
| **Accuracy near chance, loss moving** | accuracy computed with broadcasting ((N,) vs (N, 1)); argmax over the wrong axis; labels misaligned with inputs; evaluation on a different label mapping | assert shapes in the metric; compute the metric by hand on 4 examples; provenance data through the pipeline (db01, db04, db10) |
| **Train good, eval bad** | eval run in train mode (BatchNorm batch statistics, dropout on) or train run in eval mode; train/test preprocessing differ (normalisation statistics, tokenisation); leakage makes the validation number optimistic and the real test honest; overfitting | modes at every call site; one preprocessing function for both splits, fitted on train only; evaluate the same checkpoint twice and with batch size 1 (db04, db07) |
| **Representation collapse** (all embeddings alike; per-dimension std across the batch -> 0) | missing stop-gradient on the target branch; EMA teacher that tracks the student too closely (momentum reversed); anti-collapse regulariser averaging over the wrong axis or with the wrong scale; regulariser weight on the wrong term | log per-dimension std and effective rank next to the loss; unit-test the regulariser on Gaussian vs collapsed inputs; check that the teacher gets no gradient (db05, db06, db11) |
| **Slower learning after a refactor** | a scale changed (attention divided by d instead of sqrt d; loss sum vs mean; lr tied to batch size); softmax or normalisation over the wrong axis; a regulariser now weighted differently; weight decay applied to norms and biases; dropout or BatchNorm mode changed | diff old vs new on the same seeded batch, stage by stage, until outputs diverge; compare with a reference implementation (db02, db10) |
| **Results differ between runs** | seeds not set for every generator (Python, NumPy, torch, DataLoader workers); nondeterministic GPU kernels; data order depends on filesystem listing; state that leaks between runs (a model or buffer modified in place by an "evaluation") | seed everything, run twice on CPU with one worker, compare the first batch and the step-0 loss exactly; snapshot buffers around evaluation (db07) |
| **Too good to be true** (near-zero loss within an epoch) | target equals (part of) the input: off-by-one in windows, or the label leaked as a feature; test data inside the training set | print a few (input, target) pairs; check that the target is not a copy of the last input frame (db04) |
| **A model input has no effect** (predictions ignore actions or a modality) | inputs paired with the wrong targets (independent shuffles, action index shifted by one); the input detached or zeroed; its scale negligible compared with the others | shuffle that input across the batch: predictions must change; provenance data for alignment (db04, db05) |

---

## Exercises

| ID | Title | Difficulty | Min | What it trains |
|---|---|---|---|---|
| db01 | The Classifier That Won't Learn (3 bugs) | medium | 20 | canonical training loop, loss at init, (N,) vs (N, 1) metrics |
| db02 | Broken Attention (4 bugs) | medium | 25 | head split, scaling, softmax axis, masking; testing against SDPA and invariants |
| db03 | Numerically Unstable Losses (3 bugs) | medium | 20 | logsumexp trick, log-space losses, float32 overflow and underflow |
| db04 | A Leaky Data Pipeline (3 bugs) | medium | 25 | train/test leakage, paired shuffling, next-step window indexing |
| db05 | The Collapsing JEPA Run (4 bugs) | hard | 35 | SIGReg axes and projections, NaN actions, action/state alignment in a world model |
| db06 | EMA Teacher Gone Wrong (3 bugs) | medium | 20 | EMA momentum convention, BatchNorm buffers, update order |
| db07 | Wrong Modes: BatchNorm, Dropout and MC Dropout (3 bugs) | medium | 20 | train/eval modes, MC dropout done right, masked bugs |
| db08 | The CEM Planner That Never Converges (4 bugs) | medium | 30 | CEM elites, refit, independent noise, minimum std |
| db09 | GAE Off by One (3 bugs) | medium | 25 | descending loops, episode boundaries, value targets vs normalisation |
| db10 | Silent Broadcasting Bugs (3 bugs) | medium | 25 | broadcasting rules, reduction axes, keepdim, non-square tests |
| db11 | Gradients Leaking Where They Shouldn't (3 bugs) | medium | 25 | freezing, stop-gradient, `.data` and in-place ops vs autograd |
| db12 | Mixed Precision Gone Wrong (3 bugs) | hard | 30 | reduced precision, loss scaling, upcasting, clipping order |

Suggested order: db01, db10, db03, db02 (plumbing and numerics), then db07, db04, db11, db06
(training hygiene), then db09, db08, db05 (RL, planning and world models).

## Talking through a debugging round

1. Restate the intended behaviour and the symptom in one sentence each.
2. List two or three hypotheses, ranked by prior probability and cost to check.
3. Run the cheapest decisive check; say what you expect before you look.
4. Fix the root cause, not the symptom (clamping a probability is not a fix for `log(0)`).
5. Add the check as a test; mention what else the same class of bug could break.
6. If there are several bugs, expect them to interact: fixing one can reveal another (db07, db08,
   db11), so re-run the whole suite after every fix.
