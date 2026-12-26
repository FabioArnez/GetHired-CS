# Self-Supervised Learning and World Models

Joint-embedding SSL, collapse and its remedies, JEPA and objective-driven AI, latent world models, planning with them, their evaluation, and the free-energy view.
Interviewers at labs that build world models push past textbook answers: be exact about which quantity each method controls, and say explicitly when something is an open question rather than a result.

## Self-supervised learning families

### Q1. What are the main families of self-supervised representation learning? `[core]`

<details><summary>Answer</summary>

Contrastive, non-contrastive joint-embedding (distillation or redundancy reduction), masked modelling, and joint-embedding predictive architectures (JEPAs).
- Contrastive (SimCLR, MoCo, CLIP): pull positive pairs together and push negatives apart (InfoNCE).
- Distillation with asymmetry (BYOL, SimSiam, DINO): a student predicts a target network's output; stop-gradient, EMA targets and predictors prevent collapse without negatives.
- Redundancy reduction / variance–covariance (Barlow Twins, VICReg) and distribution matching (SIGReg): explicit regularisers on the batch of embeddings.
- Masked modelling (BERT, MAE, BEiT): reconstruct masked inputs (or tokens) from visible context; generative, in input space.
- JEPA (I-JEPA, V-JEPA): predict the representation of a masked or future target from a context representation; predictive, but in latent space.
Joint-embedding methods learn invariances specified by augmentations or masking; generative methods must model every input detail.

</details>

### Q2. What is representational collapse? Distinguish complete from dimensional collapse and say how you detect each. `[core]`

<details><summary>Answer</summary>

Collapse is a trivial solution of a joint-embedding objective in which embeddings stop carrying information about the input.
- Complete collapse: every input maps to (nearly) the same vector; invariance losses become zero. Detect with per-dimension standard deviation across the batch going to zero.
- Dimensional collapse: embeddings vary, but only within a low-dimensional subspace; the covariance spectrum decays sharply. It can happen even in contrastive methods (e.g. from strong augmentations and implicit low-rank bias of the dynamics). Detect with the singular value spectrum of the embedding matrix, effective rank (RankMe), or the number of eigenvalues needed for 90% of variance.
- Monitor both on the representation and on the projector output, since they can differ.

*Practise: wm09*

</details>

### Q3. Write the InfoNCE loss and explain its link to mutual information, the temperature, and why batch size matters. `[core]`

<details><summary>Answer</summary>

For an anchor $x$ with positive $y^+$ among $N$ candidates:

$$\mathcal L = -\mathbb E\Big[\log\frac{\exp(s(x,y^+)/\tau)}{\sum_{j=1}^N\exp(s(x,y_j)/\tau)}\Big],$$

a cross-entropy for identifying the positive, with $s$ usually cosine similarity.
- MI bound: $I(X;Y)\ge\log N - \mathcal L$, so the bound cannot exceed $\log N$; many negatives are needed to certify high MI. (Maximising MI is not the whole story: tighter MI bounds do not always give better features.)
- Temperature: small $\tau$ focuses the gradient on hard negatives and sharpens uniformity; too small is unstable.
- Asymptotically, InfoNCE optimises alignment of positives plus uniformity of embeddings on the hypersphere.
- Negatives come from the batch, hence large batches (gathered across GPUs), memory banks or a momentum queue (MoCo) to decouple the number of negatives from the batch size.

*Practise: wm01, ds04*

</details>

### Q4. Write VICReg's three terms and say what each prevents. `[core]`

<details><summary>Answer</summary>

On two batches of embeddings $Z, Z'$ ($n\times d$, usually after an expander MLP):
- Invariance: $\frac1n\sum_i\Vert z_i - z'_i\Vert^2$, which makes views agree.
- Variance: $\frac1d\sum_{j}\max\big(0,\gamma - \sqrt{\operatorname{Var}(z_{\cdot j}) + \epsilon}\big)$ with $\gamma = 1$, a hinge on each dimension's standard deviation that prevents complete collapse.
- Covariance: $\frac1d\sum_{i\ne j}C(Z)_{ij}^2$, which decorrelates dimensions and prevents dimensional collapse.
The variance and covariance terms are applied to each branch separately. They control only second moments: a distribution with identity covariance can still be highly non-Gaussian (e.g. clustered).

*Practise: wm02*

</details>

### Q5. What is the Barlow Twins objective? `[core]`

<details><summary>Answer</summary>

Compute the cross-correlation matrix $C$ between the batch-standardised embeddings of two views, and push it towards the identity:
$\mathcal L = \sum_i(1 - C_{ii})^2 + \lambda\sum_i\sum_{j\ne i}C_{ij}^2$.
The diagonal term makes each dimension invariant across views; the off-diagonal term reduces redundancy between dimensions. Because each dimension is standardised over the batch, a constant embedding cannot reach the optimum. It is closely related to VICReg (which separates the variance and covariance terms and does not standardise). It benefits from very wide projectors.

</details>

### Q6. How do BYOL and SimSiam avoid collapse without negatives? `[core]`

<details><summary>Answer</summary>

Through architectural asymmetry: an extra predictor on the online branch and a stop-gradient on the target branch (plus an EMA target in BYOL).
- The loss (negative cosine similarity between the online prediction and the target projection) is minimised by collapse, but the learning dynamics do not reach it: the target is treated as a constant, so the online network cannot shrink both sides together.
- Empirically, removing the stop-gradient or the predictor leads to collapse; SimSiam showed the EMA is helpful but not strictly necessary.
- Analyses of linear models relate the predictor's eigenvectors to the data correlation matrix and show why non-collapsed solutions are stable, but a complete theory for deep non-linear networks remains incomplete.
Consequence: the procedure does not minimise a single fixed objective; it is a dynamical system, which is harder to reason about than an explicit regulariser.

*Practise: wm04, wm07*

</details>

### Q7. How does DINO avoid collapse? `[core]`

<details><summary>Answer</summary>

Self-distillation with an EMA teacher, plus centring and sharpening of the teacher's output distribution over prototypes.
- The student is trained with cross-entropy to match the teacher's softmax output on different crops (multi-crop: the teacher sees only global crops, the student also sees small local crops).
- Centring subtracts an EMA of the teacher's batch-mean logits, which prevents one prototype from dominating, but on its own pushes towards a uniform output.
- Sharpening uses a low teacher temperature, which pushes towards peaked outputs, but on its own leads to one-hot collapse.
- The two balance each other. The resulting ViT features have strong semantic structure (emergent object segmentation in attention maps), which is why DINO/DINOv2 features are used as frozen world-model encoders.

</details>

### Q8. What does the EMA target network do, and what are its hyperparameters? `[core]`

<details><summary>Answer</summary>

The target's weights are an exponential moving average of the online weights: $\bar\theta\leftarrow\tau\bar\theta + (1-\tau)\theta$, with $\tau$ close to 1 (often scheduled towards 1 during training), and no gradients flow into it.
It provides slowly moving, consistent targets, stabilising the bootstrapped objective, and acts as a temporal ensemble (the EMA teacher often has better features than the student).
Costs: an extra copy of the weights and forward pass; the joint dynamics do not correspond to minimising a single loss, so loss curves are hard to interpret and collapse can occur silently. SIGReg-style methods remove the need for it.
Distributed note: under DDP all replicas hold identical weights, so the EMA update needs no communication.

*Practise: wm04, wm07*

</details>

### Q9. Compare MAE and I-JEPA, and explain what makes a good masking strategy. `[core]`

<details><summary>Answer</summary>

MAE reconstructs the pixels of masked patches; I-JEPA predicts the target encoder's representations of masked blocks. Both use a context encoder on visible patches only.
- MAE: very high mask ratio (about 75% random patches), asymmetric encoder–decoder, pixel loss (optionally per-patch normalised). Excellent for fine-tuning; linear probes are weaker because features must retain low-level detail.
- I-JEPA: one large context block, several fairly large target blocks; a narrow predictor takes context tokens plus mask tokens carrying target positions; targets come from an EMA encoder; loss is L2 in representation space. No hand-crafted augmentations; more semantic features.
- Masking design: targets must be large enough to require semantic inference (small random patches can be filled by local interpolation), context must be informative enough to make prediction possible, and in video, masks should be tubes through time so the model cannot copy the same patch from the adjacent frame.

*Practise: wm05, wm06*

</details>

## Predicting in representation space

### Q10. Why predict in representation space rather than pixel space? `[core]`

<details><summary>Answer</summary>

Because much of pixel-level detail is unpredictable or irrelevant, and a pixel loss forces the model to spend capacity on it; a latent target lets the encoder discard what cannot or need not be predicted.
- A pixel L2 loss is minimised by the conditional mean, which is blurry under uncertainty (leaves, water, textures) and dominated by high-frequency detail.
- Latent prediction concentrates capacity on predictable, abstract structure (objects, layout, dynamics); empirically this yields better linear probes and cheaper training.
- The price: the target is learned, so the trivial solution "predict a constant from a constant" must be prevented (EMA and stop-gradient, VICReg, SIGReg). Latents are also harder to inspect, so decoders or probes are trained post hoc for evaluation.

</details>

### Q11. Why does L2 prediction of a multimodal future produce a blurry average, and what are the remedies? `[core]`

<details><summary>Answer</summary>

The minimiser of $\mathbb E\Vert y - \hat y\Vert^2$ over $\hat y$ given $x$ is $\mathbb E[y\mid x]$: if the future can go left or right, the prediction is the average of the two, which may be neither.
Remedies:
- Latent variables $z$: predict $\hat y = g(x, z)$ and minimise the energy over $z$ (or sample it); regularise $z$'s information so it cannot encode the whole answer.
- Generative heads: mixture density networks, diffusion or flow heads, discrete tokens with a categorical distribution.
- Predict in a latent space where unpredictable details are discarded, so the remaining uncertainty is smaller; this reduces but does not remove the problem when the task-relevant outcome itself is multimodal (e.g. what another agent does).

</details>

### Q12. Why does a JEPA need an explicit anti-collapse mechanism when a VAE does not? `[deep]`

<details><summary>Answer</summary>

A VAE's reconstruction term is a likelihood of fixed observations, so it cannot be driven down by changing the data; a JEPA's prediction error is measured between learned embeddings, and shrinking or collapsing both sides lowers it for free.
Put differently: a squared error in a learned coordinate system is not a likelihood of the data. A proper density in latent coordinates would include a volume (log-Jacobian or entropy) term that penalises squashing the embedding space; without it, the objective rewards collapse.
Anti-collapse terms supply that missing piece: VICReg's variance/covariance terms act like a Gaussian entropy surrogate (the Gaussian entropy is $\frac12\log\det\Sigma$ plus a constant), and SIGReg matches the embedding distribution to a fixed maximum-entropy target. EMA and stop-gradient achieve the same end through dynamics rather than an explicit term.

</details>

### Q13. How can a regularised JEPA objective be read as a bound on mutual information? `[deep]`

<details><summary>Answer</summary>

Via the Barber–Agakov bound: for any conditional model $q$, $I(S_x;S_y) = H(S_y) - H(S_y\mid S_x)\ge H(S_y) + \mathbb E[\log q(S_y\mid S_x)]$.
With a Gaussian $q(s_y\mid s_x) = \mathcal N(\operatorname{Pred}(s_x),\sigma^2I)$, the second term is $-\frac{1}{2\sigma^2}\mathbb E\Vert s_y - \operatorname{Pred}(s_x)\Vert^2$ plus a constant, i.e. the JEPA prediction loss.
So "prediction loss plus a term that keeps $H(S_y)$ high" lower-bounds the MI between context and target representations; VICReg and SIGReg are tractable surrogates for the entropy term. Caveat: this is an interpretation, not a derivation of those exact regularisers, and MI maximisation alone does not guarantee useful features.

</details>

## SIGReg and sliced normality tests

### Q14. What is SIGReg, and what does LeJEPA claim? `[core]`

<details><summary>Answer</summary>

SIGReg (Sketched Isotropic Gaussian Regularisation) pushes the distribution of embeddings towards an isotropic Gaussian $\mathcal N(0, I)$ by testing one-dimensional random projections with a univariate normality statistic (Epps–Pulley) and averaging over directions.
Procedure per step: sample $M$ random unit directions $u_m$; project the batch $h_m = Zu_m$; compute the Epps–Pulley statistic of each projected sample against $\mathcal N(0,1)$; average; add $\lambda\times$ this to the prediction (invariance) loss.
LeJEPA pairs this with a JEPA prediction loss and argues that an isotropic Gaussian is the embedding distribution that minimises downstream (probe) prediction risk, which motivates the target. It removes the need for EMA teachers, stop-gradients and predictor tricks, has essentially one trade-off hyperparameter, and costs linear time in batch size and number of directions.

*Practise: wm03, np22*

</details>

### Q15. Why test random one-dimensional projections instead of the full $d$-dimensional distribution? `[deep]`

<details><summary>Answer</summary>

Because multivariate goodness-of-fit tests are expensive and statistically weak in high dimension, while univariate tests are cheap and well understood, and Cramér–Wold guarantees that the collection of all one-dimensional projections determines the joint distribution.
- Cost: $O(nM)$ projections plus $M$ univariate tests, versus pairwise ($O(n^2)$) or density-based multivariate statistics.
- Coverage: at a single step only $M$ directions are tested, so a deviation confined to a few untested directions is invisible at that step; resampling directions every step spreads coverage over training. The LeJEPA authors argue that smoothness of the embedding map makes a modest $M$ sufficient; treat that as their argument, not a general theorem.
- The population objective (integrated over all directions) is zero iff every projection is $\mathcal N(0,1)$, i.e. iff the embedding distribution is $\mathcal N(0, I)$.

*Practise: wm03*

</details>

### Q16. What are the properties of the Epps–Pulley statistic that make it suitable as a training loss? `[deep]`

<details><summary>Answer</summary>

It is a weighted $L^2$ distance between the empirical and the target characteristic functions, $T = n\int\lvert\hat\varphi_n(t) - e^{-t^2/2}\rvert^2w(t) dt$, with a Gaussian weight $w$.
- Smooth with bounded gradients: $\hat\varphi_n$ is an average of $\cos(tx_i)$ and $\sin(tx_i)$, whose derivatives in $x_i$ are bounded by $\lvert t\rvert$, and $w$ damps large $\lvert t\rvert$. Moment-matching losses (skewness, kurtosis) have gradients that grow polynomially and are unstable; CDF tests (Kolmogorov–Smirnov, Anderson–Darling) need sorting and have less convenient gradients.
- Equivalent to $n$ times a squared MMD with the kernel given by the Fourier transform of $w$ (a Gaussian kernel for a Gaussian weight), which is characteristic, so the population distance is zero iff the distributions are equal.
- Cheap: with quadrature over $K$ frequency nodes it is $O(nK)$ per direction.
- The weight emphasises low frequencies: it is most sensitive to discrepancies in the bulk (location, scale, shape) and less to extreme tails.
- The empirical CF is a mean, so its sufficient statistics (sums of cosines and sines) aggregate exactly across devices.

*Practise: np22, wm03*

</details>

### Q17. Compare VICReg's regulariser with SIGReg. `[deep]`

<details><summary>Answer</summary>

VICReg constrains only second moments (per-dimension variance and cross-covariance); SIGReg targets the whole (sliced) distribution, all moments, towards $\mathcal N(0,I)$.
- A VICReg optimum can be any distribution with near-identity covariance, including clustered or heavy-tailed ones; SIGReg rules those out.
- VICReg's covariance term costs $O(nd^2)$ and becomes expensive for wide embeddings; SIGReg costs $O(ndM)$ for the projections plus the univariate tests.
- VICReg has three weights to tune; SIGReg adds one weight to the prediction loss.
- Both act on the batch (aggregate) distribution of embeddings, so both are sensitive to batch size and must use global statistics in distributed training.

</details>

### Q18. Is minimising the Epps–Pulley statistic the same as minimising a KL divergence to the Gaussian prior? `[deep]`

<details><summary>Answer</summary>

No. They share the population minimiser (both are zero iff the embedding distribution equals the target), but they are different divergences with different behaviour, and they act on different objects than the KL term in a variational free energy.
- Type of distance: EP is an MMD-type integral distance (weighted $L^2$ on characteristic functions). It is bounded, symmetric, finite for any pair of distributions (including a collapsed point mass), and estimable from samples without densities. $\mathrm{KL}(q\Vert\mathcal N(0,I)) = -h(q) + \frac12\mathbb E_q\Vert z\Vert^2 + \frac d2\log 2\pi$ needs a density for $q$, is infinite for degenerate $q$, and is highly sensitive to support and tails.
- Ordering: for a bounded kernel, $\operatorname{MMD}\le2\sqrt K\cdot\operatorname{TV}$ and Pinsker gives $\operatorname{TV}\le\sqrt{\mathrm{KL}/2}$, so small KL implies small EP, but not conversely. EP is the weaker notion of closeness.
- Which KL: the VFE/ELBO complexity term is a per-sample $\mathrm{KL}(q(z\mid x)\Vert p(z))$. Averaged over data it decomposes as $\mathbb E_x\mathrm{KL}(q(z\mid x)\Vert p(z)) = I_q(x;z) + \mathrm{KL}(q(z)\Vert p(z))$, where $q(z)$ is the aggregate posterior. SIGReg acts only on the aggregate embedding distribution, so at best it corresponds to (a surrogate of) the marginal term; it has no counterpart of the $I_q(x;z)$ term.
- Deterministic encoders make the per-sample KL degenerate (a Dirac against a Gaussian), so any correspondence must add encoder noise or be stated at the aggregate level.
When presenting a SIGReg–free-energy correspondence, state exactly which terms match, under which assumptions (encoder noise, Gaussian likelihood in latent space, aggregate versus per-sample), and that the divergence is replaced rather than preserved.

</details>

### Q19. How should SIGReg be computed under data-parallel training? `[core]`

<details><summary>Answer</summary>

Aggregate the sufficient statistics of the empirical characteristic function across ranks, then compute the statistic once on the global batch; do not average per-rank statistics.
- Use the same random directions on every rank (shared seed or broadcast), otherwise the per-rank sums refer to different projections.
- For each direction $u_m$ and node $t_k$, each rank computes $\sum_i\cos(t_ku_m^\top z_i)$, $\sum_i\sin(t_ku_m^\top z_i)$ and its count; all-reduce these ($M\times K\times2$ numbers, tiny) with an autograd-aware all-reduce so each rank's embeddings receive the gradient of the global statistic.
- Averaging per-rank EP values targets the same population optimum but is a different, noisier estimator: its finite-sample bias term scales like $1/n_{\text{local}}$ instead of $1/n_{\text{global}}$, and the test has less power per step.

*Practise: ds05*

</details>

## Energy-based models and objective-driven AI

### Q20. What is an energy-based model, and how are EBMs trained without collapse? `[core]`

<details><summary>Answer</summary>

An EBM assigns a scalar energy $E(x, y)$ that is low for compatible pairs and high otherwise; inference is minimisation of the energy over $y$ (and any latent $z$). Probabilities are optional: $p(y\mid x)\propto e^{-\beta E(x,y)}$ requires an intractable normaliser.
Training must shape the energy so that it is low on data and higher elsewhere; otherwise the energy becomes flat (collapse). Two families:
- Contrastive: explicitly push up the energy of negative samples (InfoNCE, noise-contrastive estimation, MCMC-based maximum likelihood). Cost grows with dimension because many negatives are needed.
- Regularised/architectural: limit the volume of low-energy space (sparse coding, VAEs' KL term, VICReg, SIGReg, bottlenecks). LeCun argues this family scales better.

</details>

### Q21. Describe a JEPA as an energy-based model with a latent variable. `[core]`

<details><summary>Answer</summary>

Encoders map $x$ and $y$ to $s_x, s_y$; a predictor, optionally with latent $z$, outputs $\tilde s_y = \operatorname{Pred}(s_x, z)$; the energy is $E(x,y) = \min_z D(s_y, \operatorname{Pred}(s_x,z))$.
- $z$ captures what cannot be predicted from $x$ (e.g. which of several futures happens) and must be information-limited (low-dimensional, sparse or noisy), otherwise it could encode $s_y$ and make every energy zero.
- The encoders can discard unpredictable details of $y$, but must be prevented from discarding everything: maximise the information content of $s_x$ and $s_y$ (anti-collapse).
- Action-conditioned version for world models: $\tilde s_{t+1} = \operatorname{Pred}(s_t, a_t, z_t)$.

</details>

### Q22. Summarise LeCun's objective-driven AI architecture and H-JEPA. `[core]`

<details><summary>Answer</summary>

From "A Path Towards Autonomous Machine Intelligence": an agent composed of perception, a world model, a cost module, short-term memory, an actor and a configurator, where behaviour comes from optimising actions against a predicted cost.
- Cost = an intrinsic cost (hard-wired, not trainable: drives, safety guardrails) plus a trainable critic that predicts future intrinsic cost.
- Mode 1: a reactive policy maps state to action directly. Mode 2: the actor proposes an action sequence, the world model rolls it out, and the sequence is optimised to minimise total cost (model-predictive control); Mode-2 results can be distilled into the Mode-1 policy.
- The configurator sets up the other modules for the current task.
- H-JEPA: a hierarchy of JEPAs where higher levels predict further into the future in more abstract representations, enabling hierarchical planning (high levels set subgoals as costs for lower levels).
- Status: individual components have been demonstrated; a full hierarchical system trained end to end and planning at scale is an open research goal.

</details>

### Q23. What are guardrail costs, and what is the safety argument for objective-driven AI? Where does it break? `[core]`

<details><summary>Answer</summary>

Guardrail costs are terms in the intrinsic cost that penalise unsafe states or actions; since every action comes from minimising total cost through the world model, the system by construction avoids plans it predicts to violate them, rather than relying on fine-tuning an autoregressive generator to behave.
Where it breaks, and what a safety researcher should add:
- The guarantee is only as good as the world model: the planner will find plans that satisfy the guardrail in the model but not in reality, especially out of distribution. Remedy: uncertainty-aware costs (penalise epistemic uncertainty), keep plans within the data support, conformal bounds on prediction error.
- Specification: guardrails must be written in terms of predicted latent states, which requires reliable probes or decoders from latent to the safety-relevant variables.
- Optimisation is approximate (sampling planners can miss feasible safe plans or return an unsafe one under compute limits); hard constraints need feasibility checks and a verified fallback.
- A runtime monitor independent of the planner (defence in depth) is still needed.

*Practise: wm13, wm14*

</details>

### Q24. Why does LeCun argue for model-predictive control with learned world models over model-free RL? `[core]`

<details><summary>Answer</summary>

Because model-free RL needs enormous amounts of reward-labelled interaction, while a world model can be learned mostly from observation with self-supervision and then reused for any task by changing the cost at inference.
- Sample efficiency: most learning signal comes from predicting the world, not from sparse scalar rewards.
- Zero-shot task transfer: a new goal is a new cost; no retraining of a policy.
- Safety: constraints are costs checked at planning time.
Costs and caveats: planning is expensive at inference; model errors compound over long horizons and are exploited by the optimiser; long-horizon tasks need hierarchy or learned value functions (TD-MPC combines planning with a critic, Dreamer learns a policy inside the model). The two views are complementary rather than exclusive.

</details>

## World models

### Q25. Describe Ha and Schmidhuber's "World Models". `[core]`

<details><summary>Answer</summary>

Three components: V, a VAE compressing each frame to a latent $z_t$; M, an MDN-RNN predicting a mixture-of-Gaussians distribution over $z_{t+1}$ given $z_t$, the action and the hidden state $h_t$; and C, a tiny linear controller on $[z_t, h_t]$ trained with an evolution strategy (CMA-ES).
Because the controller is small, most capacity is in the unsupervised world model. They also trained controllers entirely inside the model's "dream" and transferred them to the real environment, noting that the controller can exploit model imperfections, which they mitigated by increasing the model's sampling temperature (more uncertainty).

</details>

### Q26. How does Dreamer's world model work, and how is behaviour learned? `[core]`

<details><summary>Answer</summary>

Dreamer uses a recurrent state-space model (RSSM): a deterministic recurrent state $h_t$ plus a stochastic latent $z_t$, with a posterior $q(z_t\mid h_t, o_t)$ and a prior $p(z_t\mid h_t)$.
- Model loss: an ELBO-like objective with observation reconstruction, reward (and continuation) prediction, and a KL between posterior and prior, with tricks such as KL balancing and free bits.
- Behaviour: an actor and a critic are trained entirely on imagined latent trajectories rolled out from real states, using $\lambda$-returns; later versions use discrete latents and robustness tricks (e.g. symlog-transformed targets) to work across domains with fixed hyperparameters.
- It is reconstruction-based: the latent must explain pixels, which gives a dense learning signal but spends capacity on task-irrelevant detail.

</details>

### Q27. How does TD-MPC work? `[core]`

<details><summary>Answer</summary>

A decoder-free latent world model trained for control: an encoder, latent dynamics, reward head, value (Q) head and policy prior, trained jointly, then used for planning with MPPI.
- Losses: latent consistency (predict the next latent and match a stop-gradient/target encoding of the next observation), reward prediction, and TD learning of $Q$; no pixel reconstruction.
- Planning: MPPI over a short horizon in latent space, scoring trajectories by predicted rewards plus a terminal value $Q$, with some candidates drawn from the policy prior; execute the first action and replan.
- The value function handles the long horizon beyond the planning window; TD-MPC2 scales this to multi-task settings with normalised latents.

*Practise: wm12*

</details>

### Q28. What is DINO-WM? `[core]`

<details><summary>Answer</summary>

A world model that uses frozen pretrained DINOv2 patch features as the latent state and learns only an action-conditioned transition model (a ViT predictor) on offline trajectories.
At test time a task is given as a goal image: planning (CEM or gradient-based, in MPC fashion) searches for actions whose predicted patch features match the goal image's features. No reward model and no task-specific training are needed.
Strengths: strong pretrained visual features, zero-shot goal reaching. Limits: the frozen encoder was not trained for dynamics or control and is large, which makes planning expensive; goals must be expressed as images.

*Practise: wm10, wm11*

</details>

### Q29. What is V-JEPA 2-AC? `[core]`

<details><summary>Answer</summary>

An action-conditioned world model built on V-JEPA 2: the video encoder is pretrained with self-supervised latent prediction on a large video corpus, then frozen, and an action-conditioned predictor is trained on a comparatively small amount of robot interaction data.
Planning: given a goal image, optimise an action sequence (CEM in the paper's setup) so that the predicted future embedding approaches the goal embedding under a distance in latent space, executing in receding-horizon fashion. The authors report zero-shot pick-and-place on real robot arms in new environments without task-specific rewards or demonstrations.
Talking points: separating large-scale observational pretraining from small-scale action data; limits include sensitivity to camera placement, goal specification by images, and short planning horizons.

</details>

### Q30. What is LeWorldModel, and why is it notable? `[core]`

<details><summary>Answer</summary>

LeWorldModel (LeWM) is a JEPA world model trained end-to-end from pixels with just two terms: a next-embedding prediction loss and SIGReg as the only anti-collapse regulariser; no EMA target, stop-gradient or frozen pretrained encoder.
Why it matters: previous end-to-end latent world models relied on heuristics (EMA, stop-gradient) or on frozen foundation features (DINO-WM), and end-to-end JEPA training from pixels tended to collapse. With a principled regulariser, the model can be small, the latent compact, and planning (CEM over latent rollouts) much cheaper than with large frozen-feature models, per the authors.
Questions to be ready for: what exactly SIGReg constrains (the aggregate embedding distribution, not per-sample posteriors), how latent quality is evaluated (probing of physical state, rollout error, planning success), and failure modes (action-conditioning shortcuts, compounding error).

*Practise: wm08, wm03*

</details>

### Q31. Compare reconstruction-based and latent-predictive world models. `[core]`

<details><summary>Answer</summary>

- Reconstruction-based (Ha and Schmidhuber, Dreamer, video diffusion world models): dense, stable learning signal; interpretable predictions; but capacity goes into modelling every pixel, including irrelevant and unpredictable detail, and generation is expensive.
- Latent-predictive (TD-MPC, JEPA world models, DINO-WM, V-JEPA 2-AC, LeWM): cheaper, focus on predictable and task-relevant structure, fast planning in compact latents; but need anti-collapse (or reward/value grounding as in TD-MPC), are harder to inspect, and evaluation needs probes or post-hoc decoders.
- Hybrid: latent model plus a decoder trained separately only for visualisation and debugging, with no gradient into the encoder.

</details>

### Q32. How do world models handle stochastic environments, and what does a deterministic latent predictor miss? `[deep]`

<details><summary>Answer</summary>

Options: stochastic latents (RSSM's $z_t$ sampled from a learned prior), latent variables minimised over in an energy-based formulation, discrete tokens with categorical predictions, or generative (diffusion/flow) transition heads.
A deterministic predictor trained with L2 predicts the conditional mean embedding. This is adequate when the encoder has discarded the unpredictable details and the remaining dynamics are near-deterministic (rigid-body manipulation from a fixed camera), and inadequate when task-relevant outcomes are genuinely multimodal (other agents' choices, contact events that may or may not happen): the mean may be an impossible state, and planning on it ignores risk.
For safety, you also want calibrated uncertainty over outcomes; ensembles over predictors approximate epistemic uncertainty, which is a different thing from the aleatoric multimodality above.

</details>

### Q33. Why do autoregressive rollout errors compound, and how is it mitigated? `[core]`

<details><summary>Answer</summary>

Each predicted state is fed back as input, so small errors push the model into regions it never saw during one-step training (a covariate shift in latent space), where errors grow further.
Mitigations:
- Multi-step training: unroll the model for several steps and apply the loss at each (backpropagating through the rollout).
- Noise injection or scheduled sampling on inputs during training.
- Short planning horizons with frequent replanning (MPC), plus a learned terminal value for the long horizon.
- Ensembles to detect when the rollout has left the data support.
- Evaluate error versus horizon, not just one-step error.

*Practise: wm10*

</details>

### Q34. What is the action-conditioning shortcut in world models, and how do you detect it? `[deep]`

<details><summary>Answer</summary>

The predictor learns to largely ignore the action because the next state is mostly predictable from the current state and history (e.g. slow dynamics, or actions correlated with context in offline data), so one-step error is low but predictions barely change with the action, and planning fails.
Detection: counterfactual action sensitivity (roll out the same state with different action sequences and measure the spread of predicted embeddings or probed positions); compare against an action-free baseline; check probe accuracy of action-dependent quantities several steps ahead.
Remedies: action-rich or randomised data collection, multi-step losses where actions accumulate effect, architectural emphasis on actions (e.g. AdaLN conditioning), and regularisation that prevents history copying.

*Practise: wm10*

</details>

## Planning with learned models

### Q35. How does the cross-entropy method work as a planner? `[core]`

<details><summary>Answer</summary>

Sample $N$ action sequences from a Gaussian over the horizon, roll each out in the model, score by total cost, refit the Gaussian's mean and variance to the top-$K$ elites, and repeat for a few iterations; execute the first action (or chunk) and replan from the new observation.
- Derivative-free, parallel, robust to non-smooth costs; works well for short horizons and low-dimensional action spaces.
- Scales poorly with horizon $\times$ action dimension, and the variance can collapse prematurely (add a minimum standard deviation, warm-start from the previous plan shifted by one step, keep some elites).
- Cost in a latent world model is typically distance to a goal embedding, plus other terms.

*Practise: wm11*

</details>

### Q36. How does MPPI work, and what objective does its weighting optimise? `[core]`

<details><summary>Answer</summary>

Sample perturbed action sequences around a nominal plan, weight each by $w_i\propto\exp\big(-(S_i - \min_jS_j)/\lambda\big)$, and update the nominal plan to the weighted average; execute the first action and shift the plan.
The weights solve a KL-regularised control problem: minimising $\mathbb E_q[S(U)] + \lambda \mathrm{KL}(q\Vert p)$ over distributions $q$ of action sequences, with $p$ the sampling distribution, gives $q^\star(U)\propto p(U)\exp(-S(U)/\lambda)$, and MPPI estimates the mean of $q^\star$ by self-normalised importance sampling from $p$. The optimal value is the free energy $-\lambda\log\mathbb E_p[e^{-S/\lambda}]$.
The temperature $\lambda$ interpolates between averaging all samples ($\lambda$ large) and picking the best ($\lambda\to0$). Subtracting $\min S$ is for numerical stability only.

*Practise: wm12*

</details>

### Q37. What are the pros and cons of gradient-based planning through a differentiable world model? `[core]`

<details><summary>Answer</summary>

Optimise the action sequence directly by backpropagating the cost through the unrolled model.
- Pros: scales to high-dimensional action spaces and long horizons far better than sampling; cheap per iteration.
- Cons: the cost landscape through a learned model is non-convex and often rough, so it gets stuck in local minima; gradients through long rollouts vanish or explode; it is the most effective way to find adversarial actions that exploit model errors, because gradients point precisely towards them.
- Common compromise: initialise with a sampling planner (CEM/MPPI) and refine with a few gradient steps, with action bounds and regularisation towards the data distribution.

</details>

### Q38. Why does the planner exploit model errors, and how do you mitigate it? `[core]`

<details><summary>Answer</summary>

Planning is an optimisation of predicted cost over actions, so it preferentially selects action sequences where the model is wrong in the optimistic direction; those are typically out of the training distribution (an instance of the optimiser's curse).
Mitigations:
- Epistemic penalty: train an ensemble of dynamics models and add $\beta\times$ disagreement to the cost (pessimism), or evaluate cost under the worst ensemble member.
- Stay near the data: penalise divergence from a behaviour prior or policy prior, or bound action magnitudes.
- Short horizons, frequent replanning, and a learned value that was itself trained conservatively.
- Calibrated error bounds (e.g. conformal bounds on rollout error) to tighten constraints.
- Evaluate closed-loop, since open-loop rollout error does not reveal exploitation.
The sign of the uncertainty term depends on the goal: a bonus for exploration (information gain), a penalty for safe deployment.

*Practise: wm14, wm13*

</details>

### Q39. How do you enforce constraints or guardrails in sampling-based planning with a learned model? `[deep]`

<details><summary>Answer</summary>

Add constraint costs and use the model's uncertainty to make them conservative.
- Soft constraints: large penalties or barrier terms for predicted violations; simple, but they trade off against task cost.
- Hard constraints: reject or project infeasible samples; if no sample is feasible, fall back to a verified safe action (stop, hover, return).
- Chance constraints: require $P(\text{violation})\le\delta$ over model uncertainty, estimated from an ensemble or tightened by a calibrated error margin (e.g. inflate obstacle distances by a conformal bound on per-horizon prediction error).
- Constraints must be defined on quantities you can predict reliably, so probes from latent to safety variables need their own evaluation.

*Practise: wm13, un09*

</details>

## Evaluating world models

### Q40. How would you evaluate a latent world model? `[core]`

<details><summary>Answer</summary>

At three levels, which can disagree, and always under the shifts you care about.
1. Representation: probes (linear or attentive) from frozen latents to physical state (positions, velocities, contacts); effective rank; sensitivity to nuisances.
2. Prediction: open-loop rollout error versus horizon in probe space (and latent space relative to baselines); calibration of uncertainty estimates over the horizon; action sensitivity.
3. Decision-making: closed-loop planning success, cost and constraint violations, with confidence intervals over many episodes and under distribution shift (new objects, lighting, dynamics).
Low rollout error does not guarantee planning success: errors in decision-relevant directions matter most, and the planner seeks out exactly the regions where the model is wrong.

</details>

### Q41. Why can latent rollout MSE be misleading? `[deep]`

<details><summary>Answer</summary>

Because its scale is set by the learned embedding, not the world.
- A partially collapsed or low-variance latent yields tiny MSE with no predictive content; normalise by the embedding variance, or report the error relative to baselines (copy the last state, predict the mean).
- Latent error is not weighted by task relevance: small errors in the dimensions that encode an obstacle's position can matter more than large errors in texture dimensions.
- It is open-loop on data trajectories, not on the planner's out-of-distribution action sequences.
Report errors in probe space for physically meaningful variables, versus horizon, and correlate them with closed-loop success.

</details>

### Q42. What is RankMe? `[core]`

<details><summary>Answer</summary>

A label-free measure of representation quality: the effective rank of the embedding matrix, $\operatorname{RankMe}(Z) = \exp\big(-\sum_kp_k\log p_k\big)$ with $p_k = \sigma_k(Z)/\sum_j\sigma_j(Z) + \epsilon$ from the singular values.
It ranges from 1 (complete collapse) to $\min(n, d)$ and was shown to correlate with downstream linear-probe performance for joint-embedding methods, so it helps select hyperparameters without labels.
Limits: high rank is necessary, not sufficient (random features are full rank); it depends on the number of samples; comparisons across architectures or embedding widths are less reliable.

*Practise: wm09*

</details>

### Q43. Linear versus attentive probing: what does each measure? `[core]`

<details><summary>Answer</summary>

Both train a small head on frozen features; they measure how accessible information is, not whether it exists.
- Linear probe: tests linear decodability of the target from a pooled feature; low capacity, so differences reflect representation quality, but pooling can discard spatial information.
- Attentive probe: a cross-attention pooling layer (learned query tokens over patch tokens) plus a linear head; used for patch-based encoders such as V-JEPA, where information is spread over tokens.
- Confounds: probe capacity, training budget and hyperparameters; always compare against a random-init encoder and report probe capacity. For world models, probe physically meaningful state, not only class labels.

</details>

## Free energy and active inference

### Q44. Define the variational free energy and its two standard decompositions. `[core]`

<details><summary>Answer</summary>

For observations $o$, latent states $s$, generative model $p(o,s)$ and approximate posterior $q(s)$:

$$F[q] = \mathbb E_{q(s)}[\log q(s) - \log p(o,s)] = \mathrm{KL}\big(q(s)\Vert p(s\mid o)\big) - \log p(o).$$

- Since the KL is non-negative, $F\ge-\log p(o)$: free energy upper-bounds surprise, and minimising it over $q$ performs approximate Bayesian inference. It is the negative ELBO.
- Complexity minus accuracy: $F = \mathrm{KL}\big(q(s)\Vert p(s)\big) - \mathbb E_q[\log p(o\mid s)]$.
In a VAE, amortise $q(s)$ as $q(s\mid o)$ and learn $p$; the VAE loss is the free energy averaged over data.

</details>

### Q45. Define expected free energy and derive its decompositions, stating the assumptions. `[deep]`

<details><summary>Answer</summary>

For a policy $\pi$ and a future time $\tau$, with predictive $q(o_\tau,s_\tau\mid\pi) = p(o_\tau\mid s_\tau)q(s_\tau\mid\pi)$ and a target (preference) distribution $\tilde p$:

$$G(\pi,\tau) = \mathbb E_{q(o_\tau,s_\tau\mid\pi)}\big[\log q(s_\tau\mid\pi) - \log\tilde p(o_\tau,s_\tau)\big],\qquad G(\pi) = \sum_\tau G(\pi,\tau).$$

- If $\tilde p(o,s) = q(s\mid o,\pi)\tilde p(o)$: $G = -\mathbb E_{q(o\mid\pi)}\big[\mathrm{KL}\big(q(s\mid o,\pi)\Vert q(s\mid\pi)\big)\big] - \mathbb E_{q(o\mid\pi)}[\log\tilde p(o)]$, i.e. negative epistemic value (expected information gain, equal to the mutual information $I_q(s;o\mid\pi)$) plus negative pragmatic value (expected log-preference).
- If $\tilde p(o,s) = p(o\mid s)\tilde p(s)$: $G = \mathrm{KL}\big(q(s\mid\pi)\Vert\tilde p(s)\big) + \mathbb E_{q(s\mid\pi)}\big[H[p(o\mid s)]\big]$, i.e. risk (over states) plus ambiguity.
Different papers choose different factorisations and approximations (e.g. risk over outcomes, $\mathrm{KL}(q(o\mid\pi)\Vert\tilde p(o))$, plus ambiguity); state yours. Including model parameters $\theta$ among the latent variables adds a novelty term $I(\theta;o\mid\pi)$, parameter information gain.

</details>

### Q46. How is epistemic value approximated in practice with ensembles? `[deep]`

<details><summary>Answer</summary>

Treat ensemble members as posterior samples of the model parameters; the information gain about $\theta$ from a predicted observation is the mutual information

$$I(o;\theta\mid\pi) = H\big[\mathbb E_\theta p(o\mid\theta,\pi)\big] - \mathbb E_\theta H\big[p(o\mid\theta,\pi)\big],$$

total predictive entropy minus expected (aleatoric) entropy. For Gaussian members the mixture entropy has no closed form, so practical proxies are the variance of the members' predicted means (disagreement) or bounds based on pairwise divergences.
Uses: as an exploration bonus (disagreement-driven exploration such as Plan2Explore) or, with the opposite sign, as a pessimism penalty for safe planning and offline model-based RL (MOPO-style penalties). Caveats: ensemble diversity depends on initialisation and data order; members trained on identical data can agree confidently out of distribution; disagreement in latent space depends on the latent's scale.

*Practise: wm14, un04*

</details>

### Q47. How do MPPI and control-as-inference relate to active inference, and where do they differ? `[deep]`

<details><summary>Answer</summary>

Both minimise a "free energy" over distributions, but different ones.
- MPPI / KL-control: minimise $\mathbb E_q[S] + \lambda \mathrm{KL}(q\Vert p)$ over distributions of action sequences, with a fixed model and a fixed cost; the optimum is a Gibbs distribution. The "free energy" is a log-partition function over actions; there is no information-gain term.
- Active inference: select policies by expected free energy over beliefs about future states and outcomes, which contains an epistemic (information-gain) term in addition to the preference term; the cost is expressed as log-preferences $-\log\tilde p(o)$.
- The link: with preferences $\tilde p(o)\propto e^{-c(o)/\lambda}$ and the epistemic term dropped (or a deterministic, known model, where there is nothing to learn), EFE-based selection reduces to cost minimisation, and a softmax over policies with precision $\gamma$ resembles MPPI's weighting.
Keep the distinction crisp in interviews: equating MPPI with active inference overlooks the epistemic term, which is precisely what makes active inference different.

*Practise: wm12, wm14*

</details>

### Q48. Name open research questions in latent world models and objective-driven AI. `[deep]`

<details><summary>Answer</summary>

These are open questions; present them as such.
- Hierarchy: learning multi-level latent world models (H-JEPA) that support long-horizon hierarchical planning, trained end to end, has not been demonstrated at scale.
- Stochasticity: training JEPA world models with latent variables that capture multimodal futures, without the latent absorbing all information or collapsing.
- Latent geometry: whether an isotropic Gaussian embedding target (optimal for probe risk under the LeJEPA argument) is also a good geometry for dynamics and planning costs.
- Uncertainty: calibrated uncertainty for latent rollouts (what does calibration even mean for a learned latent?), and principled epistemic terms for planning.
- Evaluation: agreed benchmarks linking representation, rollout and closed-loop metrics under shift.
- Safety: guarantees for guardrail costs when the world model is imperfect; verification of learned costs and probes.
- Theory: precise correspondences between regularised JEPAs and variational or active-inference objectives, including which terms match and under what assumptions.

</details>
