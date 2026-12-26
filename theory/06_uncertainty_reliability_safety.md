# Uncertainty, Reliability and Safety

Uncertainty quantification, calibration, OoD detection, conformal prediction, shift, adversarial robustness, LLM hallucination detection, quantisation effects, and how all of it feeds an assurance argument.
For safety roles, every method answer should end with "and here is how it fails, and how I would test that".

## Kinds of uncertainty

### Q1. Distinguish aleatoric and epistemic uncertainty, and show how predictive entropy decomposes. `[core]`

<details><summary>Answer</summary>

Aleatoric uncertainty is noise inherent in the data (irreducible for a given input representation); epistemic uncertainty is the model's lack of knowledge, which more data can reduce.
With a posterior (or ensemble) over parameters $\theta$:

$$\underbrace{H\big[\mathbb E_\theta p(y\mid x,\theta)\big]}_{\text{total}} = \underbrace{\mathbb E_\theta H\big[p(y\mid x,\theta)\big]}_{\text{aleatoric}} + \underbrace{I(y;\theta\mid x,D)}_{\text{epistemic}}.$$

The mutual information (BALD) is high when members are individually confident but disagree. Examples: a blurred digit that is truly ambiguous (aleatoric); an input from an unseen sensor (epistemic).

*Practise: un04*

</details>

### Q2. How do you model aleatoric uncertainty in regression, and how does an ensemble separate the two kinds? `[core]`

<details><summary>Answer</summary>

Predict a mean and a variance per input and train with the heteroscedastic Gaussian NLL $\frac12\log\sigma^2(x) + \frac{(y-\mu(x))^2}{2\sigma^2(x)}$.
For an ensemble of $M$ such models, treat the prediction as a uniform mixture: mean $\bar\mu = \frac1M\sum_m\mu_m$, variance $\frac1M\sum_m\sigma_m^2$ (aleatoric) $+\ \frac1M\sum_m(\mu_m - \bar\mu)^2$ (epistemic), by the law of total variance.
Pitfall: the NLL gradient on the mean is scaled by $1/\sigma^2$, so the model can "give up" on hard regions by inflating $\sigma^2$; remedies include weighting the loss by a stop-gradient power of $\sigma^2$ ($\beta$-NLL) or warm-starting the mean with MSE.

*Practise: un06*

</details>

### Q3. Is the aleatoric/epistemic split well defined in practice? `[deep]`

<details><summary>Answer</summary>

Only relative to a model class and an approximate posterior, so treat it as a useful heuristic, not ground truth.
- The decomposition depends on how good the posterior approximation is: ensembles and MC dropout capture limited modes, so the epistemic term can be badly underestimated far from the data.
- What counts as aleatoric depends on the input representation: more sensors or context can turn "noise" into predictable signal.
- Entropy-based decompositions have known theoretical criticisms (e.g. the terms are not independent measures and can behave counter-intuitively), and variance-based alternatives exist.
- OoD inputs can produce high aleatoric estimates instead of high epistemic ones, because the aleatoric head is itself extrapolating.

</details>

## Calibration

### Q4. What does it mean for a classifier to be calibrated? `[core]`

<details><summary>Answer</summary>

Its confidence matches its accuracy: among all predictions made with confidence $p$, a fraction $p$ are correct, $P(Y = \hat Y\mid\hat P = p) = p$ for all $p$ (top-label or confidence calibration).
Stronger notions: class-wise calibration (each class's predicted probability is calibrated) and canonical (full-vector) calibration, $P(Y = k\mid\hat{\mathbf p} = \mathbf p) = p_k$ for all $k$.
Calibration is separate from discrimination: a model predicting the base rate for everyone is calibrated but useless; a perfect ranker can be badly calibrated.

</details>

### Q5. How is ECE computed, and what are its biases and failure modes? `[core]`

<details><summary>Answer</summary>

Bin predictions by confidence and average the gap between accuracy and mean confidence per bin, weighted by bin size: $\operatorname{ECE} = \sum_b\frac{\lvert B_b\rvert}{n}\big\lvert\operatorname{acc}(B_b) - \operatorname{conf}(B_b)\big\rvert$.
Problems:
- Estimator bias: the absolute value of noisy per-bin estimates is positive in expectation, so even a perfectly calibrated model gets a positive ECE, larger with fewer samples per bin.
- Binning choices change the number (equal-width bins leave most mass in the top bin for confident models; equal-mass bins are more stable).
- Top-label only: ignores the other class probabilities.
- Gameable: constant predictions equal to the overall accuracy give zero ECE.
- Not a proper scoring rule: lower ECE does not mean a better model.
Better practice: reliability diagrams with bootstrap confidence intervals, equal-mass or debiased estimators, report NLL/Brier alongside, and evaluate per slice and under shift.

*Practise: un01, un10*

</details>

### Q6. Why are modern neural networks often miscalibrated? `[core]`

<details><summary>Answer</summary>

Mainly overconfidence from continuing to minimise NLL on the training set after accuracy saturates: the easiest way to lower NLL on correctly classified training points is to scale up logits, and this does not generalise.
Factors reported to matter: model capacity, weak weight decay, training length, normalisation choices, data augmentation and label smoothing. Calibration depends strongly on architecture and training recipe; some modern architectures trained at scale are reported to be reasonably well calibrated in distribution, so do not assume "all nets are overconfident", and measure it.
Under distribution shift, almost all models become less calibrated.

</details>

### Q7. How does temperature scaling work, and what are the alternatives? `[core]`

<details><summary>Answer</summary>

Divide all logits by a single scalar $T > 0$ fitted by minimising NLL on a held-out calibration set; $T > 1$ softens overconfident predictions.
- One parameter, so hard to overfit; the argmax is unchanged, so accuracy is unchanged; NLL is convex in $1/T$.
- Alternatives: vector or matrix scaling (more parameters, can overfit), Platt scaling (binary logistic on the score), histogram binning, isotonic regression (non-parametric, needs more data), Dirichlet calibration.
- Limits: one global $T$ cannot fix confidence-dependent or class-dependent miscalibration, and a $T$ fitted in distribution does not transfer under shift. Refit after any change to the model (fine-tuning, quantisation).

*Practise: un02*

</details>

### Q8. What is a proper scoring rule? Give examples. `[core]`

<details><summary>Answer</summary>

A score $S(p, y)$ (lower is better) is proper if, when outcomes follow $q$, the expected score $\mathbb E_{y\sim q}S(p,y)$ is minimised by reporting $p = q$; strictly proper if $q$ is the unique minimiser. Proper scores reward honest probabilities.
- Log score (NLL): $-\log p_y$; strictly proper and local.
- Brier score: $\sum_k(p_k - \mathbb 1[y = k])^2$; strictly proper and bounded. Murphy's decomposition: reliability (calibration error) $-$ resolution $+$ uncertainty (base-rate entropy-like term).
- CRPS for continuous predictive distributions: $\int(F(z) - \mathbb 1[y\le z])^2dz$; proper, reduces to absolute error for a point forecast.
- Not proper: accuracy, ECE, AUROC.

</details>

### Q9. NLL versus Brier: when do they disagree and which should you report? `[deep]`

<details><summary>Answer</summary>

Report both; they weight errors differently.
- NLL is unbounded: a single confident mistake ($p_y\approx0$) dominates, so NLL is sensitive to label noise and rare catastrophic errors, which is useful when those matter.
- Brier is bounded and less sensitive to extreme errors; it behaves more like a squared error on probabilities and is dominated by the bulk.
- NLL depends only on the probability assigned to the true class; Brier also penalises how the remaining mass is spread.
- Model rankings under the two can differ, especially under shift, where NLL is more affected by overconfident errors.

</details>

## Bayesian and ensemble methods

### Q10. How does MC dropout estimate uncertainty, and what are its limitations? `[core]`

<details><summary>Answer</summary>

Keep dropout active at test time, run $T$ stochastic forward passes, and average the predictive distributions; the spread (or mutual information across passes) estimates epistemic uncertainty. It is interpreted as approximate variational inference with a particular (Bernoulli) variational family.
Limitations: uncertainty quality depends on the dropout rate, which is chosen for accuracy rather than calibrated; samples are highly correlated, so it often underestimates epistemic uncertainty far from the data; $T$ passes multiply inference cost; networks with few dropout layers yield little diversity. For detectors, samples must be associated (boxes clustered) across passes before aggregating.

*Practise: un05*

</details>

### Q11. Why are deep ensembles such a strong baseline? `[core]`

<details><summary>Answer</summary>

Independently trained networks (different random initialisations and data order) converge to different modes of the loss landscape, i.e. functionally different solutions; averaging their predictive distributions improves accuracy, NLL, calibration and OoD detection, and degrades more gracefully under shift than most single-model methods.
- Recipe: $M$ (often 5) members, average probabilities (not logits, if you want mixture uncertainty), measure disagreement via mutual information or variance.
- Cost: $M\times$ training and inference. Cheaper variants: snapshot ensembles, BatchEnsemble, multi-head or multi-input-multi-output models, last-layer ensembles; these usually lose some diversity.
- Failure mode: members can agree confidently on OoD inputs that share spurious features with the training data.

*Practise: un06*

</details>

### Q12. Why are Bayesian neural networks hard, and what is the cold posterior effect? `[core]`

<details><summary>Answer</summary>

The posterior over millions of weights is intractable, highly multimodal and has symmetries; exact inference (HMC) is extremely expensive and approximate inference trades faithfulness for cost.
- Mean-field variational inference: tractable but tends to underfit and underestimate uncertainty (reverse-KL mode-seeking, factorised covariance).
- Scalable approximations: MC dropout, SWAG (Gaussian fitted to the SGD trajectory), Laplace, ensembles (which approximate several modes).
- Cold posterior effect: tempering the posterior ($p(\theta\mid D)^{1/T}$ with $T < 1$) often improves predictive performance, suggesting misspecified priors or likelihoods (e.g. data augmentation breaking the i.i.d. likelihood); this is an active research topic.

</details>

### Q13. What is the Laplace approximation, and how is it used for neural networks? `[core]`

<details><summary>Answer</summary>

Fit a Gaussian at the MAP estimate with precision equal to the Hessian of the negative log posterior: $q(\theta) = \mathcal N\big(\theta_{\text{MAP}}, H^{-1}\big)$, from a second-order Taylor expansion of the log posterior.
- Post hoc: train normally, then estimate curvature; no change to training.
- Scalable approximations: generalised Gauss–Newton or Fisher instead of the exact Hessian (PSD), diagonal or Kronecker-factored (K-FAC) structure, or Laplace on the last layer only.
- Predictions: sampling from $q$ can be poor; linearising the network around $\theta_{\text{MAP}}$ gives a Gaussian over logits, then use a probit-style approximation for class probabilities.
- The prior precision must be tuned (e.g. by marginal likelihood), otherwise uncertainty is badly scaled.

</details>

### Q14. What are single-pass deterministic uncertainty methods, and what are their caveats? `[deep]`

<details><summary>Answer</summary>

Methods that estimate uncertainty from one forward pass by making the model distance-aware in feature space.
- Feature-space density: fit a class-conditional Gaussian mixture on penultimate features and use the density as an epistemic score (DDU-style), with softmax entropy for aleatoric uncertainty.
- Distance-aware output layers: RBF heads (DUQ) or a Gaussian-process output layer (SNGP), combined with spectral normalisation so the feature extractor approximately preserves input distances (bi-Lipschitz), preventing distant inputs from collapsing onto training features.
- Evidential deep learning (predicting Dirichlet parameters): cheap, but its epistemic estimates have been criticised on theoretical and empirical grounds; be cautious.
Caveat: all rely on the feature space reflecting semantic distance; without regularisation (feature collapse), OoD inputs can land in dense ID regions.

</details>

### Q15. Deep ensembles, MC dropout, Laplace or evidential methods: which scales to a 7B vision-language model? `[deep]`

<details><summary>Answer</summary>

*Constructed practice question.*

At 7B the binding constraint is cost: a full deep ensemble multiplies training and serving cost by $M$, so use approximations that share the pretrained backbone, and validate them against a small reference ensemble where affordable.
- Deep ensembles: the strongest baseline for calibration and OoD, but $M$ full fine-tunes and $M\times$ memory. Affordable variants: ensembles of LoRA adapters or heads on a frozen backbone (diversity then comes only from the adapters).
- MC dropout: many LLMs are pretrained without dropout, so switching it on at test time changes the model; $T$ passes multiply inference cost; diversity is weak.
- Laplace: last-layer or LoRA-subspace Laplace with K-FAC or diagonal curvature is post hoc and cheap, but the posterior covers only a small subspace and the prior precision must be tuned.
- Evidential (Dirichlet) heads: a single pass, but the epistemic interpretation is contested and results depend on the regulariser.
- Sampling-based semantic uncertainty for generated text (semantic entropy): black-box, but $K\times$ generation cost.
- Single-pass feature-space scores (Mahalanobis or kNN on hidden states) or trained correctness probes: the cheapest at inference.
Choose by the decision the score serves: for abstaining on answers, calibrated probes or semantic entropy evaluated with risk–coverage curves (AURC); for OoD inputs, feature-space scores. Validate against a small ensemble and under shift, and re-check after quantisation.

*Practise: un05, un06, un11*

</details>

## Out-of-distribution detection

### Q16. How is OoD detection set up, and what is the difference between near and far OoD? `[core]`

<details><summary>Answer</summary>

Train on in-distribution (ID) data only; at test time score each input so that OoD inputs (from classes or domains not seen in training) receive higher novelty scores, then threshold.
- Semantic shift: new classes (the detector should flag them). Covariate shift: same classes, different appearance (sometimes the model should generalise, not flag).
- Far OoD (e.g. noise, a different dataset) is easy; near OoD (fine-grained unseen classes, same sensor and background) is hard and more realistic.
- Evaluation uses ID versus OoD test sets and threshold-free metrics (AUROC, AUPR, FPR at 95% TPR). Results depend heavily on the chosen OoD datasets, so a threat model or operational design domain is needed to define what "OoD" means for a system.

</details>

### Q17. Describe the output-based OoD scores: MSP, max logit, energy and ODIN. `[core]`

<details><summary>Answer</summary>

- MSP: the maximum softmax probability; the classic baseline.
- Max logit: $\max_kf_k(x)$; avoids the softmax's normalisation, often better with many classes.
- Energy: $E(x) = -T\log\sum_ke^{f_k(x)/T}$; use $-E(x)$ (a smooth maximum of the logits) as the ID score. Unlike MSP it is not normalised away by the softmax, so it retains the logits' magnitude, which tends to be larger for ID data.
- ODIN: temperature-scale the softmax with a large $T$ and perturb the input by a small gradient step that increases the maximum softmax score; ID inputs respond more than OoD inputs. Needs gradients at test time and tuning (originally with OoD data).
- Activation shaping (e.g. clipping large penultimate activations, as in ReAct) often improves these scores.

*Practise: un07*

</details>

### Q18. How does the Mahalanobis OoD detector work? `[core]`

<details><summary>Answer</summary>

Fit class-conditional Gaussians to penultimate (or intermediate) features with a shared covariance (as in LDA), then score an input by its minimum Mahalanobis distance to any class mean: $\min_k(f(x) - \mu_k)^\top\Sigma^{-1}(f(x) - \mu_k)$.
- Uses information in the feature space that the softmax discards; strong for far OoD.
- Variants: combine several layers; relative Mahalanobis (subtract the distance under a single class-agnostic Gaussian) to improve near-OoD detection.
- Failure modes: features are not Gaussian, the covariance is ill-conditioned in high dimension (shrinkage needed), and feature collapse can map OoD inputs close to class means.

*Practise: un07*

</details>

### Q19. How does kNN-based OoD detection work, and why use it? `[core]`

<details><summary>Answer</summary>

Score an input by the distance from its (L2-normalised) feature to its $k$-th nearest neighbour among training features; large distance means OoD.
- Non-parametric: no Gaussian or class-structure assumptions, works with self-supervised features and without labels.
- Normalisation of features matters a lot; $k$ and the reference set size trade robustness against cost.
- Cost: store a feature bank and search it (approximate nearest-neighbour indices); on embedded hardware, subsample or distil the bank (e.g. cluster centroids).

</details>

### Q20. Why can output-based detectors miss OoD inputs that feature-based detectors catch? `[deep]`

<details><summary>Answer</summary>

The classifier's logits are a projection of the features onto a few class directions; any feature change orthogonal to those directions is invisible to the softmax, so an OoD input can produce a confident logit pattern while its features are far from the training data.
Feature-based scores (Mahalanobis, kNN, density) see the full feature vector, but they depend on the feature extractor preserving distances: without distance-awareness (e.g. spectral normalisation), training can collapse OoD inputs onto ID feature regions ("feature collapse"), and then nothing downstream can detect them.
Practical conclusion: combine an output score with a feature-space score, and choose layers empirically, because the best layer differs across shift types.

</details>

### Q21. Define AUROC, AUPR-In/Out and FPR at 95% TPR for OoD detection. `[core]`

<details><summary>Answer</summary>

- AUROC: probability that a random OoD input receives a higher novelty score than a random ID input; threshold-free and insensitive to the ID:OoD ratio.
- AUPR: area under the precision–recall curve, with either ID (AUPR-In) or OoD (AUPR-Out) as the positive class; depends on the ratio, so report it and the convention.
- FPR@95TPR: the fraction of OoD inputs accepted as ID when the threshold keeps 95% of ID inputs; reflects a realistic operating point where ID performance must be preserved. (Conventions vary on which class counts as positive; state yours.)
For deployment, also report the operating point chosen on validation data and its false-alarm rate per hour of operation.

*Practise: un03*

</details>

### Q22. What makes OoD detection for object detectors harder than for classifiers? `[core]`

<details><summary>Answer</summary>

Decisions are per instance, not per image, and the detector has a background class that absorbs much of what it does not recognise.
- Unknown objects are either suppressed as background (missed entirely, no box to score) or detected as a known class with high confidence; the image-level approach of scoring one output does not apply.
- Scores must be computed per box from RoI or query features, or from latent representations of the backbone and head; they interact with non-maximum suppression and score thresholds.
- Evaluation needs open-set detection metrics that count unknown objects detected as known classes (e.g. absolute open-set error, wilderness impact) and recall of unknowns, besides ID mAP.
- Methods: per-box energy or entropy scores, feature-distance scores on instance features, synthesis of virtual outliers in feature space during training (VOS-style), uncertainty from sampling-based detectors.
Be ready to describe your own method's design choices: which features, which score, how you evaluate on real unknowns rather than synthetic ones.

</details>

### Q23. How do you estimate and evaluate uncertainty in object detection? `[deep]`

<details><summary>Answer</summary>

Two outputs need uncertainty: the class distribution and the box coordinates.
- Box aleatoric uncertainty: predict a variance per coordinate and train with a Gaussian (or Laplace) NLL.
- Epistemic: MC dropout or ensembles, with association of boxes across samples (clustering by IoU) before computing spread; or feature-based scores.
- Calibration: detection confidence should match precision at a given IoU threshold, which can be made position- and size-dependent (detection-specific calibration errors), and depends on the IoU criterion chosen.
- Probabilistic detection metrics score both the category and spatial distributions; report them alongside mAP.

</details>

### Q24. What is outlier exposure, and what are its risks? `[deep]`

<details><summary>Answer</summary>

Train with an auxiliary dataset of outliers and add a loss that pushes predictions on them towards uniform (or their energy above a margin), teaching the model a boundary around the ID data.
It usually improves OoD benchmarks substantially. Risks: the model learns to reject the specific outlier distribution rather than novelty in general, so benchmark gains can overstate real-world gains; test OoD sets can overlap with the auxiliary set (leakage); ID accuracy or calibration can shift. Synthetic outliers (in feature space, or generated) reduce the dependence on a real outlier set.

</details>

### Q25. Is OoD detection well posed? How should a safety engineer frame it? `[deep]`

<details><summary>Answer</summary>

Not in general: "anything not from the training distribution" is unbounded, and theoretical work shows OoD detection is not learnable in full generality without assumptions on the OoD space; empirical rankings of methods change with the chosen OoD datasets.
Framing for a system: define the operational design domain (ODD) explicitly; enumerate the shifts and hazards that matter (sensor degradation, weather, new object types, adversarial manipulation); measure detection per hazard category at an operating point with a target false-alarm rate; treat the monitor as one layer of defence with its own validation, rather than a promise to catch everything.

</details>

## Conformal prediction

### Q26. Describe split conformal prediction for classification and state its guarantee. `[core]`

<details><summary>Answer</summary>

Use a held-out calibration set to choose a threshold on a non-conformity score so that prediction sets contain the true label with probability at least $1-\alpha$.
1. Score $s(x,y)$, e.g. $1 - \hat p_y(x)$.
2. Compute scores $s_i$ on $n$ calibration points; let $\hat q$ be the $\lceil(n+1)(1-\alpha)\rceil/n$ empirical quantile.
3. Predict $C(x) = \lbrace y: s(x,y)\le\hat q\rbrace$.
Guarantee: $P(Y_{\text{test}}\in C(X_{\text{test}}))\ge1-\alpha$, in finite samples and for any model and distribution, provided calibration and test points are exchangeable. With continuous scores (no ties), coverage is also at most $1-\alpha+\frac{1}{n+1}$.
The guarantee is marginal (averaged over test points and over calibration draws); set size reflects model quality.

*Practise: un08*

</details>

### Q27. What are APS and RAPS, and why use them instead of the simple score? `[core]`

<details><summary>Answer</summary>

The simple score $1-\hat p_y$ gives the smallest average sets but tends to under-cover hard inputs and over-cover easy ones. APS (adaptive prediction sets) uses the cumulative probability mass of classes sorted by probability, down to and including the true class (with randomisation for exact coverage), so sets grow when the model is uncertain.
RAPS adds a penalty on including classes beyond a rank $k_{\text{reg}}$, which prevents very large sets caused by long tails of small, noisy probabilities.
Trade-off: APS/RAPS give better conditional behaviour (more even coverage across difficulty) at the price of larger average sets.

*Practise: un08*

</details>

### Q28. Marginal versus conditional coverage: what can conformal prediction guarantee? `[core]`

<details><summary>Answer</summary>

Marginal coverage only, in general: exact conditional coverage $P(Y\in C(X)\mid X = x)\ge1-\alpha$ for all $x$ cannot be achieved distribution-free with finite samples except by trivial (infinite or full) sets.
Practical approximations: group-conditional (Mondrian) conformal, calibrating separately per class or per condition (night/day, sensor type), with enough calibration data per group; better scores (APS, CQR) that adapt to difficulty; report coverage per slice to expose where the marginal guarantee hides under-coverage.

</details>

### Q29. What breaks exchangeability, and how can conformal methods cope? `[core]`

<details><summary>Answer</summary>

Distribution shift between calibration and deployment, temporal dependence, feedback loops (the model's actions change future data), and selecting calibration data based on model outputs.
Fixes:
- Covariate shift with a known or estimated likelihood ratio: weighted conformal prediction reweights calibration scores by $w(x) = p_{\text{test}}(x)/p_{\text{cal}}(x)$.
- Online settings: adaptive conformal inference updates the level, $\alpha_{t+1} = \alpha_t + \gamma(\alpha - \operatorname{err}_t)$, giving long-run average coverage even under arbitrary shift, without per-step guarantees.
- Recalibrate regularly with fresh labelled data from the deployment distribution.
Always state which assumption your guarantee rests on.

</details>

### Q30. How does conformalised quantile regression work? `[deep]`

<details><summary>Answer</summary>

Fit lower and upper quantile regressors $\hat q_{\text{lo}}, \hat q_{\text{hi}}$ (at $\alpha/2$ and $1-\alpha/2$ with the pinball loss), compute calibration scores $s_i = \max\big(\hat q_{\text{lo}}(x_i) - y_i,\ y_i - \hat q_{\text{hi}}(x_i)\big)$, take the conformal quantile $\hat Q$, and output $[\hat q_{\text{lo}}(x) - \hat Q,\ \hat q_{\text{hi}}(x) + \hat Q]$.
It keeps the finite-sample marginal guarantee while giving adaptive (heteroscedastic) interval widths; the absolute-residual score gives constant-width intervals instead.

</details>

### Q31. How would you get calibrated error bounds for multi-step world-model rollouts? `[deep]`

<details><summary>Answer</summary>

Calibrate on whole trajectories, treating each calibration trajectory (not each time step) as one exchangeable unit.
- Per-horizon bounds with joint coverage: for each horizon $h$, compute the conformal quantile of the prediction error at level $\alpha/H$; by the union bound, all $H$ bounds hold simultaneously with probability at least $1-\alpha$. Simple but conservative.
- Tighter joint bounds: normalise the error at each horizon by a scale $\sigma_h$ (e.g. the calibration median at that horizon), use the maximum over horizons of the normalised errors as a single score, and take one conformal quantile $\hat q$; the bound at horizon $h$ is $\hat q\sigma_h$.
- Use the bounds to tighten planning constraints (inflate obstacle margins). They hold only while the deployment trajectories are exchangeable with calibration ones, and planner-chosen actions may fall outside that distribution, so calibrate on planner-generated trajectories where possible.

*Practise: un09*

</details>

### Q32. What is conformal risk control, and how are these ideas applied to LLMs? `[deep]`

<details><summary>Answer</summary>

Conformal risk control generalises coverage to bounding the expected value of any monotone loss (e.g. false-negative rate, set size-weighted error) by choosing a threshold on calibration data with a finite-sample correction; Learn-then-Test extends this to multiple risks with multiple-testing corrections.
LLM applications: calibrated abstention (answer only when a confidence score passes a threshold chosen to bound the error rate among answered queries), sets of candidate answers with coverage guarantees, and filtering claims in long-form output. Caveats: correctness labels often come from noisy automated judges, and the guarantees hold only for exchangeable query distributions.

</details>

## Selective prediction

### Q33. What is selective prediction, and how is it evaluated? `[core]`

<details><summary>Answer</summary>

The model may abstain (defer to a human or a fallback) when its confidence is low; performance is a trade-off between coverage (fraction answered) and selective risk (error rate among answered).
- Risk–coverage curve: sort by confidence, plot the error of the most confident $c$ fraction against $c$; summarise with the area under it (AURC), lower is better.
- It measures the ranking quality of the confidence score, which is different from calibration: a model can be miscalibrated yet rank its errors well.
- Scores: MSP, ensemble agreement, learned deferral heads; in LLMs, semantic entropy or probes.

*Practise: un11*

</details>

### Q34. How do you choose an abstention threshold with a guarantee on selective risk? `[deep]`

<details><summary>Answer</summary>

On a held-out calibration set, choose the threshold whose selective risk has a high-probability upper bound below the target, with a correction for searching over thresholds.
- For each candidate threshold, count errors among the accepted points and compute an upper confidence bound (Clopper–Pearson, or Hoeffding) on the true selective risk.
- Correct for multiple thresholds (union bound over candidates, or a fixed-sequence test from the most to the least conservative threshold as in Learn-then-Test), then pick the threshold with maximum coverage whose bound meets the target.
- The guarantee is on the calibration distribution; shift breaks it.

*Practise: un11, un10*

</details>

## Distribution shift

### Q35. Name the types of distribution shift and how each can be corrected. `[core]`

<details><summary>Answer</summary>

- Covariate shift: $p(x)$ changes, $p(y\mid x)$ fixed. Correct with importance weighting by $p_{\text{test}}(x)/p_{\text{train}}(x)$ (estimated with a domain classifier), domain adaptation, or augmentation.
- Label (prior) shift: $p(y)$ changes, $p(x\mid y)$ fixed. Estimate the new priors (EM on predictions, or confusion-matrix-based estimators) and re-weight the posteriors.
- Concept shift: $p(y\mid x)$ changes; requires new labels.
- Also: subpopulation shift (the mix of groups changes), temporal drift, and sensor or domain shift (new hardware or environment).
Identify which one you face before choosing a fix; each correction relies on its invariance assumption.

</details>

### Q36. How do you detect distribution shift in deployment, and can you estimate accuracy without labels? `[core]`

<details><summary>Answer</summary>

Detect by comparing deployment data with a reference window, in a representation where tests have power.
- Two-sample tests on model outputs or features: per-dimension Kolmogorov–Smirnov with Bonferroni correction on a low-dimensional projection, MMD, or a classifier two-sample test (train a classifier to tell reference from deployment; above-chance accuracy means shift). Testing the softmax outputs (black-box shift detection) works well for label shift.
- Monitor confidence and OoD-score distributions over time, with alert thresholds calibrated to a false-alarm budget.
- Label-free performance estimation (e.g. from average confidence after calibration, or the fraction of points above a threshold tuned on ID data) works under mild shifts but can fail badly under shifts that change the confidence–accuracy relationship; confirm with periodic labelled audits.

</details>

### Q37. Does calibration survive distribution shift? `[deep]`

<details><summary>Answer</summary>

Usually not: calibration fitted in distribution degrades as shift increases, typically towards overconfidence, and temperature scaling fitted on ID data does not fix it.
Large benchmark studies found ensembles degrade most gracefully, with post-hoc methods helping in distribution but less under shift. Mitigations: calibrate on data that includes anticipated shifts (augmented or multi-domain validation sets), per-domain recalibration when the domain is known at runtime, combining calibration with an OoD detector that triggers a fallback, and conformal methods with online recalibration.

</details>

## Adversarial robustness

### Q38. Describe FGSM, PGD and adversarial training. `[core]`

<details><summary>Answer</summary>

- FGSM: one step in the sign of the input gradient, $x' = x + \epsilon\operatorname{sign}(\nabla_xL(x,y))$, the optimal step for a linearised loss in an $\ell_\infty$ ball.
- PGD: iterate $x\leftarrow\Pi_{B_\epsilon(x_0)}\big(x + \alpha\operatorname{sign}(\nabla_xL)\big)$ from a random start, with restarts; the standard first-order attack.
- Adversarial training: $\min_\theta\mathbb E\big[\max_{\Vert\delta\Vert\le\epsilon}L(x+\delta,y;\theta)\big]$ with PGD for the inner maximisation. It is the most reliable empirical defence, but costly, reduces clean accuracy, and only covers the trained threat model.
- Threat models: $\ell_p$ norm and budget, white-box versus black-box, digital versus physical (patches, sensor spoofing).

</details>

### Q39. What are adaptive attacks, and what is gradient masking? `[core]`

<details><summary>Answer</summary>

An adaptive attack is designed with full knowledge of the defence, targeting its specific mechanism; many published defences that looked robust against standard attacks were broken this way.
Gradient masking (obfuscated gradients) is when a defence makes gradients useless (non-differentiable preprocessing, randomness, saturation) without removing the adversarial examples. Counter-techniques: approximate the non-differentiable part by a differentiable surrogate in the backward pass (BPDA), average gradients over the defence's randomness (EOT), use gradient-free or transfer attacks.
Warning signs: black-box attacks outperform white-box ones; increasing $\epsilon$ does not drive accuracy to zero; more PGD steps do not help.

</details>

### Q40. How would you attack an OoD detector or a runtime monitor, and what does that imply for evaluation? `[deep]`

<details><summary>Answer</summary>

Optimise the input to cause the task failure and simultaneously keep the monitor's score in the "normal" range: $\max_\delta L_{\text{task}}(x+\delta) - \lambda s_{\text{monitor}}(x+\delta)$, or constrain the monitor score below its threshold.
Classic results showed that many adversarial-example detectors fail against such attacks. Implications: evaluate monitors against adaptive attacks when adversaries are in scope (defence settings); consider monitors on different signals (diverse sensors, physics plausibility checks) that are harder to fool jointly; report robustness separately from benign-shift detection performance.

</details>

### Q41. What is randomised smoothing, and what does it certify? `[deep]`

<details><summary>Answer</summary>

Build a smoothed classifier $g(x) = \arg\max_cP_{\delta\sim\mathcal N(0,\sigma^2I)}\big(f(x+\delta) = c\big)$; if the top class has probability at least $\underline{p_A}$ and the runner-up at most $\overline{p_B}$, then $g$ is constant within an $\ell_2$ radius $R = \frac\sigma2\big(\Phi^{-1}(\underline{p_A}) - \Phi^{-1}(\overline{p_B})\big)$.
The probabilities are estimated by Monte Carlo with confidence bounds, so the certificate holds with high probability. Costs: many forward passes, reduced clean accuracy at large $\sigma$, and certificates only for $\ell_2$-type threat models.

</details>

### Q42. How would you make a model robust to adversarial attacks when it must run quantised on constrained hardware? `[deep]`

<details><summary>Answer</summary>

*Constructed from a Helsing job description that asks for robustness under hardware constraints.*

Start from the threat model, then combine a training-time defence that survives compression with runtime detection on several signals, and evaluate adaptively on the deployed, quantised artefact.
- Threat model: in the field, physical attacks (patches, decoys, camouflage, sensor spoofing, jamming) usually matter more than digital $\ell_p$ perturbations; attacker knowledge (white-box, or black-box through transfer) and budget.
- Empirical defence: adversarial training with PGD is the most reliable but costly. Do it with quantisation in the loop (quantisation-aware training on adversarial examples), because robustness of the full-precision model need not transfer to the quantised one. Quantisation can also mask gradients, making naive white-box attacks look weaker than they are.
- Certified defences: randomised smoothing needs many forward passes, usually unaffordable on board; Lipschitz-constrained or bound-propagation-trained networks are cheap at inference but lose accuracy; certificates hold only for the certified threat model and numerical precision.
- System design: a small, robust model for safety-critical decisions; input preprocessing defences only with adaptive evaluation (they often fail against it).
- Runtime: monitors on independent signals (OoD scores, temporal consistency, cross-sensor plausibility), since fooling several at once is harder, plus a defined fallback.
- Evaluation: attack the exact deployed model (a fake-quant surrogate with straight-through or BPDA gradients for white-box attacks), transfer attacks from the full-precision model, adaptive attacks against model and monitor jointly, and physical tests; report clean and robust accuracy per bit-width.

*Practise: un12, pt05*

</details>

## LLM reliability

### Q43. Why do LLMs hallucinate, and what reduces it? `[core]`

<details><summary>Answer</summary>

The pretraining objective rewards fluent, plausible continuations, not truth; the model has no built-in mechanism to say "I don't know"; its knowledge of rare facts is weak; decoding samples plausible but wrong tokens; and post-training can reward confident-sounding answers.
Mitigations: retrieval augmentation with citations, training to abstain or express uncertainty (rewarding calibrated answers), decoding with lower temperature for factual tasks, self-consistency checks, verification pipelines (decompose into claims and check against sources), and detectors that trigger abstention or human review.

</details>

### Q44. What are the main families of hallucination detection, and how should detectors be evaluated? `[core]`

<details><summary>Answer</summary>

- Sampling consistency: sample several answers and measure disagreement (semantic entropy, SelfCheckGPT-style consistency). Black-box, but costly.
- Token-level uncertainty: mean log-probability or entropy of generated tokens; cheap, but confounded by paraphrase and length.
- Internal-state probes: linear or small classifiers on hidden activations, trained to predict correctness; cheap at inference, need labelled data, may not transfer across domains.
- Verification: decompose into atomic claims and check against retrieved evidence with an NLI model or an LLM judge.
- Verbalised confidence / asking the model whether its answer is true.
Evaluation: AUROC/AUPR for separating correct from incorrect answers, risk–coverage curves for abstention, calibration of the score. Watch for noisy correctness labels from automated judges, domain shift between probe training and test data, and confounds such as answer length.

</details>

### Q45. How does semantic entropy work, and what are its limitations? `[core]`

<details><summary>Answer</summary>

Sample $M$ answers, cluster them by meaning (two answers share a cluster if they entail each other bidirectionally, judged by an NLI model or an LLM), estimate each cluster's probability (from summed sequence likelihoods, or from counts in the discrete variant), and compute the entropy over clusters.
It measures uncertainty over meanings rather than wordings, fixing the problem that "Paris" and "It's Paris" look like different outputs.
Limitations: it detects confabulations (arbitrary, inconsistent errors) but not consistent errors the model is confidently wrong about; it costs $M$ generations plus entailment checks; clustering is hard for long-form answers (apply it per claim); probes on hidden states can approximate it cheaply.

</details>

### Q46. Are LLM probabilities calibrated? `[deep]`

<details><summary>Answer</summary>

Pretrained models have been reported to be reasonably well calibrated on multiple-choice-style questions, and post-training (instruction tuning, RLHF) has been reported to degrade that calibration, since the objectives reward preferred answers rather than proper scores.
Other issues: sequence probabilities conflate many paraphrases; verbalised confidence is often poorly calibrated and clustered at high values. Remedies: calibrate token or answer probabilities post hoc per task, train with rewards that follow proper scoring rules for stated confidence, or use consistency- and probe-based scores with post-hoc calibration.

</details>

### Q47. How would you evaluate whether an LLM "knows when it doesn't know"? `[core]`

<details><summary>Answer</summary>

*Constructed practice question; prep sites attribute it to Anthropic, unverified.*

Make it a selective-prediction problem: does a confidence signal separate correct from incorrect answers, and does the model abstain when it should?
- Data: questions with verifiable answers across domains and difficulty, plus unanswerable and false-premise questions and questions about events after the training cutoff; hold out domains to test shift.
- Confidence signals to compare: token or sequence log-probability, self-evaluation of the answer's truth (P(True)-style), verbalised confidence, sampling consistency or semantic entropy, hidden-state probes.
- Metrics: discrimination (AUROC of confidence against correctness), calibration (ECE with confidence intervals, Brier score), selective prediction (risk–coverage curve, AURC, accuracy at fixed coverage), and on unanswerable questions the abstention rate versus the wrong-answer rate.
- Controls: reliable correctness labels (exact match, or an LLM judge audited against humans); confounds such as answer length and question frequency; paraphrase robustness; prompts that pressure the model to answer.
- Report per domain and under shift; compare base and post-trained models, since post-training has been reported to degrade calibration.
Distinguish the two properties: a model can rank its errors well yet state miscalibrated probabilities, which post-hoc calibration can fix; poor discrimination it cannot.

*Practise: un11, un01, un03*

</details>

## Quantisation and reliability

### Q48. How can quantisation affect reliability beyond top-1 accuracy, and how do you measure it? `[core]`

<details><summary>Answer</summary>

Equal accuracy can hide changed behaviour: quantisation noise shifts logits and features, which can alter calibration, flip borderline predictions, degrade OoD separation, and hurt rare classes or subgroups more than the average.
Measure, against the full-precision model:
- Prediction flips / agreement rate (and on which slices), not just accuracy.
- Calibration: ECE with CIs, NLL, Brier; refit temperature after quantisation and check that it helps.
- OoD and selective prediction: AUROC, FPR@95, AURC with the same detector.
- Robustness to shift and per-class metrics.
For contrastive models such as CLIP, zero-shot logits are cosine similarities multiplied by a large learned logit scale, so small perturbations of the normalised embeddings are amplified in the logits, which is one mechanism by which quantisation changes confidence.

*Practise: un12, un02, un01*

</details>

### Q49. How can you model quantisation error and predict where it hurts? `[deep]`

<details><summary>Answer</summary>

Model rounding error as additive noise: under a high-resolution assumption, the error of a uniform quantiser with step $\Delta$ is approximately uniform on $[-\Delta/2,\Delta/2]$, variance $\Delta^2/12$, independent of the signal.
Propagation: to first order the output perturbation is $J\epsilon$, where $J$ is the Jacobian of the downstream network with respect to the quantised tensor, so its covariance is $J\Sigma_\epsilon J^\top$; the energy concentrates along the top singular directions of $J$. Layers whose Jacobians have large gain, or whose tensors have large dynamic range (outlier channels), dominate. This motivates per-layer sensitivity analysis (e.g. Hessian- or Jacobian-based) to choose mixed precision, and rotations that spread outliers. The assumption breaks at very low bit-widths or with clipping, where the error becomes signal-dependent.

*Practise: un13, un12*

</details>

## Safety assurance and monitoring

### Q50. Runtime monitoring versus model-intrinsic safety: what is the difference, and how do they combine? `[core]`

<details><summary>Answer</summary>

Intrinsic safety makes the model itself behave well (robust training, calibration, uncertainty-aware objectives, verified properties); runtime monitoring adds independent checks during operation that detect when the model should not be trusted and trigger a fallback.
- Monitors: OoD and uncertainty scores, input quality checks (blur, occlusion, sensor faults), plausibility against physics or other sensors, temporal consistency, output constraints.
- Architecture: a simplex-style design, where a high-performance learned controller is supervised by a decision module that switches to a simple verified safe controller (stop, hover, return) when monitors fire.
- Monitors need their own requirements and validation: miss rate and false-alarm rate at the operating point, latency, independence from the monitored model's failure modes, robustness to adaptive attacks where relevant.
Defence in depth: neither layer alone is sufficient.

</details>

### Q51. What is a safety case, and what goes into one for an ML perception component? `[core]`

<details><summary>Answer</summary>

A structured argument, supported by evidence, that a system is acceptably safe for a specific use in a specific context, often written in Goal Structuring Notation as claims, arguments and evidence.
For an ML perception component:
- Context: operational design domain, system architecture, the component's role, and hazards from hazard analysis.
- Safety requirements allocated to the component (e.g. maximum miss rate for a hazard-relevant class within the ODD, latency bounds), plus monitoring requirements.
- Data argument: coverage of the ODD, representativeness, labelling quality, independence of test data from training data.
- Model argument: training process, robustness and uncertainty measures, known limitations.
- Verification evidence: statistical testing per ODD condition with confidence bounds, stress and shift tests, adversarial testing, simulation and field tests.
- Operational argument: runtime monitors and fallbacks, post-deployment monitoring, change management and re-validation after retraining or quantisation.
Relevant frameworks: ISO 26262 (functional safety), ISO 21448 (safety of the intended functionality, i.e. insufficiencies and triggering conditions), UL 4600, ISO/PAS 8800 for AI in road vehicles, and aviation guidance on learning assurance. Defence programmes have their own assurance processes but the structure is similar.

</details>

### Q52. How do you design test and evaluation for an ML component, and how many tests demonstrate a failure rate below $10^{-4}$? `[core]`

<details><summary>Answer</summary>

Stratify by operating condition, test with statistical confidence, and keep test data independent of development.
- Define the ODD and its dimensions (weather, lighting, sensor, terrain, target types, adversary actions); build test sets per cell, including edge cases and anticipated shifts.
- Combine simulation (scenario coverage, rare events), hardware-in-the-loop, and field trials; regression-test every model change.
- Report per-condition metrics with confidence intervals, not a single aggregate.
- Statistics for rare failures: with zero failures in $n$ independent trials, the one-sided 95% upper bound on the failure rate is about $3/n$ (the "rule of three", from $(1-p)^n = 0.05$). To claim $p\le10^{-4}$ you need about $\ln(20)/10^{-4}\approx30{,}000$ independent failure-free trials, more if any failures occur. This is why rare-event claims need importance sampling in simulation, scenario-based arguments and operational monitoring rather than brute-force testing alone.

</details>

### Q53. How would you red-team an ML system? `[core]`

<details><summary>Answer</summary>

Adopt an adversary's goals and capabilities systematically, search for failures, and feed them back into training, monitors and the safety case.
- Scope: threat model (who, what access, what budget), harms of interest, success criteria.
- Methods: automated search (adversarial attacks, optimisation over scenario parameters in simulation, fuzzing of inputs, automated prompt attacks for LLMs), plus human experts who find creative failure modes (physical patches, sensor spoofing, misleading context, prompt injection).
- For planners with world models: search for action sequences or scenarios where the model's predictions diverge from reality, since the planner will find them too.
- Output: a catalogue of failure modes with severity and likelihood, reproducible test cases added to regression suites, and mitigations with re-testing. Independence of the red team from the developers improves coverage.

</details>

### Q54. A deployed RL policy meets states far from its training distribution. How do you handle it? `[core]`

<details><summary>Answer</summary>

*Secondary source, unverified: Dataford's Skild AI guide.*

Detect, act safely, collect, retrain, and validate each step.
- Detect: OoD scores on observation embeddings (Mahalanobis or kNN against training states), disagreement in a value or dynamics ensemble, entropy or disagreement of the action distribution, residuals between predicted and observed next states, a sudden drop in predicted value.
- Act: a tiered fallback in a simplex-style architecture (slow down, switch to a conservative or classical controller, stop safely, ask a human), with hysteresis so it does not flap; the fallback itself must be safe in the unfamiliar state.
- Collect: log the flagged states with context; add human corrections (DAgger-style) or teleoperated recoveries.
- Retrain: add the data without unbalancing the distribution, fine-tune (conservatively if offline), re-validate on a regression suite that includes the new cases, and update the monitor's reference set before redeploying.
- Validate the monitor: miss rate and false-alarm rate on held-out shift scenarios, detection delay, and the cost of false stops.
An OoD score detects novelty, not failure: where you can, tie the threshold to measured failure prediction.

*Practise: un07, wm14*

</details>

### Q55. How would you evaluate whether an AI system is aligned? `[deep]`

<details><summary>Answer</summary>

*Secondary source, unverified: prep-site claim about Anthropic research-scientist interviews.*

No single test exists; alignment is argued from a body of evidence that the system pursues the intended objectives and respects constraints, including in situations it was not trained on and when deviating would go unnoticed.
- Specify first: which behaviours count (honesty, harmlessness, following the principal's intent, respecting constraints, not undermining oversight) in which deployment context.
- Behavioural evaluations: held-out and adversarial suites; human and automated red-teaming; distribution shift and long-horizon agentic tasks; consistency between stated reasoning and actions; checks for sandbagging and for behaviour that changes when the model can tell it is being evaluated.
- Stress tests of the training signal: probes for reward hacking and specification gaming; model organisms (deliberately trained misbehaviour) to check whether the evaluations would detect it.
- Internals: interpretability (probes, feature and circuit analysis) to check whether behaviour arises for the intended reasons; an immature but complementary source of evidence.
- Statistics: rare failures need many samples; report rates with confidence bounds; guard against judge bias and contamination.
- Limits: behavioural evidence cannot exclude failures confined to untested situations, so combine evaluations, interpretability and control measures (monitoring, least privilege) into a safety case instead of claiming alignment outright.
For an objective-driven planner the question partly reduces to whether the cost and guardrail terms capture intent, and whether the world model predicts their values reliably.

</details>
