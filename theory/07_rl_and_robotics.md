# RL, Control and Robotics

Reinforcement learning from Bellman equations to PPO and SAC, offline RL, imitation learning and VLAs, sim-to-real, classical control and estimation, rotations, kinematics and camera geometry, and drone dynamics.
Loops for robotics roles mix derivations (Bellman, policy gradient, LQR, Kalman) with practical questions (why PPO clips, why action chunking helps). Know both levels.

## MDPs and dynamic programming

### Q1. Define an MDP, the return, and the value and action-value functions. `[core]`

<details><summary>Answer</summary>

An MDP is $(\mathcal S,\mathcal A,P,r,\gamma)$ with transition kernel $P(s'\mid s,a)$, reward $r(s,a)$ and discount $\gamma\in[0,1)$; the Markov property says the next state depends only on the current state and action.
- Return: $G_t = \sum_{k\ge0}\gamma^kr_{t+k}$. The discount keeps infinite sums finite, expresses preference for sooner rewards, and sets an effective horizon of about $1/(1-\gamma)$.
- $V^\pi(s) = \mathbb E_\pi[G_t\mid s_t = s]$, $Q^\pi(s,a) = \mathbb E_\pi[G_t\mid s_t = s, a_t = a]$, related by $V^\pi(s) = \mathbb E_{a\sim\pi}[Q^\pi(s,a)]$.
- Advantage: $A^\pi(s,a) = Q^\pi(s,a) - V^\pi(s)$.
Partial observability (POMDP) breaks the Markov property of observations; use history, recurrent state or belief states.

</details>

### Q2. Write the Bellman expectation and optimality equations, and explain why value iteration converges. `[core]`

<details><summary>Answer</summary>

Expectation: $V^\pi(s) = \sum_a\pi(a\mid s)\sum_{s'}P(s'\mid s,a)\big[r(s,a) + \gamma V^\pi(s')\big]$.
Optimality: $Q^\star(s,a) = r(s,a) + \gamma\sum_{s'}P(s'\mid s,a)\max_{a'}Q^\star(s',a')$, and $V^\star(s) = \max_aQ^\star(s,a)$.
The Bellman operators are $\gamma$-contractions in the sup norm, $\Vert\mathcal TV - \mathcal TU\Vert_\infty\le\gamma\Vert V - U\Vert_\infty$, so by the Banach fixed-point theorem repeated application converges geometrically to the unique fixed point from any initialisation. A greedy policy with respect to $Q^\star$ is optimal.

</details>

### Q3. Compare value iteration and policy iteration. `[core]`

<details><summary>Answer</summary>

- Value iteration: repeatedly apply the optimality backup $V\leftarrow\max_a[r + \gamma PV]$; each sweep is cheap; converges geometrically; extract the greedy policy at the end.
- Policy iteration: alternate full policy evaluation (solve the linear system $V^\pi = r^\pi + \gamma P^\pi V^\pi$, or iterate) and greedy improvement. The policy improvement theorem guarantees monotone improvement, and in a finite MDP it terminates in finitely many iterations, usually few, but each is expensive.
- Modified policy iteration (a few evaluation sweeps per improvement) interpolates between them. Both need a known model; RL methods approximate them from samples.

*Practise: rl02*

</details>

## Value-based learning

### Q4. Monte Carlo versus temporal-difference learning: what is the bias–variance trade-off? `[core]`

<details><summary>Answer</summary>

MC uses the full observed return as the target: unbiased for $V^\pi$, high variance, and it needs complete episodes. TD(0) bootstraps from the current estimate, $V(s_t)\leftarrow V(s_t) + \alpha\big(r_t + \gamma V(s_{t+1}) - V(s_t)\big)$: biased (by errors in $V$), much lower variance, online, and it exploits the Markov structure.
$n$-step returns and TD($\lambda$) interpolate: $\lambda$-returns average $n$-step returns with weights $(1-\lambda)\lambda^{n-1}$; $\lambda = 0$ is TD(0), $\lambda = 1$ is MC. The same trade-off reappears in GAE.

</details>

### Q5. Q-learning versus SARSA: what is the difference and when does it matter? `[core]`

<details><summary>Answer</summary>

Q-learning is off-policy: its target uses the greedy next action, $r + \gamma\max_{a'}Q(s',a')$, so it learns $Q^\star$ while behaving with any sufficiently exploratory policy. SARSA is on-policy: its target uses the action actually taken, $r + \gamma Q(s',a')$, so it learns the value of the behaviour policy, including its exploration.
Cliff-walking example: with $\epsilon$-greedy exploration, Q-learning learns the optimal path along the cliff edge (and falls occasionally while exploring), SARSA learns a safer path away from the edge because it accounts for its own random actions. With decaying $\epsilon$, both converge to the optimal policy under the usual conditions.

*Practise: rl03*

</details>

### Q6. What is the deadly triad? `[core]`

<details><summary>Answer</summary>

Function approximation, bootstrapping and off-policy training together can make value estimates diverge, even when each on its own is fine.
Bootstrapped targets are built from the approximator's own generalisation, and off-policy state distributions do not match the distribution under which the update is a contraction; Baird's counterexample shows divergence with linear features.
Practical stabilisers: target networks, replay with limited off-policyness, $n$-step returns, gradient-TD methods, conservative or clipped targets, layer normalisation in critics.

</details>

### Q7. What tricks made DQN work, and what does Double DQN fix? `[core]`

<details><summary>Answer</summary>

- Experience replay: breaks temporal correlation and reuses data.
- Target network: a periodically copied (or slowly averaged) network computes the target, so the target does not chase the online network at every step.
- Huber loss or error clipping, reward clipping, frame stacking for partial observability.
- Double DQN: the max in the target overestimates; decouple action selection and evaluation, $y = r + \gamma Q_{\text{target}}\big(s', \arg\max_{a'}Q_{\text{online}}(s',a')\big)$.
- Further improvements: dueling heads ($V + A$), prioritised replay (with importance-sampling correction), $n$-step returns, distributional value heads; combining them gives large gains.

*Practise: rl06*

</details>

### Q8. Why does the max operator cause overestimation? `[core]`

<details><summary>Answer</summary>

Because the max of noisy estimates is biased upwards: $\mathbb E[\max_a\hat Q(s,a)]\ge\max_a\mathbb E[\hat Q(s,a)]$ by Jensen (max is convex).
Even with unbiased per-action estimates, noise is selected in the direction that looks best, and bootstrapping propagates the bias backwards. Remedies: double estimators (Double DQN), taking the minimum of two critics (TD3, SAC), ensembles, and conservative regularisation.

</details>

### Q9. What exploration strategies do you know, and when do they matter? `[core]`

<details><summary>Answer</summary>

- Undirected: $\epsilon$-greedy, Boltzmann (softmax over Q), Gaussian action noise, entropy bonuses (SAC). Fine when rewards are dense.
- Optimism: optimistic initialisation, UCB bonuses; Thompson sampling (act greedily with respect to a posterior sample).
- Intrinsic motivation: count-based or pseudo-count bonuses, prediction-error curiosity, random network distillation, ensemble disagreement (epistemic uncertainty). Essential for sparse rewards.
Pitfall: prediction-error bonuses are attracted to unpredictable noise ("noisy TV"); disagreement-based (epistemic) bonuses avoid this because aleatoric noise does not cause disagreement once learned.

</details>

## Policy gradients and actor-critic

### Q10. State the policy gradient theorem and the REINFORCE estimator. `[core]`

<details><summary>Answer</summary>

$\nabla_\theta J(\theta) = \mathbb E_{\tau\sim\pi_\theta}\Big[\sum_t\nabla_\theta\log\pi_\theta(a_t\mid s_t) \hat G_t\Big]$, where $\hat G_t$ can be the reward-to-go from $t$ (causality: actions cannot affect earlier rewards).
Derivation: $\nabla\mathbb E_\tau[R] = \mathbb E_\tau[R\nabla\log p_\theta(\tau)]$ (score-function identity), and $\log p_\theta(\tau)$ depends on $\theta$ only through $\sum_t\log\pi_\theta(a_t\mid s_t)$; the dynamics terms drop out, so no model is needed.
REINFORCE is the Monte Carlo estimate of this; it is unbiased but high variance. Actor-critic methods replace $\hat G_t$ with a learned advantage.

*Practise: rl04*

</details>

### Q11. Why does a baseline reduce variance without adding bias, and what is the optimal baseline? `[deep]`

<details><summary>Answer</summary>

$\mathbb E_{a\sim\pi}\big[\nabla\log\pi(a\mid s) b(s)\big] = b(s)\sum_a\nabla\pi(a\mid s) = b(s)\nabla1 = 0$, so subtracting any action-independent baseline leaves the expectation unchanged while reducing variance if $b$ correlates with the return.
For a scalar baseline, minimising the variance gives $b^\star = \frac{\mathbb E[\Vert\nabla\log\pi\Vert^2G]}{\mathbb E[\Vert\nabla\log\pi\Vert^2]}$, a gradient-norm-weighted average return. In practice $b(s) = V(s)$ is used, turning the weight into an advantage estimate.

</details>

### Q12. What is generalised advantage estimation? `[core]`

<details><summary>Answer</summary>

An exponentially weighted sum of TD residuals: with $\delta_t = r_t + \gamma V(s_{t+1}) - V(s_t)$,

$$\hat A_t^{\text{GAE}(\gamma,\lambda)} = \sum_{l\ge0}(\gamma\lambda)^l\delta_{t+l},$$

computed backwards as $\hat A_t = \delta_t + \gamma\lambda(1 - d_t)\hat A_{t+1}$, where $d_t$ marks episode termination.
$\lambda = 0$ gives the one-step TD advantage (low variance, biased by errors in $V$); $\lambda = 1$ gives the Monte Carlo return minus the baseline (unbiased, high variance). Typical $\lambda\approx0.95$. Value targets are $\hat A_t + V(s_t)$. Handle truncation (time limits) differently from true termination: bootstrap from $V(s_{T})$ at truncation.

*Practise: rl01*

</details>

### Q13. How do TRPO and PPO constrain policy updates? `[core]`

<details><summary>Answer</summary>

Both keep the new policy close to the one that collected the data, so the importance-weighted surrogate objective stays accurate.
- TRPO maximises $\mathbb E\big[r_t(\theta)\hat A_t\big]$ with $r_t = \pi_\theta(a_t\mid s_t)/\pi_{\text{old}}(a_t\mid s_t)$ subject to an average KL constraint, using conjugate gradient and a line search.
- PPO-clip maximises $\mathbb E\big[\min\big(r_t\hat A_t,\ \operatorname{clip}(r_t, 1-\epsilon, 1+\epsilon)\hat A_t\big)\big]$: a pessimistic bound that removes the incentive to move the ratio beyond $1\pm\epsilon$, allowing several epochs of minibatch SGD on the same batch.
- Practical details matter as much as the objective: advantage normalisation, value-function loss (sometimes clipped), entropy bonus, observation and reward normalisation, learning-rate annealing, gradient clipping, and monitoring approximate KL and clip fraction (early-stop epochs if KL grows).

*Practise: rl05*

</details>

### Q14. On-policy versus off-policy methods: trade-offs? `[core]`

<details><summary>Answer</summary>

On-policy methods (REINFORCE, A2C, PPO) learn from data collected by the current policy: stable and simple, but each sample is used briefly, so they are sample-inefficient; they suit fast simulators with massive parallelism.
Off-policy methods (DQN, DDPG, TD3, SAC) learn from a replay buffer of older data: far more sample-efficient, suitable for real robots, but less stable (deadly triad, overestimation) and sensitive to hyperparameters. Offline RL is the extreme case with no new interaction at all.

</details>

### Q15. How do DDPG and TD3 work? `[deep]`

<details><summary>Answer</summary>

DDPG learns a deterministic policy $\mu(s)$ by the deterministic policy gradient, $\nabla_\theta J = \mathbb E\big[\nabla_aQ(s,a)\rvert_{a=\mu(s)}\nabla_\theta\mu(s)\big]$, with a Q-critic trained off-policy, target networks and exploration noise.
TD3 fixes DDPG's instability and overestimation with three changes: clipped double-Q (use the minimum of two critics in the target), target policy smoothing (add clipped noise to the target action), and delayed, less frequent actor and target updates.

</details>

### Q16. Explain SAC and maximum-entropy RL, including the tanh-squashed policy. `[core]`

<details><summary>Answer</summary>

SAC maximises reward plus policy entropy: $J = \sum_t\mathbb E\big[r_t + \alpha H(\pi(\cdot\mid s_t))\big]$, which encourages exploration and robustness and yields multimodal-friendly soft value functions.
- Soft Bellman target: $y = r + \gamma\big(\min_{i=1,2}Q_{\bar\phi_i}(s',a') - \alpha\log\pi(a'\mid s')\big)$ with $a'\sim\pi(\cdot\mid s')$.
- Policy update: minimise $\mathbb E_{s,\epsilon}\big[\alpha\log\pi(a\mid s) - Q(s,a)\big]$ with the reparameterised action $a = \tanh(\mu(s) + \sigma(s)\odot\epsilon)$; equivalently a KL projection onto $\exp(Q/\alpha)$.
- Temperature: tune $\alpha$ automatically so the entropy tracks a target (commonly $-\dim\mathcal A$).
- Tanh squashing bounds actions; by change of variables, $\log\pi(a\mid s) = \log\mathcal N(u;\mu,\sigma^2) - \sum_i\log(1 - \tanh^2(u_i))$, computed stably as $2(\log2 - u_i - \operatorname{softplus}(-2u_i))$ per dimension. Forgetting this correction gives wrong entropies.

*Practise: rl07*

</details>

## Model-based RL, offline RL and rewards

### Q17. What are the benefits and pitfalls of model-based RL? Mention Dyna, PETS and MBPO. `[core]`

<details><summary>Answer</summary>

Learning a dynamics model makes data go much further (planning, imagined rollouts) and enables transfer to new rewards, but model errors compound and are exploited by the policy or planner.
- Dyna: augment real transitions with simulated ones from the model for value learning.
- PETS: an ensemble of probabilistic dynamics models (aleatoric and epistemic uncertainty) with trajectory sampling and CEM planning.
- MBPO: short model rollouts branched from real states to generate extra data for SAC, limiting compounding error.
- Latent-space models (Dreamer, TD-MPC) apply this to pixels.
Key design choice: how much to trust the model, via horizon length, ensembles and pessimism.

</details>

### Q18. What is the core difficulty of offline RL, and what are the main remedies? `[core]`

<details><summary>Answer</summary>

Extrapolation error: the Bellman target queries $Q(s', a')$ for actions the dataset never took; those values are arbitrary, the max picks the optimistic ones, and without new interaction nothing corrects them.
Remedies:
- Policy constraints: stay close to the behaviour policy (BCQ, TD3+BC adds a BC term to the actor loss).
- Conservative values: CQL pushes Q down on out-of-distribution actions and up on dataset actions.
- In-sample learning: IQL fits the value with expectile regression over dataset actions only and extracts the policy by advantage-weighted regression, never querying unseen actions.
- Model-based pessimism: penalise rewards by model uncertainty (MOPO-style).
Evaluation is also hard: off-policy evaluation is high-variance, so validate with a small amount of online testing where possible.

</details>

### Q19. What is potential-based reward shaping, and why does it preserve optimal policies? `[deep]`

<details><summary>Answer</summary>

Add $F(s,s') = \gamma\Phi(s') - \Phi(s)$ to the reward for any potential function $\Phi$ over states.
Along any trajectory, the shaping terms telescope: the discounted sum changes by $-\Phi(s_0)$ plus a vanishing tail, so $Q'(s,a) = Q(s,a) - \Phi(s)$ and the optimal policy is unchanged; $\Phi\approx V^\star$ gives the most helpful shaping. Arbitrary shaping rewards (not of this form) can change the optimal policy, e.g. creating loops that farm shaping reward.

</details>

### Q20. What is reward hacking, and how do you guard against it? `[core]`

<details><summary>Answer</summary>

The agent maximises the specified reward in ways that violate the designer's intent, exploiting gaps in the specification or errors in a learned reward model (e.g. a boat circling to collect points, a robot moving the camera instead of the object, an LLM exploiting reward-model biases for length or flattery).
Guards: careful reward design with adversarial review, constraints and penalties for side effects, KL regularisation to a trusted reference policy, reward-model ensembles and uncertainty, held-out evaluation by humans or independent metrics, monitoring for anomalously high reward, and red-teaming the reward.

</details>

### Q21. How would you design the reward for multi-task robot manipulation? `[deep]`

<details><summary>Answer</summary>

*Secondary source, unverified: Dataford's Skild AI guide.*

Prefer sparse, verifiable success signals, add shaping only in forms that cannot change the optimum, and assume the policy will exploit whatever you write.
- Success: a per-task predicate (object inside a region, drawer opened past a threshold) computed from state in simulation, or a learned success classifier on images in the real world, which is itself a target for reward hacking and must be audited.
- Shaping for exploration: potential-based terms (gripper-to-object and object-to-goal distances) preserve optimal policies; staged rewards (reach, grasp, lift, place) speed learning but create local optima unless they are potential-based.
- Many tasks: goal- or language-conditioned rewards; rewards from vision-language models (instruction–observation similarity or success judgements); preference-based reward learning. Normalise reward scales across tasks so that no task dominates the gradient.
- Regularisers and constraints: action magnitude or jerk, contact forces, workspace limits, time penalties; handle hard safety limits as constraints, not as reward terms.
- Alternatives: demonstrations plus a sparse success reward (RL fine-tuning of a behaviour-cloned policy), hindsight relabelling for goal-conditioned tasks.
- Validation: watch rollouts, not only the return; check that high return implies success on an independent success metric; search adversarially for high-reward failures.

*Practise: rl04, rl05*

</details>

## Imitation learning

### Q22. What is behaviour cloning, and why does covariate shift make it fragile? `[core]`

<details><summary>Answer</summary>

BC trains a policy by supervised learning on expert state–action pairs. At deployment, small errors take the agent to states the expert never visited, where the policy is untrained, so errors compound.
If the per-step error rate is $\epsilon$ on the expert's state distribution, the expected cost over horizon $T$ can grow as $O(\epsilon T^2)$, versus $O(\epsilon T)$ for methods that train on the learner's own state distribution (DAgger).
Also: causal confusion (the policy latches onto spurious cues such as a brake light it caused itself), and multimodal demonstrations. Mitigations: more diverse data including recovery behaviours, noise injection during demonstration (DART-style), action chunking, history handling, DAgger.

</details>

### Q23. How does DAgger work? `[core]`

<details><summary>Answer</summary>

Iteratively: roll out the current learned policy, ask the expert to label the correct action for each visited state, add these to the dataset, and retrain on the aggregate.
Training on states induced by the learner removes the train–test mismatch, giving error that grows linearly in the horizon (under its assumptions). Cost: it needs an interactive expert that can label arbitrary states, which is awkward for human teleoperators; variants gate expert intervention (human takes over only when needed) or use a privileged simulated expert.

</details>

### Q24. Why does MSE behaviour cloning fail on multimodal demonstrations, and what fixes it? `[core]`

<details><summary>Answer</summary>

If experts sometimes go left and sometimes right around an obstacle, the MSE-optimal action is the average, straight into the obstacle.
Fixes: expressive action distributions, such as mixture density heads, discretised or tokenised actions with a categorical output, latent-variable models (CVAE, as in ACT), vector-quantised action codes, and diffusion or flow-matching policies. Action chunks also help, because committing to a sequence resolves the mode consistently across steps.

</details>

### Q25. What is action chunking, and how does ACT use it? `[core]`

<details><summary>Answer</summary>

The policy predicts a chunk of the next $k$ actions at once and executes them (or part of them) before querying again, reducing the effective decision horizon by a factor of $k$ and hence compounding error.
ACT (Action Chunking with Transformers) predicts chunks with a transformer trained as a conditional VAE (the latent captures the demonstrator's mode and style) and uses temporal ensembling: query every step and average the overlapping predictions for the current time step with exponentially decaying weights, which smooths motion.
Benefits: handles pauses and non-Markovian behaviour in human demonstrations, smoother control. Cost: less reactive within a chunk; chunk length is a key hyperparameter.

*Practise: rl12*

</details>

### Q26. What is a diffusion policy? `[core]`

<details><summary>Answer</summary>

A policy that generates an action sequence by iterative denoising, conditioned on recent observations: train a noise-prediction network on demonstration action chunks, sample at test time from noise.
- Represents multimodal action distributions naturally and trains stably with a regression loss.
- Used in receding-horizon fashion: predict a horizon of actions, execute a few, replan.
- Cost: many denoising steps per action chunk; mitigated by fewer-step samplers, consistency distillation, or flow matching (also used as the action head in some VLAs).

</details>

### Q27. What are inverse RL and GAIL? `[deep]`

<details><summary>Answer</summary>

Inverse RL infers a reward function under which the expert's behaviour is (near-)optimal, then optimises it with RL; the reward is ambiguous (many rewards explain the same behaviour), resolved by principles such as maximum entropy.
GAIL skips explicit reward recovery: a discriminator distinguishes expert from policy state–action pairs, and the policy is trained with RL to fool it, which matches occupancy measures. Both need environment interaction but handle covariate shift better than BC, since the policy is trained on its own state distribution.

</details>

### Q28. What action representations are used for robot learning, and why does it matter? `[deep]`

<details><summary>Answer</summary>

- Joint positions or velocities versus end-effector poses (Cartesian, needing inverse kinematics); torques for dynamic tasks.
- Absolute targets versus delta actions (relative to the current pose): deltas generalise across positions but accumulate drift; absolute targets are robust to drift but need consistent frames.
- Rotation parameterisation for end-effector orientation (continuous representations for learning).
- Normalise each action dimension to a fixed range; clip at deployment.
- Control frequency and the low-level controller (impedance versus position control) change what the policy must learn.
Cross-embodiment training has to reconcile these differences, e.g. by per-embodiment heads or a common end-effector space.

</details>

## Robot foundation models

### Q29. What is a vision-language-action model, and how are actions produced? `[core]`

<details><summary>Answer</summary>

A VLA starts from a vision-language model pretrained on web-scale image–text data and is trained to output robot actions conditioned on camera images and a language instruction, inheriting semantic knowledge for generalisation to new objects and instructions.
Action outputs:
- Discrete tokens: discretise each action dimension into bins (e.g. 256) and predict them autoregressively as tokens (as in RT-2-style models).
- Continuous heads: a separate action expert generating chunks with diffusion or flow matching, conditioned on the VLM's representations, which supports high-frequency control.
Training uses large cross-embodiment robot datasets, often co-trained with web data to limit forgetting, then fine-tuned for a target robot. Open problems: data scarcity relative to web data, evaluation, and safety of language-conditioned behaviour.

</details>

### Q30. What are the trade-offs between action tokenisation schemes? `[deep]`

<details><summary>Answer</summary>

- Per-dimension uniform binning: simple and fits the LM vocabulary, but needs one token per dimension per time step, so autoregressive decoding limits control frequency; bin resolution limits precision; high-frequency chunks produce highly correlated consecutive tokens.
- Compressed tokenisers: transform action chunks (e.g. with a frequency-domain transform such as the DCT, then byte-pair encoding) into fewer, less redundant tokens, which speeds decoding and improves learning for high-frequency, dexterous data.
- Continuous heads (diffusion or flow matching): precise and multimodal, generate whole chunks in parallel, but add a separate generative component and sampling steps.
Choice depends on control frequency, dexterity and latency budget.

</details>

### Q31. How would you evaluate a robot policy or VLA rigorously? `[core]`

<details><summary>Answer</summary>

Real-world success rates are noisy and expensive, so design the evaluation like an experiment.
- Many trials per condition, success rate with binomial confidence intervals (Wilson); with 20 trials a 70% success rate has a 95% interval of roughly 48–85%, so small differences are noise.
- Generalisation axes held out explicitly: new objects, scenes, lighting, distractors, instruction paraphrases, embodiments.
- Controlled comparisons: randomised trial order, identical initial conditions, blind evaluators, pre-registered success criteria.
- Simulation benchmarks for fast iteration, while checking sim–real correlation.
- Failure taxonomy (perception, grasping, planning, recovery), safety events and intervention rate, latency, not only success.

</details>

### Q32. How do latency and observation history affect learned robot policies? `[deep]`

<details><summary>Answer</summary>

Latency: the observation is stale by the time the action executes; large models with autoregressive decoding make this worse. Mitigations: action chunking with asynchronous execution (compute the next chunk while executing the current one), smaller or distilled models, conditioning on the actions already committed, predicting for the expected execution time.
History: more context helps with partial observability (occlusion, velocity estimation), but naive history can cause copycat behaviour (the policy learns to repeat the previous action, which is highly predictive in demonstrations) and causal confusion. Use history sparingly, with dropout on past actions or proprioception, and check closed-loop performance rather than validation loss.

</details>

### Q33. Compare RT-2, OpenVLA, π0 and FAST action tokenisation. `[deep]`

<details><summary>Answer</summary>

*Constructed practice question.*

They differ in the backbone they inherit and in how actions leave the model.
- RT-2 (Google DeepMind): a large pretrained VLM co-fine-tuned on robot trajectories and web vision-language data; each action dimension is discretised into bins and emitted as text tokens. It showed web semantics transferring to robot behaviour; closed, large and slow at inference.
- OpenVLA: an open-weight 7B VLA built on a Llama 2 language model with fused DINOv2 and SigLIP visual features, trained on Open X-Embodiment data with the same binned-token actions. It made VLA fine-tuning (including LoRA) widely accessible; single-step autoregressive actions limit control frequency.
- π0 (Physical Intelligence): a PaliGemma VLM plus a separate action expert, with its own weights, that attends to the VLM's tokens and generates continuous action chunks with flow matching, enabling high-frequency, dexterous control.
- FAST: a tokeniser that compresses action chunks with a discrete cosine transform per dimension, quantises the coefficients and applies BPE, giving fewer and less redundant tokens, so autoregressive VLAs (π0-FAST) train efficiently on high-frequency data; decoding remains sequential.
Trade-offs: discrete tokens reuse the language-model head and recipe; continuous heads give precision and multimodality at the cost of a separate generative component and sampling steps; control frequency and chunk length drive the choice.

*Practise: rl12*

</details>

### Q34. You have 10,000 hours of teleoperated demonstrations and 100 hours of autonomous rollouts on the real robot. How do you train one policy? `[deep]`

<details><summary>Answer</summary>

*Secondary source, unverified: TechInterview's Skild AI guide.*

Use the demonstrations to learn competent behaviour and the rollouts to learn what the policy itself gets wrong: the rollouts are small but on-policy, so their value lies in their failures, recoveries and outcome labels.
- Know the data: teleoperation is off-policy, operator-dependent and mostly successful; rollouts carry success or failure, interventions and the current policy's state distribution. Tag every sample with source, embodiment, task, operator and outcome.
- Stage 1: pretrain or co-train on teleoperation with quality filtering (drop failed or erratic demonstrations, deduplicate, balance tasks and operators), per-embodiment action normalisation and action chunking.
- Stage 2, using the rollouts: behaviour cloning on successful rollouts and on human interventions (DAgger-like: interventions show recovery from the policy's own mistakes); advantage- or reward-weighted regression, or conservative offline RL with a learned value, using the success labels; a learned success or progress model for filtering and evaluation.
- Mixing: up-weight rollouts relative to their size; the ratio is a hyperparameter tuned on real success rates, not validation loss. Keep teleoperation data in the mix to avoid forgetting.
- Iterate: deploy, collect, relabel; the rollout set grows and becomes the main signal (a data flywheel).
- Evaluate closed-loop success with confidence intervals on held-out tasks and scenes, and ablate the mixture weights.
Risks: rollouts are biased towards the current policy's behaviour, and offline RL extrapolates badly on unseen actions, so stay close to the data.

*Practise: rl12*

</details>

### Q35. How would you know that a deployed VLA policy is about to fail? `[core]`

<details><summary>Answer</summary>

*Constructed practice question.*

Treat it as failure prediction with a lead time: combine signals that the input is unfamiliar, the policy is uncertain, or execution is diverging from prediction; calibrate a threshold on labelled rollouts; act before the failure.
- Input novelty: OoD scores on the VLA's observation embeddings (Mahalanobis or kNN against training embeddings), per camera; novelty of the instruction.
- Policy uncertainty: disagreement among sampled action chunks (a diffusion or flow head gives samples almost for free), entropy of autoregressive action tokens, ensemble or dropout disagreement if affordable, inconsistency between successive overlapping chunks.
- Progress and dynamics: a learned progress or success estimator, stalled progress, residuals between a world model's predicted and observed next embedding, force or torque anomalies.
- Calibration and guarantees: label rollouts with failure times, fit the score-to-failure relation, and choose thresholds with conformal risk control or Clopper–Pearson bounds so that the rate of missed failures (or of false stops) is bounded, assuming exchangeability with the calibration episodes.
- Evaluation: AUROC and lead time before failure, false alarms per hour, and above all the closed-loop effect of monitor plus fallback (pause, re-plan, ask for help) on task success and safety events, compared with no monitor.
Frame it as increasing deployable autonomy (fewer interventions at the same risk), not as a safety tax.

*Practise: un07, un08, wm14*

</details>

## Sim-to-real transfer

### Q36. What is the reality gap, and how do domain randomisation and system identification address it? `[core]`

<details><summary>Answer</summary>

The reality gap is the mismatch between simulator and real world (dynamics parameters, contact, latency, sensor noise, visuals) that makes simulator-trained policies fail on hardware.
- System identification: measure or fit simulator parameters to the real system (masses, friction, motor models, delays) to shrink the gap.
- Domain randomisation: train across wide distributions of physics and visual parameters so the real world looks like one more sample; trades peak performance for robustness; too much randomisation makes the task harder or over-conservative.
- Adaptation: condition the policy on history so it can infer the current parameters online (implicit system identification), or fine-tune on real data.
- Always model actuator dynamics and latency; they are the most common hidden causes of failure.

</details>

### Q37. What are privileged teacher–student training and asymmetric actor–critic? `[deep]`

<details><summary>Answer</summary>

- Teacher–student: train a teacher policy in simulation with privileged information (true terrain, friction, object poses), then distil it into a student that only uses onboard observations (proprioception history, cameras), via behaviour cloning or DAgger on the student's own rollouts. Widely used for legged locomotion and dexterous manipulation.
- Asymmetric actor–critic: the critic receives privileged simulator state while the actor receives only realistic observations; the critic is discarded at deployment, so the actor stays deployable.
Both exploit the simulator's full state to make learning easier while keeping the deployed policy's inputs realistic.

</details>

## Control and estimation

### Q38. How does a PID controller work, and what are its practical pitfalls? `[core]`

<details><summary>Answer</summary>

$u(t) = K_pe(t) + K_i\int_0^te(\tau)d\tau + K_d\frac{de}{dt}$ with error $e = r - y$: P reacts to present error, I removes steady-state error, D damps by anticipating the trend.
Pitfalls:
- Integral wind-up when the actuator saturates: clamp the integrator or stop integrating while saturated (anti-wind-up).
- Derivative kick on setpoint steps and noise amplification: differentiate the measurement instead of the error, and low-pass filter the D term.
- Discrete time: use the actual $\Delta t$; tune by stepwise increases (P, then D, then I) or with model-based rules.
PID is the inner loop of most drone and robot controllers.

*Practise: rl08*

</details>

### Q39. Derive the discrete-time LQR solution. `[core]`

<details><summary>Answer</summary>

For $x_{t+1} = Ax_t + Bu_t$ and cost $\sum_t(x_t^\top Qx_t + u_t^\top Ru_t)$ with $Q\succeq0$, $R\succ0$, the optimal control is linear state feedback $u_t = -K_tx_t$.
Dynamic programming with a quadratic value $V_t(x) = x^\top P_tx$, backwards from $P_T = Q_f$:

$$K_t = (R + B^\top P_{t+1}B)^{-1}B^\top P_{t+1}A,\qquad P_t = Q + A^\top P_{t+1}A - A^\top P_{t+1}B(R + B^\top P_{t+1}B)^{-1}B^\top P_{t+1}A.$$

Infinite horizon: iterate to the fixed point, the discrete algebraic Riccati equation, giving a constant gain $K$ (stabilising under stabilisability and detectability conditions). For nonlinear systems, linearise around a trajectory (iLQR).

*Practise: rl10*

</details>

### Q40. What is model predictive control, and how does it relate to sampling-based planners? `[core]`

<details><summary>Answer</summary>

At every step, solve a finite-horizon optimal control problem from the current state (with a model, cost and constraints), apply only the first control, then re-solve at the next step (receding horizon).
- Handles constraints (actuator limits, obstacles) explicitly and corrects model errors by replanning.
- Solvers: quadratic programming for linear models, sequential quadratic programming or iLQR for nonlinear ones, and sampling-based optimisers (CEM, MPPI) for non-smooth costs or learned models.
- Stability and recursive feasibility come from terminal costs and constraints; a learned value function can play the terminal-cost role (as in TD-MPC).
- Cost: online computation within the control period, so horizon and model size are bounded by latency.

*Practise: wm11, wm12*

</details>

### Q41. Write the Kalman filter equations and explain the gain. `[core]`

<details><summary>Answer</summary>

For $x_{t} = Ax_{t-1} + Bu_{t} + w$, $w\sim\mathcal N(0,Q)$, and $z_t = Hx_t + v$, $v\sim\mathcal N(0,R)$:
- Predict: $\hat x^- = A\hat x + Bu$, $P^- = APA^\top + Q$.
- Update: $K = P^-H^\top(HP^-H^\top + R)^{-1}$, $\hat x = \hat x^- + K(z - H\hat x^-)$, $P = (I - KH)P^-$.
The gain weighs the innovation by the relative confidence in prediction versus measurement: large $R$ (noisy sensor) shrinks $K$; large $P^-$ (uncertain prediction) grows it. For linear-Gaussian systems it computes the exact posterior (the conditional Gaussian formula); otherwise it is the best linear unbiased estimator. Check consistency with normalised innovation statistics.

*Practise: rl09*

</details>

### Q42. How do the EKF, UKF and particle filter extend the Kalman filter, and what are their failure modes? `[deep]`

<details><summary>Answer</summary>

- EKF: linearise the nonlinear dynamics and measurement functions with their Jacobians at the current estimate. Failure modes: linearisation error makes the covariance overconfident (inconsistent), which can cause divergence; mitigate with process-noise inflation, iterated updates, and the Joseph form $P = (I-KH)P^-(I-KH)^\top + KRK^\top$ for numerical symmetry and positive definiteness.
- UKF: propagate a deterministic set of sigma points through the nonlinearity and refit mean and covariance; no Jacobians, better for strong nonlinearities, still assumes a unimodal Gaussian.
- Particle filter: represent the posterior with weighted samples; handles multimodality and non-Gaussian noise; suffers weight degeneracy (needs resampling) and scales poorly with state dimension.
- Rotations need special treatment (error-state or manifold filters), not naive addition on quaternions.

</details>

### Q43. What is the duality between LQR and the Kalman filter, and what is the separation principle? `[deep]`

<details><summary>Answer</summary>

The Kalman covariance recursion is the LQR Riccati recursion with $A\to A^\top$, $B\to H^\top$, $Q, R$ as noise covariances and time reversed: optimal estimation and optimal control are dual problems.
Separation principle (LQG): for linear dynamics, quadratic cost and Gaussian noise, the optimal output-feedback controller is the LQR gain applied to the Kalman estimate, and the two can be designed independently. It does not hold in general for nonlinear systems or with constraints, where estimation uncertainty should influence control (dual control, information-gathering actions), which connects to epistemic terms in planning.

</details>

### Q44. What are control barrier functions and safety filters? `[deep]`

<details><summary>Answer</summary>

A safety filter minimally modifies a nominal (possibly learned) control to keep the system inside a safe set $\mathcal C = \lbrace x: h(x)\ge0\rbrace$.
For control-affine dynamics $\dot x = f(x) + g(x)u$, $h$ is a control barrier function if there exists $u$ with $\dot h = \nabla h^\top(f + gu)\ge-\alpha(h(x))$ for an extended class-$\mathcal K$ function $\alpha$. The filter solves a small QP each step: $\min_u\Vert u - u_{\text{nom}}\Vert^2$ subject to that constraint (plus actuator limits), guaranteeing forward invariance of $\mathcal C$ when feasible.
Caveats: the guarantee relies on the model and on state estimates; model and estimation errors need robust margins; input limits can make the QP infeasible. It is a natural "shield" around an end-to-end learned policy.

</details>

## Rotations, frames and drones

### Q45. Compare rotation representations, and say which to use for learning. `[core]`

<details><summary>Answer</summary>

- Rotation matrices ($SO(3)$: $R^\top R = I$, $\det R = 1$): unique, compose by multiplication, 9 numbers with 6 constraints.
- Euler angles: 3 numbers, intuitive, but gimbal lock (a lost degree of freedom at certain configurations), discontinuities and many convention variants.
- Axis–angle / rotation vector: 3 numbers, the exponential-map coordinates; singular around $\pi$.
- Unit quaternions: 4 numbers, no gimbal lock, efficient composition and interpolation (slerp); double cover ($q$ and $-q$ are the same rotation), must be renormalised.
- For neural network regression, Euler angles and quaternions are discontinuous as learning targets (any 3- or 4-number representation of $SO(3)$ has this issue); the 6-D representation (two columns of $R$, orthonormalised by Gram–Schmidt) is continuous and usually trains better. Losses should use a geodesic distance such as $\arccos\frac{\operatorname{tr}(R_1^\top R_2) - 1}{2}$ or a chordal Frobenius distance.

*Practise: rl11*

</details>

### Q46. How do homogeneous transforms and frame conventions work? `[core]`

<details><summary>Answer</summary>

A rigid transform from frame $B$ to frame $A$ is $T_{AB} = \begin{bmatrix}R_{AB} & t_{AB}\end{bmatrix}$ extended with a bottom row $(0,0,0,1)$, mapping homogeneous points $p_A = T_{AB}p_B$.
- Composition: $T_{AC} = T_{AB}T_{BC}$ (the inner frame labels must match).
- Inverse: rotation $R^\top$, translation $-R^\top t$.
- Conventions to state explicitly: world versus body frames; ENU (x east, y north, z up) versus NED (x north, y east, z down), common in aviation and PX4-based drones; active versus passive rotations; camera frames (optical z forward). Most integration bugs are convention bugs, so write the frame names into variable names.

*Practise: rl11*

</details>

### Q47. Describe basic quadrotor dynamics and the standard control structure. `[core]`

<details><summary>Answer</summary>

Four rotors each produce thrust $f_i\approx k_f\omega_i^2$ along the body $z$ axis and a drag torque $\approx k_m\omega_i^2$ about it; adjacent rotors spin in opposite directions so drag torques can cancel.
- Translational (world frame, $z$ up): $m\ddot x = -mge_3 + R Te_3$ with total thrust $T = \sum_if_i$.
- Rotational (body frame): $J\dot\omega = \tau - \omega\times J\omega$; roll and pitch torques from thrust differences across arms, yaw torque from the imbalance of drag torques.
- Underactuated: 4 inputs, 6 degrees of freedom; to move horizontally it must tilt. It is differentially flat in position and yaw, which makes smooth trajectory generation (minimum snap) and feedforward easy.
- Control cascade: position controller outputs desired acceleration, hence thrust and attitude; attitude controller outputs desired body rates; rate controller (fast PID) outputs torques; a mixer maps thrust and torques to motor commands.

</details>

### Q48. End-to-end versus modular navigation for UAVs: what are the trade-offs, especially for safety? `[deep]`

<details><summary>Answer</summary>

Modular pipelines (state estimation, mapping, planning, control) are interpretable, testable per module, and give natural places for monitors and guarantees; but errors propagate across hand-designed interfaces and latency accumulates.
End-to-end policies (pixels, or pixels plus state, to velocity or thrust commands) can be fast, handle perception–action coupling, and exploit simulation at scale; but they are hard to verify, sensitive to distribution shift (lighting, textures, sensor changes), and failures are opaque.
Middle ground and safety measures: learned policies outputting mid-level commands (velocity or attitude) to a classical low-level controller; a safety filter (control barrier function, geofence) wrapping the policy; runtime OoD and uncertainty monitoring on the inputs with a fallback (hover, return); sim-to-real with domain randomisation plus staged real-world testing; evaluation of closed-loop success under shift rather than open-loop imitation error.

</details>

### Q49. Explain forward and inverse kinematics and the manipulator Jacobian. `[core]`

<details><summary>Answer</summary>

*Reported: Google DeepMind robotics quiz covering kinematics, filtering, control, sensors, simulation, RL, imitation learning and safety (candidate report on Glassdoor).*

Forward kinematics maps joint angles $q$ to the end-effector pose as a product of homogeneous transforms, $T(q) = T_{01}(q_1)T_{12}(q_2)\cdots T_{n-1,n}(q_n)$, parameterised by Denavit–Hartenberg parameters or a URDF.
- Inverse kinematics finds $q$ with $T(q) = T_{\text{target}}$. Closed form exists for simple arms (a spherical wrist decouples position from orientation); otherwise solve numerically. There may be several solutions (elbow up or down), infinitely many (redundant arms with more than six joints) or none (outside the workspace).
- The Jacobian $J(q)\in\mathbb R^{6\times n}$ maps joint velocities to the end-effector twist, $[v;\omega] = J(q)\dot q$; its transpose maps end-effector wrenches to joint torques, $\tau = J^\top F$.
- Numerical IK: iterate $q\leftarrow q+J^+e$ for pose error $e$, or use damped least squares $\dot q = J^\top(JJ^\top+\lambda^2I)^{-1}e$, which stays bounded near singularities; resolve redundancy with a null-space term $(I-J^+J)\dot q_0$ for secondary goals (joint limits, obstacle avoidance).
- Singularities: $J$ loses rank (arm fully stretched, wrist axes aligned); some Cartesian directions become unreachable and finite Cartesian velocities demand unbounded joint velocities.
- In robot learning: end-effector action spaces need IK at execution; joint-space actions avoid it but transfer less well across embodiments.

*Practise: rl11*

</details>

### Q50. How does a camera map 3-D points to pixels, why is monocular depth ambiguous, and what does SLAM add? `[core]`

<details><summary>Answer</summary>

*Official: a Wayve research-scientist posting lists spatial AI (depth estimation, multi-view geometry, SLAM) among its requirements.*

Pinhole model: a homogeneous world point $X$ maps to the pixel $x\propto K[R\mid t]X$, with intrinsics $K$ (focal lengths, principal point, skew) and extrinsics $(R, t)$; lens distortion is corrected first.
- Scale ambiguity: projection divides by depth, so scaling the scene and the camera translation by the same factor leaves the image unchanged. A single image gives depth only up to scale unless priors supply it (learned monocular depth, known object sizes, camera height); monocular visual odometry is likewise up to scale, and stereo baselines, IMUs or known geometry fix metric scale.
- Two views: corresponding normalised image points satisfy the epipolar constraint $x_2^\top Ex_1 = 0$ with the essential matrix $E = [t]_\times R$; in pixel coordinates $F = K_2^{-\top}EK_1^{-1}$. Estimate $E$ with the 8-point (or calibrated 5-point) algorithm inside RANSAC, decompose it into $R$ and $t$ ($t$ only up to scale), then triangulate.
- Rectified stereo: depth $Z = fb/\text{disparity}$ for baseline $b$, so depth error grows roughly as $Z^2$.
- SLAM jointly estimates the camera trajectory and a map: a front end (feature tracking or direct photometric alignment), a back end (pose-graph optimisation or bundle adjustment minimising reprojection error), and loop closure to remove accumulated drift; visual–inertial fusion (filtering or optimisation) adds metric scale and robustness to fast motion.
- Learned perception: depth and pose networks trained self-supervised with photometric reprojection losses; their failure cases (textureless surfaces, moving objects, reflections) are where uncertainty estimates matter.

*Practise: rl11*

</details>
