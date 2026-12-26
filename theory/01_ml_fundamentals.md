# ML Fundamentals

The classical core that every loop probes in the first ten minutes: generalisation, regularisation, losses as likelihoods, metrics, optimisation, initialisation and a handful of classical models.
Answer in one sentence first, then give the derivation or the mechanism. If you cannot say it in two breaths, you do not own it yet.

## Generalisation and the bias–variance trade-off

### Q1. Derive the bias–variance decomposition of the expected squared error. `[core]`

<details><summary>Answer</summary>

Expected test error at a point splits into irreducible noise, squared bias and variance of the learned predictor.
Let $y = f(x) + \varepsilon$ with $\mathbb E[\varepsilon]=0$, $\operatorname{Var}(\varepsilon)=\sigma^2$, and let $\hat f_D$ be trained on a random dataset $D$, with $\bar f(x) = \mathbb E_D[\hat f_D(x)]$. Then

$$\mathbb E_{D,\varepsilon}\big[(y-\hat f_D(x))^2\big] = \underbrace{\sigma^2}_{\text{noise}} + \underbrace{\big(f(x)-\bar f(x)\big)^2}_{\text{bias}^2} + \underbrace{\mathbb E_D\big[(\hat f_D(x)-\bar f(x))^2\big]}_{\text{variance}}.$$

Proof sketch: add and subtract $f(x)$ and $\bar f(x)$; the cross terms vanish because $\varepsilon$ is independent of $D$ with mean zero, and $\mathbb E_D[\hat f_D(x) - \bar f(x)] = 0$.
Flexible models lower bias and raise variance; regularisation, more data and averaging (bagging, ensembles) lower variance.

**Follow-up:** Does it hold for 0–1 loss? Not as a clean additive decomposition; there are generalisations, but variance can even reduce error when the bias is large, so the intuition transfers only qualitatively.

</details>

### Q2. How do you diagnose underfitting versus overfitting, and what do you do about each? `[core]`

<details><summary>Answer</summary>

Compare training and validation error: high training error means underfitting (bias); low training error with a large gap to validation means overfitting (variance).
- Underfitting: bigger model, train longer, better features, lower regularisation, check the optimiser (learning rate) and for bugs. Always first check that you can overfit a single batch.
- Overfitting: more data or augmentation, stronger regularisation (weight decay, dropout), early stopping, smaller model, ensembling.
- Learning curves versus dataset size tell you whether more data will help: a persistent gap that shrinks with $n$ says yes; both curves plateaued high says the model class is the bottleneck.

**Follow-up:** Validation loss rises while validation accuracy still improves: why? The model becomes over-confident on the examples it gets wrong (NLL grows) while the argmax keeps improving; this is a calibration problem, not necessarily worse ranking.

</details>

### Q3. What is double descent and why does it happen? `[deep]`

<details><summary>Answer</summary>

Test error as a function of capacity first follows the classical U, peaks near the interpolation threshold (parameters roughly equal to the number of training points), then decreases again in the over-parameterised regime.
- At the threshold there is essentially one interpolating solution and it must fit the noise, so its norm (and variance) blows up.
- Past the threshold there are many interpolants; the optimiser's implicit bias selects a smooth, low-norm one. For linear least squares, gradient descent from zero converges to the minimum-norm solution $w = X^{+} y$, because updates $X^\top(\cdot)$ stay in the row space of $X$.
- The peak grows with label noise and is largely removed by well-tuned ridge regularisation. The same shape appears versus epochs and versus sample size.

**Follow-up:** Does double descent contradict bias–variance? No: the decomposition still holds; what changes is that variance falls again beyond the threshold because of the implicit regularisation.

</details>

### Q4. What controls the generalisation gap in classical learning theory, and why do those bounds struggle for deep nets? `[deep]`

<details><summary>Answer</summary>

Classical bounds control the gap by the capacity of the hypothesis class relative to $n$.
For a loss bounded in $[0,1]$, with probability at least $1-\delta$, for all $h \in \mathcal H$:

$$R(h) \le \hat R_n(h) + 2 \mathfrak R_n(\ell\circ\mathcal H) + \sqrt{\frac{\log(1/\delta)}{2n}},$$

where $\mathfrak R_n$ is the Rademacher complexity (VC dimension gives similar bounds).
Deep nets can fit random labels, so any uniform bound over the whole class is vacuous. Research directions: norm- and margin-based bounds, PAC-Bayes (flat minima, compression), algorithmic stability, and the implicit bias of SGD.

**Follow-up:** What is the practical takeaway? Trust held-out evaluation, not capacity counts; and the data distribution, architecture and optimiser jointly determine generalisation.

</details>

### Q5. When does a validation score stop being a trustworthy estimate of test performance? `[core]`

<details><summary>Answer</summary>

When the i.i.d. assumption between validation and deployment breaks, or when you have adapted to the validation set.
- Leakage: duplicates or near-duplicates across splits, the same subject/scene/video in both splits, features computed with future information, normalisation statistics fitted on all data.
- Adaptive overfitting: hundreds of hyperparameter trials on one validation set; keep a final untouched test set.
- Structure in data: time series need forward-chaining splits; grouped data (patients, flights, drivers) need group splits.
- Shift: deployment data differ (sensor, season, geography), so report performance per condition and under shift.

</details>

## Regularisation

### Q6. Compare L1 and L2 regularisation: effect on the solution and Bayesian interpretation. `[core]`

<details><summary>Answer</summary>

L2 shrinks all weights smoothly towards zero; L1 drives many weights exactly to zero (sparsity).
- Bayesian view: L2 penalty $\frac{\lambda}{2}\Vert w\Vert_2^2$ is MAP with a Gaussian prior; L1 penalty $\lambda\Vert w\Vert_1$ is MAP with a Laplace prior.
- Why L1 is sparse: the L1 ball has corners on the axes, so the constrained optimum often lies on one; equivalently, the proximal step is soft-thresholding, $w_i \leftarrow \operatorname{sign}(w_i)\max(\lvert w_i\rvert - \eta\lambda, 0)$, which sets small weights exactly to zero.
- Ridge has a closed form $(X^\top X + \lambda I)^{-1} X^\top y$ and handles correlated features by sharing weight; lasso tends to pick one of a correlated group (elastic net mixes both).

</details>

### Q7. Why is weight decay not the same as L2 regularisation in Adam, and what does AdamW change? `[core]`

<details><summary>Answer</summary>

With Adam, an L2 term's gradient $\lambda w$ is divided by $\sqrt{\hat v}$, so parameters with large gradient history are decayed less; AdamW decouples the decay from the adaptive scaling.
- SGD: adding $\lambda w$ to the gradient is exactly weight decay with factor $(1-\eta\lambda)$.
- Adam + L2: update $\propto (g + \lambda w)/\sqrt{\hat v}$, so the effective decay is non-uniform and interacts with gradient magnitude.
- AdamW: $w \leftarrow w - \eta\big(\hat m/(\sqrt{\hat v}+\epsilon) + \lambda w\big)$. Decay is uniform and its strength is tunable independently of the learning rate schedule's shape.
- Practice: do not decay biases and normalisation gains; embeddings are a judgement call.

*Practise: pt09*

</details>

### Q8. What does dropout do at training and at test time? `[core]`

<details><summary>Answer</summary>

At training time each unit is zeroed with probability $p$ and survivors are scaled by $1/(1-p)$ (inverted dropout) so expected activations match; at test time dropout is the identity.
- Interpretations: training an exponential ensemble of weight-sharing subnetworks; multiplicative noise that prevents co-adaptation; approximate variational inference, which motivates MC dropout (keep it on at test and average several passes).
- Interaction with BatchNorm: dropout changes the activation variance between train and eval, which can shift BN statistics ("variance shift"); place dropout after the last BN or use it sparingly in BN nets.
- Large LLM pretraining often uses little or no dropout because a single pass over huge data rarely overfits.

</details>

### Q9. Why is early stopping a form of regularisation? `[core]`

<details><summary>Answer</summary>

Stopping early limits how far the weights travel from initialisation, which acts like an L2 penalty.
For least squares $\frac12\Vert Xw-y\Vert^2$ with gradient descent from $w_0 = 0$, in the eigenbasis of $X^\top X$ (eigenvalues $s_i$) the component along direction $i$ after $t$ steps is

$$w_i(t) = \big[1-(1-\eta s_i)^t\big] w_i^{\text{LS}}, \qquad \text{ridge: } w_i = \frac{s_i}{s_i+\lambda} w_i^{\text{LS}}.$$

Both filters pass high-variance directions and suppress low-variance ones; they behave similarly with $\lambda \approx 1/(\eta t)$.
Practice: monitor a validation metric, keep the best checkpoint, use patience.

</details>

### Q10. Why does data augmentation work, and when can it hurt? `[core]`

<details><summary>Answer</summary>

It encodes invariances you know hold (crops, flips, colour jitter, noise), enlarging the effective dataset and acting as a data-dependent regulariser.
- It must be label-preserving: a vertical flip changes a "6" into a "9"; strong crops can remove the object; in SSL, the chosen augmentations define which information the representation discards.
- Mixup/CutMix interpolate inputs and labels; they regularise and often improve calibration.
- Train/test mismatch in augmentation statistics can hurt (e.g. resolution discrepancy between random-resized crops at training and centre crops at test).
- Test-time augmentation averages predictions over augmented copies, a cheap ensemble.

</details>

### Q11. What is label smoothing and what are its side effects? `[core]`

<details><summary>Answer</summary>

Replace the one-hot target with $y^{\text{LS}} = (1-\epsilon) y + \epsilon/K$, which stops logits from growing without bound and penalises over-confidence.
- Often improves accuracy and top-label calibration.
- Side effects reported in the literature: it compresses same-class features into tight clusters and erases information about inter-class similarity, which can make the model a worse teacher for distillation; it can also affect feature-based OoD detection.
- It is not a substitute for post-hoc calibration: the optimal predicted probability is shifted towards uniform by construction.

</details>

## Losses from likelihoods

### Q12. Show that MSE and cross-entropy are maximum-likelihood losses. `[core]`

<details><summary>Answer</summary>

Each common loss is the negative log-likelihood of an assumed noise model.
- Gaussian: $p(y\mid x) = \mathcal N(y; f(x), \sigma^2)$ gives $-\log p = \frac{(y-f(x))^2}{2\sigma^2} + \text{const}$, i.e. MSE for fixed $\sigma$. MSE's minimiser is the conditional mean.
- Laplace noise gives the L1 loss, whose minimiser is the conditional median (robust to outliers).
- Bernoulli: $p(y\mid x) = \sigma(z)^y (1-\sigma(z))^{1-y}$ gives binary cross-entropy.
- Categorical: $-\log \operatorname{softmax}(z)_y$ gives cross-entropy.
If $\sigma^2$ is learned per input, you get the heteroscedastic NLL $\frac12\log\sigma^2(x) + \frac{(y-\mu(x))^2}{2\sigma^2(x)}$.

</details>

### Q13. How does MAP estimation relate to regularised training? `[core]`

<details><summary>Answer</summary>

MAP maximises $\log p(D\mid\theta) + \log p(\theta)$, so the negative log-prior is the regulariser.
Gaussian prior $\mathcal N(0, \tau^2 I)$ gives $\frac{1}{2\tau^2}\Vert\theta\Vert^2$ (L2); Laplace gives L1.
MAP is a point estimate: it is not invariant to reparameterisation and gives no uncertainty. Full Bayesian inference averages predictions over the posterior instead.

**Follow-up:** With $n$ data points, how does the prior's influence scale? The likelihood term grows with $n$ while the prior is fixed, so the prior's influence shrinks roughly as $1/n$.

</details>

### Q14. Why is minimising cross-entropy the same as minimising KL divergence and as maximum likelihood? `[core]`

<details><summary>Answer</summary>

Because $H(p, q) = H(p) + \mathrm{KL}(p\Vert q)$ and $H(p)$ does not depend on the model $q$.
Take $p$ to be the empirical data distribution $\hat p$: $H(\hat p, q_\theta) = -\frac1n\sum_i \log q_\theta(y_i\mid x_i)$, which is the average NLL. So MLE, minimising cross-entropy and minimising $\mathrm{KL}(\hat p\Vert q_\theta)$ are the same problem.
This is the forward KL: it is mass-covering, and it heavily punishes $q$ assigning near-zero probability where data exist.

</details>

### Q15. What is the gradient of softmax cross-entropy with respect to the logits? `[core]`

<details><summary>Answer</summary>

$\partial L/\partial z = p - y$, where $p = \operatorname{softmax}(z)$ and $y$ is the one-hot target.
Derivation: $L = -z_y + \log\sum_j e^{z_j}$, so $\partial L/\partial z_k = -\mathbb 1[k=y] + e^{z_k}/\sum_j e^{z_j} = p_k - y_k$.
For a batch with mean reduction, divide by the batch size. Numerically, compute the log-sum-exp after subtracting $\max_j z_j$; never compute $\log(\operatorname{softmax})$ in two separate steps.

*Practise: np02, np03*

</details>

### Q16. Why is MSE a poor loss for a sigmoid classifier? `[core]`

<details><summary>Answer</summary>

Its gradient vanishes exactly when the model is confidently wrong, and it is non-convex in the logit.
With $p = \sigma(z)$: MSE gradient $\partial_z \frac12(p-y)^2 = (p-y) p(1-p)$, which goes to zero as $p \to 0$ or $1$ even if $p$ is on the wrong side. BCE gives $\partial_z = p - y$, which stays large for confident mistakes.
For logistic regression, BCE is convex in the weights; MSE composed with the sigmoid is not.

</details>

### Q17. Describe logistic regression: model, loss, convexity, and what happens on separable data. `[core]`

<details><summary>Answer</summary>

$p(y=1\mid x) = \sigma(w^\top x + b)$, trained with binary cross-entropy, which is convex in $(w,b)$ (its Hessian is $X^\top \operatorname{diag}(p(1-p)) X \succeq 0$).
- No closed form; solve with gradient methods or Newton's method (IRLS).
- On linearly separable data the loss can be driven to zero only as $\Vert w\Vert \to \infty$, so the MLE does not exist. Gradient descent's direction converges to the hard-margin SVM direction (an implicit bias result). Add L2 regularisation to get a finite solution.
- The log-odds is linear in $x$; the decision boundary is a hyperplane.

*Practise: np08*

</details>

## Evaluation and metrics

### Q18. Define precision, recall and F1, and say when you would optimise each. `[core]`

<details><summary>Answer</summary>

Precision $=\frac{TP}{TP+FP}$ (of predicted positives, how many are right); recall $=\frac{TP}{TP+FN}$ (of actual positives, how many we catch); $F_1 = \frac{2PR}{P+R}$, the harmonic mean.
- Recall matters when misses are costly (detecting a threat, a disease, an obstacle); precision when false alarms are costly (alert fatigue, operator trust).
- $F_\beta = \frac{(1+\beta^2)PR}{\beta^2 P + R}$ weights recall $\beta$ times as much as precision.
- All three depend on the decision threshold and on class prevalence; report the operating point and, ideally, the whole curve.

</details>

### Q19. ROC versus precision–recall curves: what does AUROC mean, and which do you use under heavy imbalance? `[core]`

<details><summary>Answer</summary>

AUROC is the probability that a random positive is scored above a random negative; under heavy imbalance the PR curve is more informative.
- ROC plots TPR versus FPR; both are conditioned on the true class, so the curve is invariant to prevalence. With 1 positive per 10,000 negatives, an FPR of 1% still means 100 false alarms per true hit, which the ROC hides.
- PR plots precision versus recall; precision depends on prevalence, so the curve exposes the false-alarm burden. The random-classifier baseline for AUPR is the positive rate, not 0.5.
- AUROC ties: count them as one half. AUROC ignores calibration entirely; it is a ranking metric.

*Practise: un03*

</details>

### Q20. How do you handle severe class imbalance? `[core]`

<details><summary>Answer</summary>

First choose the right metric and operating point; then fix training only if ranking is poor.
- Metrics: PR curves, per-class recall, cost-weighted error, not accuracy.
- Threshold moving: if probabilities are calibrated, pick the threshold that minimises expected cost; often this alone suffices.
- Training: class-weighted loss, resampling (oversample minority, undersample majority), focal loss $-(1-p_t)^\gamma \log p_t$, logit adjustment (add $\tau\log\pi_y$ to logits during training).
- Caveat: reweighting or resampling changes the effective prior, so predicted probabilities are miscalibrated for the true prior; correct with $p(y\mid x) \propto p_{\text{train}}(y\mid x) \pi(y)/\pi_{\text{train}}(y)$.

</details>

### Q21. Explain k-fold cross-validation, nested cross-validation, and when standard CV is wrong. `[core]`

<details><summary>Answer</summary>

k-fold CV trains on $k-1$ folds and evaluates on the held-out fold, rotating; the mean estimates generalisation and the spread gives a rough sense of variability.
- Nested CV: an inner loop selects hyperparameters, an outer loop estimates the performance of the whole selection procedure; otherwise the estimate is optimistically biased.
- Wrong when samples are not exchangeable: use grouped CV (same patient/scene in one fold), forward-chaining for time series, and stratified folds for imbalanced labels.
- Fold scores are correlated (overlapping training sets), so their standard error understates the true uncertainty.
- In deep learning CV is rarely affordable; a single fixed split plus multiple seeds is the norm.

</details>

### Q22. Macro versus micro averaging: what is the difference? `[core]`

<details><summary>Answer</summary>

Micro-averaging pools TP/FP/FN over all classes before computing the metric; macro-averaging computes the metric per class and averages.
- Micro is dominated by frequent classes; for single-label multi-class problems micro-F1 equals accuracy.
- Macro gives every class equal weight, so it exposes poor performance on rare classes.
- Weighted-macro weights classes by support, which sits in between.

</details>

### Q23. A model reports 99% accuracy. What do you ask before believing it is good? `[core]`

<details><summary>Answer</summary>

Ask what a trivial baseline scores and how errors are distributed.
- Base rate: if 99% of samples are negative, predicting "negative" always scores 99%.
- Confusion matrix, per-class recall, PR curve at the operating point.
- Slices: performance per condition (lighting, sensor, geography, rare subgroups); aggregate numbers hide failures.
- Leakage and split hygiene (duplicates, same scene in train and test).
- Calibration and behaviour under shift, if the output drives decisions.

</details>

### Q24. Your model has 80% accuracy. How do you improve it? `[core]`

<details><summary>Answer</summary>

*Secondary source, unverified: InterviewNode's Google DeepMind prep guide.*

Ask what 80% means before touching the model (relative to a baseline, human performance, the requirement; is accuracy the right metric?), then find out where the other 20% comes from.
1. Check the evaluation: leakage, splits by group or time, label noise in the test set, class balance (what does a constant predictor score?), and the seed-to-seed spread (a confidence interval on the 80%).
2. Bias or variance: compare training and validation accuracy. Low training accuracy points to capacity, optimisation, features or bugs; a large gap points to data, augmentation and regularisation.
3. Error analysis: categorise a sample of about 100 errors (label errors, ambiguous inputs, specific classes, slices, rare conditions), look at the confusion matrix and per-slice metrics, estimate the ceiling each fix could reach, and fix the biggest bucket first.
4. Data usually beats architecture: relabel, collect more data for the failing slices, add augmentation aimed at the error type, re-weight.
5. Then the model: a stronger pretrained backbone, a better fine-tuning recipe (learning rate, schedule), ensembling, test-time augmentation; move the decision threshold if the real metric is not accuracy.
6. Keep an ablation log so every gain is attributable.

**Follow-up:** Most errors turn out to be label noise. Estimate the noise rate on a relabelled sample (it caps achievable accuracy), fix the test labels first, then clean the training labels or use noise-robust losses.

</details>

### Q25. How do you compute AUROC from scratch without drawing the curve, and how do you handle ties? `[core]`

<details><summary>Answer</summary>

*Secondary source, unverified: Sundeep Teki's AI research-engineer guide.*

AUROC is the probability that a random positive scores above a random negative, with ties counted as one half:
$$\text{AUC} = \frac1{n_+n_-}\sum_{i\in P}\sum_{j\in N}\Big(\mathbb 1[s_i>s_j]+\tfrac12\mathbb 1[s_i=s_j]\Big),$$
which is the Mann–Whitney $U$ statistic divided by $n_+n_-$.
- $O(n\log n)$ version: rank all scores together, giving tied scores their average rank; with $R_+$ the sum of the positives' ranks, $\text{AUC} = \big(R_+-n_+(n_++1)/2\big)/(n_+n_-)$.
- Curve version: sort by score, sweep the distinct thresholds, accumulate TPR and FPR, and integrate with the trapezoid rule. Process a block of tied scores together so the curve moves diagonally, which reproduces the half credit; processing ties one by one makes the result depend on the sort order.
- Undefined if either class is empty. Only the ordering matters, so AUC is invariant to monotone transforms of the scores, and negating the scores gives $1-\text{AUC}$.

*Practise: un03*

</details>

## Optimisation

### Q26. Compare batch gradient descent, SGD and mini-batch SGD. `[core]`

<details><summary>Answer</summary>

They trade gradient accuracy against cost per step; mini-batches are the practical middle ground because they exploit hardware parallelism.
- The mini-batch gradient is unbiased with covariance $\approx \Sigma/B$, so noise falls as $1/B$ while cost rises as $B$.
- Noise helps escape saddles and sharp regions and is often linked to better generalisation, although with tuned learning rates and schedules the gap between batch sizes largely closes up to a critical batch size.
- Beyond the critical batch size, doubling $B$ no longer halves the number of steps.

</details>

### Q27. What does momentum do, and how does Nesterov momentum differ? `[core]`

<details><summary>Answer</summary>

Momentum accumulates an exponentially weighted velocity, accelerating along consistent directions and damping oscillation across narrow valleys.
Heavy ball: $v_{t+1} = \beta v_t + g_t$, $w_{t+1} = w_t - \eta v_{t+1}$. In steady state along a constant gradient the step is $\eta g/(1-\beta)$, i.e. $10\times$ for $\beta = 0.9$.
Nesterov evaluates the gradient at the look-ahead point $w_t - \eta\beta v_t$, which corrects earlier when overshooting.
On quadratics with condition number $\kappa$, tuned momentum improves the contraction factor from $\frac{\kappa-1}{\kappa+1}$ to $\frac{\sqrt\kappa-1}{\sqrt\kappa+1}$.

</details>

### Q28. Write the Adam update and explain the bias correction. `[core]`

<details><summary>Answer</summary>

Adam keeps EMAs of the gradient and squared gradient and takes a per-parameter normalised step.

$$m_t = \beta_1 m_{t-1} + (1-\beta_1) g_t,\quad v_t = \beta_2 v_{t-1} + (1-\beta_2) g_t^2,$$
$$\hat m_t = \frac{m_t}{1-\beta_1^t},\quad \hat v_t = \frac{v_t}{1-\beta_2^t},\quad w_t = w_{t-1} - \eta \frac{\hat m_t}{\sqrt{\hat v_t}+\epsilon}.$$

Bias correction: $m_0 = v_0 = 0$, so early EMAs are shrunk towards zero; dividing by $1-\beta^t$ makes them unbiased if the gradient statistics are stationary.
Intuition: the step is roughly sign-like with magnitude about $\eta$ per parameter, invariant to gradient rescaling. Typical defaults $\beta_1 = 0.9$, $\beta_2 = 0.999$ ($0.95$ is common for large transformers).

*Practise: pt09*

</details>

### Q29. Why do we use learning-rate warm-up and decay schedules? `[core]`

<details><summary>Answer</summary>

Warm-up avoids huge, badly directed updates at initialisation; decay reduces gradient noise near the end so the iterate settles into a low-loss region.
- Early on, Adam's second-moment estimate is noisy and the loss landscape is sharp; large steps can blow up (post-LN transformers are particularly sensitive).
- Common schedules: linear warm-up then cosine decay; warm-up–stable–decay (constant phase then a short final decay), which makes it easy to branch checkpoints for different training lengths; step decay for classical CNNs.
- Gradient clipping complements warm-up by bounding rare large steps.

*Practise: pt10*

</details>

### Q30. For gradient descent on a quadratic, what step sizes converge and what is the rate? `[core]`

<details><summary>Answer</summary>

GD converges iff $0 < \eta < 2/\lambda_{\max}(H)$, and the best fixed step gives a contraction factor $\frac{\kappa-1}{\kappa+1}$ per step.
For $f(w) = \frac12 (w-w^\star)^\top H (w-w^\star)$: $w_{t+1}-w^\star = (I - \eta H)(w_t - w^\star)$, so each eigen-direction scales by $1-\eta\lambda_i$, which needs $\lvert 1-\eta\lambda_i\rvert < 1$.
The optimal fixed step is $\eta = 2/(\lambda_{\min}+\lambda_{\max})$. With $\kappa = \lambda_{\max}/\lambda_{\min}$ large, the slow directions dominate; this is why preconditioning and normalisation (which reduce $\kappa$) speed up training.

</details>

### Q31. What is the "edge of stability"? `[deep]`

<details><summary>Answer</summary>

With full-batch GD at a fixed step $\eta$, the sharpness (top Hessian eigenvalue) tends to rise during training until it reaches about $2/\eta$ and then hovers there, while the loss keeps decreasing non-monotonically.
- The quadratic stability analysis says training should diverge above $2/\eta$; in practice non-quadratic effects self-stabilise the dynamics.
- Implication: the learning rate implicitly controls the sharpness of the solutions found; with adaptive optimisers the analogous quantity is the preconditioned sharpness.
- Useful when discussing why larger learning rates bias towards flatter minima.

</details>

### Q32. What is gradient clipping, and norm versus value clipping? `[core]`

<details><summary>Answer</summary>

Clipping bounds the update when a gradient is abnormally large, protecting against rare spikes (exploding gradients in RNNs, loss spikes in transformers).
- Norm clipping: if $\Vert g\Vert > c$, set $g \leftarrow c g/\Vert g\Vert$; it preserves direction. Usually applied to the global norm across all parameters.
- Value clipping: clamp each coordinate to $[-c, c]$; it changes direction and is used less.
- With mixed precision, unscale gradients before clipping; with sharded training, the global norm needs an all-reduce of per-shard squared norms.
- Log the pre-clip norm: frequent clipping signals a learning rate or data problem.

*Practise: pt10*

</details>

### Q33. What is the difference between a model's weights and its gradients, and what else does the optimiser keep in memory? `[core]`

<details><summary>Answer</summary>

*Reported: Google DeepMind research-engineer loop (candidate report on Glassdoor).*

The weights $\theta$ are the learned parameters that define the function and persist across steps; the gradient $\nabla_\theta L(\theta)$ is the derivative of the current mini-batch loss with respect to those weights, recomputed every step. It has the same shape as the weights but is a direction (of steepest ascent), not a model.
- The update combines them: plain SGD uses $\theta\leftarrow\theta-\eta g$; with momentum or Adam the step depends on the gradient history, not only on the current gradient.
- Optimiser state: one momentum buffer for SGD with momentum, two moment buffers for Adam, plus fp32 master weights in mixed precision; this is why mixed-precision Adam needs about 16 bytes per parameter before activations.
- Gradients with respect to activations (needed during backprop, then freed) differ from gradients with respect to weights (kept until the step). Data parallelism all-reduces the weight gradients; decoupled weight decay (AdamW) acts on the weights directly, not through the gradient.
- What you save and deploy is the weights; to resume training exactly you also need the optimiser state.

**Follow-up:** Why call `zero_grad()` every step? PyTorch accumulates into `.grad`; forgetting it sums gradients across steps, which is the same mechanism gradient accumulation uses on purpose.

*Practise: pt04, pt07*

</details>

### Q34. Prove that gradient descent converges on a smooth, strongly convex function. What changes for SGD, and what breaks for deep networks? `[deep]`

<details><summary>Answer</summary>

*Constructed practice question.*

With step $\eta = 1/L$, gradient descent contracts the suboptimality by $(1-\mu/L)$ per step: $f(x_k)-f^\star\le(1-\mu/L)^k\big(f(x_0)-f^\star\big)$.
1. $L$-smoothness gives the descent lemma $f(y)\le f(x)+\nabla f(x)^\top(y-x)+\frac L2\Vert y-x\Vert^2$. With $y = x-\frac1L\nabla f(x)$: $f(x_{k+1})\le f(x_k)-\frac1{2L}\Vert\nabla f(x_k)\Vert^2$.
2. $\mu$-strong convexity implies the Polyak–Łojasiewicz inequality $\Vert\nabla f(x)\Vert^2\ge2\mu\big(f(x)-f^\star\big)$: minimise the lower bound $f(x)+\nabla f(x)^\top(y-x)+\frac\mu2\Vert y-x\Vert^2$ over $y$ to get $f^\star\ge f(x)-\frac1{2\mu}\Vert\nabla f(x)\Vert^2$.
3. Combine: $f(x_{k+1})-f^\star\le(1-\mu/L)\big(f(x_k)-f^\star\big)$. Since $(1-1/\kappa)^k\le e^{-k/\kappa}$, about $\kappa\log(1/\epsilon)$ iterations reach accuracy $\epsilon$, with $\kappa = L/\mu$.

SGD with unbiased gradients of variance at most $\sigma^2$: a constant step $\eta\le1/L$ converges linearly only to a noise floor of order $\eta L\sigma^2/\mu$; decreasing steps $\eta_k\propto1/(\mu k)$ give $\mathbb E[f(x_k)]-f^\star = O(1/k)$; a mini-batch of size $B$ divides $\sigma^2$ by $B$.

Deep networks break the assumptions: the loss is non-convex (saddles, many minima, no global PL inequality); it is not globally $L$-smooth (ReLU kinks, curvature that grows with weight scale); practical step sizes sit at the edge of stability rather than below $2/L$; and adaptive optimisers, normalisation layers and schedules have no clean analogue of this proof. What survives: the descent lemma locally, PL-type conditions in some over-parameterised regimes, and convergence to stationary points (for SGD on smooth non-convex objectives, $\min_{k\le K}\mathbb E\Vert\nabla f(x_k)\Vert^2 = O(1/\sqrt K)$ with a suitably chosen step).

</details>

### Q35. Which optimiser would you choose for a new model, and how do SGD with momentum, AdamW, Lion and Muon differ? `[core]`

<details><summary>Answer</summary>

*Reported: Wayve research-intern loop (candidate report on Glassdoor).*

Default to AdamW with warm-up, a cosine or warm-up–stable–decay schedule, decoupled weight decay and gradient clipping: it is robust across architectures and best understood at scale. Deviate only on evidence from a matched comparison.
- SGD with (Nesterov) momentum: still competitive for CNNs with long schedules, one state buffer; less forgiving on transformers, whose parameter blocks have very different gradient scales and curvature.
- AdamW: per-coordinate normalisation by the second-moment EMA, two state buffers, weight decay applied to the weights rather than added to the gradient. At scale, $\beta_2$ (often 0.95) and $\epsilon$ matter for stability.
- Lion (found by symbolic program search, Chen et al., 2023): step $\theta\leftarrow\theta-\eta\big(\operatorname{sign}(\beta_1m+(1-\beta_1)g)+\lambda\theta\big)$, then $m\leftarrow\beta_2m+(1-\beta_2)g$. One buffer instead of two; every coordinate moves by exactly $\pm\eta$, so it needs a learning rate several times smaller than AdamW's and a correspondingly larger weight decay.
- Muon: for 2-D weight matrices, approximately orthogonalise the momentum matrix (replace $M = U\Sigma V^\top$ by $UV^\top$) with a few Newton–Schulz iterations, so the update has all singular values near 1; this is steepest descent under a spectral-norm geometry. Embeddings, the output head, gains and biases are still trained with AdamW. It has been reported to train LLMs faster than AdamW; at scale, reported issues include matching the update size to AdamW's and attention-logit growth.
- Others worth naming: Adafactor (factored second moments to save memory), Shampoo and SOAP (Kronecker-factored preconditioners).

How to decide: tune the learning rate (the dominant hyperparameter) separately for each candidate on a small proxy at the same token budget, compare at matched compute and memory, and watch stability (loss spikes, update-to-weight ratios, gradient norms).

*Practise: pt09, pt10*

</details>

## Initialisation, gradients and normalisation

### Q36. Why can you not initialise all weights to zero? `[core]`

<details><summary>Answer</summary>

All hidden units in a layer would compute the same function and receive the same gradient, so the symmetry is never broken and the layer behaves like a single unit.
With zero weights in a ReLU MLP, gradients to earlier layers are exactly zero as well. Biases can be zero; weights need random, symmetry-breaking values at a well-chosen scale. Exceptions exist by design: zero-initialising the last layer of a residual branch makes each block start as the identity, while the other layers still break symmetry.

</details>

### Q37. Derive Xavier/Glorot and He initialisation. `[core]`

<details><summary>Answer</summary>

Pick the weight variance that keeps activation (and gradient) variance constant across layers.
For $z = \sum_{i=1}^{n_{\text{in}}} w_i x_i$ with independent zero-mean weights: $\operatorname{Var}(z) = n_{\text{in}}\operatorname{Var}(w) \mathbb E[x^2]$.
- Linear/tanh around zero: $\mathbb E[x^2] \approx \operatorname{Var}(z_{\text{prev}})$, so forward needs $\operatorname{Var}(w) = 1/n_{\text{in}}$, backward needs $1/n_{\text{out}}$; Glorot compromises with $2/(n_{\text{in}}+n_{\text{out}})$.
- ReLU zeroes half of a symmetric input, so $\mathbb E[x^2] = \frac12\operatorname{Var}(z_{\text{prev}})$; He uses $\operatorname{Var}(w) = 2/n_{\text{in}}$.
Transformers often use a small fixed standard deviation plus scaling of residual output projections by depth, so the residual stream variance does not grow with the number of layers.

</details>

### Q38. What causes vanishing and exploding gradients, and what are the remedies? `[core]`

<details><summary>Answer</summary>

The backward pass multiplies many layer Jacobians, so gradient norms scale roughly geometrically with depth (or time steps) according to their singular values.
- Causes: saturating activations (sigmoid derivative at most 1/4), poorly scaled initialisation, recurrent weight matrices with spectral radius away from 1.
- Remedies: variance-preserving initialisation, ReLU-family activations, residual connections (identity path in the Jacobian), normalisation layers, gating (LSTM/GRU additive cell state), gradient clipping for explosions, careful learning rates.
- Diagnose by logging per-layer gradient norms.

</details>

### Q39. How does batch normalisation work at train and test time, and why does it help? `[core]`

<details><summary>Answer</summary>

At training time BN normalises each feature by the mini-batch mean and variance, then applies a learnable scale and shift; at test time it uses running averages collected during training.
$y = \gamma \frac{x-\mu_B}{\sqrt{\sigma_B^2+\epsilon}} + \beta$.
- Why it helps: better-conditioned optimisation (allows larger learning rates), reduced sensitivity to initialisation, a noise-based regularising effect. The original "internal covariate shift" explanation has been questioned; smoothing of the loss landscape is a common alternative account.
- Pitfalls: small batches give noisy statistics; train/eval discrepancy (forgetting `model.eval()`, or distribution shift that makes running stats wrong); batch dependence leaks information across samples; in distributed training use SyncBN when per-GPU batches are small.

*Practise: np14, pt13*

</details>

### Q40. Why should you standardise input features for gradient-based models? `[core]`

<details><summary>Answer</summary>

Features on very different scales make the loss surface elongated (large condition number), so GD needs a tiny step for the steep direction and crawls along the flat one.
For linear regression the Hessian is $X^\top X/n$; standardising columns brings its diagonal to one and usually reduces $\kappa$. Also required for distance-based methods (k-NN, k-means, RBF kernels) and for L1/L2 penalties to treat features fairly. Fit the scaler on the training split only.

</details>

## Classical models

### Q41. Explain the SVM: margin, hinge loss, dual and support vectors. `[core]`

<details><summary>Answer</summary>

An SVM finds the hyperplane that maximises the margin, allowing violations at a cost via the hinge loss.
Primal: $\min_{w,b}\ \frac12\Vert w\Vert^2 + C\sum_i \max\big(0, 1 - y_i(w^\top x_i + b)\big)$; the geometric margin is $1/\Vert w\Vert$.
Dual: $\max_\alpha \sum_i \alpha_i - \frac12\sum_{i,j}\alpha_i\alpha_j y_i y_j k(x_i, x_j)$ subject to $0 \le \alpha_i \le C$ and $\sum_i \alpha_i y_i = 0$.
Support vectors are points with $\alpha_i > 0$ (on or inside the margin); by complementary slackness all other points could be deleted without changing the solution. The dual depends on the data only through inner products, which enables the kernel trick.

</details>

### Q42. What is the kernel trick, and what are its limits? `[deep]`

<details><summary>Answer</summary>

Replace inner products $\langle\phi(x),\phi(x')\rangle$ with a kernel $k(x,x')$, so linear methods operate in a (possibly infinite-dimensional) feature space without computing $\phi$.
- Valid kernels (Mercer): every Gram matrix is positive semi-definite. RBF $k = \exp(-\Vert x-x'\Vert^2/(2\ell^2))$ corresponds to an infinite-dimensional feature map.
- Representer theorem: the regularised solution is $f(x) = \sum_i \alpha_i k(x_i, x)$.
- Limits: $O(n^2)$ memory and $O(n^3)$ time for exact methods; fixed features (no representation learning). Remedies: Nyström, random Fourier features.
- Link to deep learning: infinitely wide networks under certain parameterisations behave like kernel methods (NTK), which is precisely the regime without feature learning.

</details>

### Q43. How does a decision tree choose splits, and why are single trees high-variance? `[core]`

<details><summary>Answer</summary>

Greedily, at each node, choose the feature and threshold that maximise the impurity decrease (Gini $1-\sum_k p_k^2$ or entropy $-\sum_k p_k\log p_k$ for classification; variance for regression).
Deep trees fit training data almost perfectly and small data changes alter the top splits, which cascade; hence high variance. Control with max depth, minimum samples per leaf, pruning, or by averaging many trees.
Trees are invariant to monotone feature transforms and handle mixed feature types natively.

</details>

### Q44. Bagging versus boosting: what does each reduce, and how do random forests and gradient boosting work? `[core]`

<details><summary>Answer</summary>

Bagging reduces variance by averaging models trained on bootstrap samples; boosting reduces bias by adding weak learners sequentially to fix current errors.
- Averaging $B$ predictors with variance $\sigma^2$ and pairwise correlation $\rho$ gives variance $\rho\sigma^2 + \frac{1-\rho}{B}\sigma^2$; random forests lower $\rho$ by sampling a random subset of features at each split.
- Gradient boosting: $F_m = F_{m-1} + \nu h_m$, where $h_m$ fits the pseudo-residuals $r_i = -\partial L(y_i, F)/\partial F \big\rvert_{F_{m-1}(x_i)}$ (plain residuals for squared loss). The shrinkage $\nu$ and tree depth are the key knobs; AdaBoost is boosting with exponential loss.
- On tabular data, gradient-boosted trees remain very strong baselines.

</details>

### Q45. What is the curse of dimensionality? Give two concrete manifestations. `[core]`

<details><summary>Answer</summary>

In high dimensions, data become sparse and distances lose contrast, so local methods need exponentially many samples.
- Neighbourhood size: to capture a fraction $r$ of uniform data in the unit hypercube you need a sub-cube of edge $r^{1/d}$; for $d = 10$ and $r = 1\%$ that edge is about $0.63$, so "local" is not local.
- Distance concentration: for i.i.d. coordinates, $(\max_i d_i - \min_i d_i)/\min_i d_i \to 0$, so nearest and farthest neighbours look alike.
- Most of a high-dimensional Gaussian's mass sits in a thin shell of radius about $\sqrt d$, not near the mode.
Why deep learning still works: real data lie near low-dimensional structure, and architectures exploit invariances.

</details>

### Q46. Describe k-means and its relation to Gaussian mixture models. `[core]`

<details><summary>Answer</summary>

k-means minimises $\sum_i \Vert x_i - \mu_{c(i)}\Vert^2$ by alternating assignment to the nearest centroid and recomputing centroids (Lloyd's algorithm); each step cannot increase the objective, so it converges, but only to a local optimum.
- Initialisation matters: k-means++ seeds centroids far apart with probability proportional to squared distance.
- It is the hard-assignment limit of EM for a GMM with shared isotropic covariance $\sigma^2 I$ as $\sigma \to 0$; EM for GMMs uses soft responsibilities and learns covariances and weights.
- Assumes roughly spherical, similarly sized clusters; choose $k$ with the elbow, silhouette or a likelihood criterion (BIC for GMMs).

*Practise: np20*

</details>

### Q47. Generative versus discriminative classifiers: what is the trade-off? `[deep]`

<details><summary>Answer</summary>

Generative models learn $p(x, y)$ and classify with Bayes' rule; discriminative models learn $p(y\mid x)$ directly.
- Naive Bayes versus logistic regression form a classic pair (for suitable class-conditional families, NB's posterior has the logistic form). Ng and Jordan showed that naive Bayes can approach its (typically higher) asymptotic error with fewer samples, while logistic regression wins with enough data because it makes fewer assumptions.
- Generative models handle missing inputs, can flag low $p(x)$, and can use unlabelled data; but deep likelihood models are known to assign high likelihood to some OoD inputs, so $p(x)$ alone is not a reliable novelty score.

</details>

### Q48. What is an inductive bias? Give examples for CNNs, transformers and GNNs. `[core]`

<details><summary>Answer</summary>

The assumptions a learner uses to generalise beyond the training data; without them no learner generalises (no free lunch).
- CNNs: locality, weight sharing, translation equivariance (plus approximate invariance from pooling).
- Transformers: permutation equivariance over tokens, with order injected by positional encodings; content-based, global interactions. Weak spatial priors, hence the need for more data or augmentation (ViT).
- GNNs: permutation equivariance over nodes and message passing along edges.
- Others: recurrence (temporal stationarity), symmetry-equivariant nets (rotations), the choice of loss and augmentation.

</details>

### Q49. How is linear regression's closed form derived, and what assumptions give it a statistical meaning? `[core]`

<details><summary>Answer</summary>

Setting the gradient of $\Vert Xw - y\Vert^2$ to zero gives the normal equations $X^\top X w = X^\top y$, so $\hat w = (X^\top X)^{-1}X^\top y$ when $X$ has full column rank.
- Under $y = Xw + \varepsilon$ with zero-mean, homoscedastic, uncorrelated noise, OLS is the best linear unbiased estimator (Gauss–Markov), with $\operatorname{Cov}(\hat w) = \sigma^2 (X^\top X)^{-1}$.
- With Gaussian noise it is also the MLE, and confidence intervals follow from that covariance.
- Numerically, solve with QR or SVD rather than inverting $X^\top X$ (which squares the condition number).

*Practise: np07*

</details>

### Q50. How does k-nearest neighbours work, and what are its main trade-offs? `[core]`

<details><summary>Answer</summary>

*Reported: Meta research-scientist loop, "metrics, PCA, k-means, kNN" (candidate report on Glassdoor).*

Store the training set; predict by majority vote (classification) or averaging (regression) over the $k$ training points closest to the query under a chosen metric. It is non-parametric: no training cost, all the cost at inference.
- $k$ sets the bias–variance trade-off: $k = 1$ has zero training error and high variance (its asymptotic error is at most twice the Bayes error, by Cover and Hart); large $k$ smooths towards the class prior. Choose $k$ by cross-validation; distance weighting and an odd $k$ reduce ties.
- The metric decides everything: standardise features (otherwise units dominate), drop irrelevant features, or use a learned embedding.
- Curse of dimensionality: distances concentrate in high dimension, so "nearest" stops meaning "similar" in raw input space; kNN works well on good deep features (retrieval, kNN OoD scores).
- Cost: $O(nd)$ per query by brute force; KD-trees or ball trees in low dimension; approximate nearest-neighbour indices (graph-based such as HNSW, or product quantisation) at scale. Memory holds the whole training set.
- It gives a natural novelty signal: the distance to the $k$-th neighbour.

*Practise: np11*

</details>

### Q51. When does k-means fail, and what would you use instead? `[core]`

<details><summary>Answer</summary>

*Generic canon: Chip Huyen, Introduction to Machine Learning Interviews.*

k-means assigns each point to its nearest mean, so it assumes compact, roughly spherical clusters of similar size and spread that are separated by the Voronoi cells of their means; it fails whenever that picture is wrong.
- Non-convex or elongated shapes (rings, moons, manifolds): spectral clustering, density-based methods (DBSCAN, HDBSCAN), or clustering in a learned embedding.
- Unequal sizes, variances or anisotropic clusters: large clusters get split and small ones absorbed; a GMM with full covariances handles them.
- Feature scale: Euclidean distance lets large-scale features dominate; standardise or whiten first.
- Outliers drag the means: k-medoids or trimmed variants.
- Wrong $k$, or no cluster structure at all: k-means always returns $k$ clusters; check silhouette scores, the gap statistic, and stability across restarts.
- Local optima: k-means++ seeding and several restarts.
- Categorical data: k-modes. High dimension: reduce dimension first, or use cosine distance on normalised embeddings (spherical k-means).

*Practise: np09, np20*

</details>
