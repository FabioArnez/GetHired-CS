# Track 06 · Uncertainty & reliability

This is your home field, so the aim here is fluency more than learning new ideas: write each metric or
method correctly in 15 to 30 minutes, state its conventions before you code, and name its pitfalls
before the interviewer does. Interviewers in model-safety and evaluation roles treat these as basic
literacy. A wrong tie convention, an off-by-one in a conformal quantile or an inverted sign on an
OoD score costs you more than a slow solution.

Each exercise's Notes (shown by `python gym.py solution unXX`) cover complexity, pitfalls and the
follow-up questions. This page gives the map, the precise definitions, and how the topics come up.

---

## 1. The map

```
                             what can go wrong with a prediction?
        ┌───────────────────────┬───────────┴───────────┬────────────────────────┐
  its probability is     the input is unlike     the model should       we need a guarantee,
  wrong (miscalibrated)  training (OoD / shift)  abstain (selective)    not a heuristic
        │                       │                       │                        │
  calibration: ECE,      detection scores +       risk-coverage,        conformal prediction:
  NLL, Brier;            AUROC / AUPR / FPR@95    AURC, failure AUROC   sets / intervals with
  temperature scaling    (un03, un07)             (un11)                 coverage (un08, un09)
  (un01, un02);
  regression: PIT,
  ENCE, recalibration
  (un14, un15)
        └───────────────────────┴───────────┬───────────┴────────────────────────┘
                     where does the uncertainty come from? epistemic vs aleatoric
                     (un04 entropy / MI, un05 MC dropout, un06 deep ensembles)
                                            │
                     does it survive deployment? robustness to compression
                     (un12 fake quantisation / STE / SQNR, un13 spectral view of the noise)
                                            │
                     is the difference real? statistics of evaluation (un10)
```

### Calibration (un01, un02)

* **Top-label calibration:** P(Ŷ = Y | conf = c) = c, where conf is the maximum softmax
  probability. **Classwise** calibration asks the same of every class probability (one-vs-rest), and
  **canonical** calibration asks it of the whole vector. The three are increasingly hard to estimate.
* **ECE** = Σ_b (n_b / n) · |acc_b − conf_b| over equal-width bins; **MCE** = max_b |acc_b − conf_b|.
  State the bin convention (here (lo, hi], with 0 in the first bin) and say that empty bins are skipped.
* **Proper scoring rules** (NLL, Brier) are minimised only by the true distribution. ECE is not proper:
  a model that always predicts its average accuracy has ECE = 0. Always report ECE next to accuracy and NLL.
* **Pitfalls:**
  * *Binning bias* pulls both ways. Finite samples push ECE up (a perfect model has ECE > 0 on 100
    samples). Binning pushes it down, because over- and under-confidence inside one bin cancel.
  * Equal-width bins are nearly empty for confident networks. Use equal-mass bins, or a debiased estimator.
  * Temperature scaling fits one scalar on held-out data. It cannot change accuracy, and it does not
    survive dataset shift.

### Regression calibration (un14, un15)

* The model predicts a distribution F_x (here N(μ, σ²)). The **PIT** u = F_x(y) is Uniform(0, 1) when
  F_x is right.
* **Quantile calibration** (Kuleshov et al. 2018): P(u ≤ p) = p for every p. Quantile ECE =
  mean_j |observed_j − p_j| over a grid of levels, where observed_j = fraction of PITs ≤ p_j.
  It is **marginal over x**: if σ is shuffled across samples, the score is close to 0.
* **Variance calibration** (Levi et al. 2019): E[(y − μ)² | σ] = σ². **ENCE** compares RMV and RMSE in
  equal-mass σ-bins. It sees only second moments, so heavy-tailed noise with the right variance passes it.
  Neither check implies the other, so report both, plus NLL or CRPS and the mean σ (sharpness).
* **Reading the curve:** an over-confident model gives an S-shape and a U-shaped PIT histogram. An
  under-confident one gives the opposite S and a hump-shaped histogram. A biased mean shifts the curve.
* **Recalibration on held-out data:**
  * **σ-scaling** is temperature scaling for regression: s² = mean(((y − μ)/σ)²), in closed form. It fixes a
    global scale error only. Under heavy tails it matches the variance and can worsen quantile ECE.
  * **Quantile recalibration** maps u through the empirical CDF of the calibration PITs. Kuleshov's isotonic
    step changes nothing here, because those pairs are already monotone. It fixes the shape. For a
    location-scale model it is the same as using the empirical quantiles of the standardised residuals,
    which is normalised conformal without the finite-sample index.
* **Pitfall:** both methods give marginal calibration only. Neither can make an uninformative σ informative.
  Coverage on the noisiest slice stays wrong.

### OoD and shift detection (un03, un07)

* A **detector** is a score s(x); only the ranking matters for threshold-free metrics.
  *Logit-based* scores (MSP, energy −T·logsumexp(z/T), MaxLogit) see only the output. *Feature-space*
  scores (Mahalanobis with a tied covariance, kNN, latent-entropy scores) use the geometry of the
  representation and usually do better on near-OoD and covariate shift.
* **AUROC** = P(s(positive) > s(negative)), with ties counted 1/2. It does not depend on prevalence
  or on which set you call positive (swap the sets and negate the score: same number).
* **AUPR** depends on prevalence: a random scorer gets AP ≈ prevalence. **AUPR-In** takes ID as
  positive, **AUPR-Out** takes OoD as positive. With unequal set sizes they differ a lot, so report both
  or name the one you use.
* **FPR@95%TPR** (ODIN convention): with ID as positive, it is the fraction of OoD inputs accepted when
  95% of ID inputs are accepted. Some papers flip the roles and keep the name. Read the footnote.
* **Pitfalls:**
  * Sign conventions. Write "higher = more OoD" and convert every score to it.
  * Ties. Quantised or verbalised confidences produce large tie groups.
  * Near-OoD and far-OoD results must be reported separately.
  * Tuning the detector on the test OoD set is test-set leakage.

### Selective prediction (un11)

* Keep the k most confident predictions: coverage = k/n, and selective risk = mean loss on the kept set.
  **AURC** is the mean risk over coverages. **E-AURC** subtracts the oracle's AURC, which is
  r + (1 − r) ln(1 − r) for error rate r.
* **Pitfall:** AURC mixes accuracy with ranking quality, so a more accurate model can win with a worse
  confidence. To compare classifiers, also report the failure-detection AUROC (errors as positives) and
  an operating point (for example, risk at 80% coverage).

### Conformal prediction (un08, un09)

* **Split conformal:** compute a nonconformity score on n calibration points and set
  q̂ = the k-th smallest score, with **k = ⌈(n + 1)(1 − α)⌉** (q̂ = ∞ if k > n). The prediction set is
  {y : s(x, y) ≤ q̂}.
  * `np.quantile(scores, k/n, method="higher")` returns the (k+1)-th smallest when k < n. That is still
    valid but not the textbook q̂. `method="inverted_cdf"` returns the k-th smallest.
* **Guarantee:** P(Y_test ∈ C(X_test)) ≥ 1 − α when the calibration and test points are
  **exchangeable**. For continuous scores the coverage is also ≤ 1 − α + 1/(n + 1).
* **Coverage is marginal, not conditional.** It holds on average over x and over the calibration draw,
  so a hard subgroup can be under-covered while the average is exact. Mondrian (group-wise) conformal
  helps for known groups. Exact conditional coverage is impossible without assumptions.
* **LAC** (s = 1 − p_y) gives the smallest sets on average but can return empty sets. **APS** (the mass
  ranked at or above y) adapts set size to difficulty. The randomised variants give exact coverage.
* **Multi-step rollouts:** the whole trajectory is the exchangeable unit. Per-horizon radii give
  per-step coverage. Joint coverage needs Bonferroni (α/H), or a single max-over-horizons normalised score.

### Epistemic vs aleatoric uncertainty (un04, un05, un06)

* **Classification:** H[E_θ p] (total) = E_θ H[p] (aleatoric) + I(y; θ | x) (epistemic, the BALD score).
* **Regression:** the law of total variance for the uniform mixture. Var = E_m[σ²_m] (aleatoric) +
  Var_m[μ_m] (epistemic), where Var_m divides by M.
* **Methods:**
  * Deep ensembles are the strong baseline.
  * MC dropout is cheap but under-dispersed. Use `eval()` and then re-enable only the dropout layers;
    never call `train()`, because it switches BatchNorm to batch statistics.
  * Heteroscedastic heads predict the aleatoric part.
* **Caveats:**
  * With 5 members, MI is a biased plug-in estimate.
  * The additive split is contested (Wimmer et al. 2023).
  * "Aleatoric" is relative to the input representation.
  * For LLMs, semantic entropy replaces token entropy for hallucination detection.

### Robustness to compression (un12, un13)

* **Affine quantisation:** x ≈ (q − z)·s with q ∈ [0, 2^b − 1]. The range must include 0.
* Per-channel scales protect channels with a small range. Aggregate SQNR hides the damage per channel.
* **SQNR** = 10 log10(Σx² / Σ(x − x_q)²), which gives about 6.02 dB per bit for full-range uniform data.
* **Straight-through estimator (STE):** the forward pass uses the quantised value, the backward pass
  uses the identity. The clipped STE zeroes the gradient outside the range.
* **Spectral view:** rounding noise is roughly white, so SQNR_k = λ_k / σ_q² follows the eigen-spectrum,
  and quantisation acts as a low-pass filter on the representation.
* After quantising, measure more than accuracy: also calibration (ECE, NLL), OoD AUROC and selective risk.

### Statistics of evaluation (un10)

* Report an interval, not only a point estimate:
  * a percentile bootstrap for most statistics;
  * a Wilson interval for one proportion (Wald breaks near 0 and 1);
  * a paired bootstrap when two methods run on the same episodes.
* **Budget:** the half-width is about z·√(p(1 − p)/n). ±5% at 95% needs 385 episodes, and halving the
  width costs 4× the episodes.
* **In RL and world models,** resample training seeds (the top level of the hierarchy), not episodes
  (rliable: IQM with a stratified bootstrap).

---

## 2. Metric cheat-sheet

| Metric | Definition (as used in this track) | Baseline / range | Classic pitfall |
|---|---|---|---|
| ECE | Σ_b (n_b/n)·\|acc_b − conf_b\|, equal-width (lo, hi] bins | 0 (perfect) … 1 | biased up on small n; not a proper score |
| NLL | −mean log p(y_i \| x_i) | log C for uniform | dominated by a few confident mistakes |
| Quantile ECE (regression) | mean_j \|P̂(u ≤ p_j) − p_j\|, u = F_x(y), p_j = j/(M+1) | 0 (perfect) … 0.5 | marginal: blind to an uninformative σ |
| ENCE | mean_b \|RMV_b − RMSE_b\| / RMV_b, equal-mass σ-bins | 0 (perfect); ≈ 1 if σ is half the noise | second moments only; noisy with few points per bin |
| AUROC | P(s⁺ > s⁻) + ½ P(tie) | 0.5 random, 1 perfect | tie handling; "which set is positive" does not matter |
| AUPR (AP) | Σ_j (R_j − R_{j−1})·P_j at unique thresholds | prevalence of positives | AUPR-In ≠ AUPR-Out; trapezoidal PR area is optimistic |
| FPR@95%TPR | FPR at the highest threshold with TPR ≥ 0.95 (ID positive) | ≈ 0.95 random, 0 perfect | papers swap ID/OoD roles under the same name |
| AURC | mean over k of selective risk at coverage k/n | error rate for a random ranking | mixes accuracy with ranking quality: use E-AURC too |
| Coverage | P(y ∈ C(x)) | target 1 − α | marginal, not conditional; needs exchangeability |
| Set size | mean \|C(x)\| | 1 for a perfect model | the utility side of conformal: report it with coverage |
| MI (BALD) | H[E p] − E H[p] | 0 … min(log C, log S) | biased with few samples; the split is debated |
| SQNR | 10 log10(Σx² / Σ(x − x_q)²) | ≈ 6.02 dB per bit (uniform data) | aggregate hides per-channel / per-direction damage |

---

## 3. How these topics come up in interviews

These are typical formats, not claims about any particular company.

* **Live coding (15–30 min).** "Implement ECE", "AUROC without sklearn", "the conformal quantile",
  "temperature scaling", "MC dropout inference". The traps are in the conventions. That is what un01–un12
  train.
* **Evaluation design.** "How would you check that this model knows when it does not know?" Structure
  your answer in this order:
  1. the failure event you care about (error, OoD input, hallucination);
  2. the score;
  3. the threshold-free metric and an operating point;
  4. the shift splits (near vs far, covariate vs semantic);
  5. confidence intervals over seeds and episodes;
  6. what would change your mind.
* **Guarantees for safety cases.** "Can you bound the error rate at deployment?" Conformal prediction and
  conformal risk control cover this. Say what they assume (exchangeability) and what they do not give
  (conditional coverage, validity under shift).
* **Research deep dive.** Expect probing of your own results. Common angles: OoD and hallucination detectors (why feature
  space, how evaluated, how an adaptive adversary would break them), quantisation (the spectral argument of un13
  and its limits), and uncertainty for world models (calibrated imagination, un09).
* **World-model / robotics labs.** Uncertainty-aware planning: ensembles of dynamics models
  (disagreement as a penalty or an exploration bonus), conformal tubes around imagined rollouts, and
  safe fallbacks.
* **LLM labs.** Calibration of verbalised versus token probabilities, semantic entropy, abstention, and
  what quantised deployment does to calibration and refusal behaviour.

---

## 4. Exercises

| ID | Title | Level | Min | Framework | Core idea |
|---|---|---|---|---|---|
| un01 | Expected Calibration Error and Reliability Bins | easy | 20 | NumPy | (lo, hi] bins, bincount, skip empty bins |
| un02 | Temperature Scaling | medium | 25 | PyTorch | fit log T by NLL with an LBFGS closure |
| un03 | AUROC, AUPR and FPR@95%TPR from Scratch | medium | 30 | NumPy | tie groups = thresholds; trapezoid = Mann–Whitney |
| un04 | Predictive Entropy and Mutual Information | medium | 20 | NumPy | H[E p] − E H[p], 0 log 0, clip at 0 |
| un05 | MC Dropout Inference | medium | 20 | PyTorch | eval() then dropout-only train(); no_grad |
| un06 | Deep Ensembles with Heteroscedastic Gaussian Heads | medium | 35 | PyTorch | Gaussian NLL; law of total variance |
| un07 | OoD Scores: MSP, Energy, Mahalanobis | medium | 30 | NumPy | stable logsumexp; tied covariance; Cholesky solves |
| un08 | Split Conformal Classification (LAC and APS) | medium | 30 | NumPy | k = ⌈(n+1)(1−α)⌉; score ≤ q̂ sets |
| un09 | Conformal Intervals for Multi-Step Rollouts | medium | 30 | NumPy | per-horizon quantiles; Bonferroni for joint coverage |
| un10 | Bootstrap Confidence Intervals and Seed Budgets | medium | 25 | NumPy | vectorised resampling; pairing; Wilson; n for a width |
| un11 | Selective Prediction: Risk–Coverage Curve and AURC | medium | 20 | NumPy | sort + cumsum; expected risk inside tie groups |
| un12 | Fake Quantisation, SQNR and the Straight-Through Estimator | medium | 30 | PyTorch | scale/zero-point; per-channel; clipped STE |
| un13 | A Spectral View of Quantisation Noise | hard | 30 | NumPy | project signal and noise on the PCs; SQNR_k decays |
| un14 | Regression Calibration: PIT, Quantile ECE and ENCE | medium | 25 | PyTorch | PIT = Φ(z); searchsorted counts; equal-mass σ-bins |
| un15 | Recalibrating Regression: Sigma Scaling and Quantile Recalibration | medium | 30 | PyTorch | s² = mean(z²); empirical CDF of PITs; marginal ≠ conditional |

**Suggested order:**

1. un01 → un03 → un11: metrics first, since everything else is evaluated with them.
   un02, then un14 → un15: calibration and recalibration, classification first, then regression.
2. un04 → un05 → un06: sources of uncertainty.
3. un07: detectors, fed into un03.
4. un08 → un09: guarantees.
5. un10: the statistics you wrap around every result.
6. un12 → un13: compression.

**Practice protocol:**

1. Before typing, say out loud the definition, the conventions (bins, ties, positive class, quantile
   index) and the complexity.
2. Code against the clock.
3. Read the Notes, and answer the follow-ups aloud in under a minute each.

On a redo (`gym.py review`), aim for about 70% of the listed time.
