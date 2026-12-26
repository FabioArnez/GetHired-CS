# ML System Design

Open-ended design prompts of the kind asked in research-engineer and applied-scientist loops, with structured model answers tailored to world models, robotics, LLM systems and safety.
Practise each one aloud in 30–40 minutes: spend the first five minutes on requirements, state every number as an assumption, and keep a running list of risks.

## How to structure an answer

Reusable template (say the headings out loud so the interviewer can follow):
1. **Clarify and set requirements.** Who uses the output and for which decision; success metrics tied to that decision; constraints (latency, memory, compute, cost, safety, regulation); scale (data, traffic, fleet size); what is out of scope.
2. **Data.** Sources, labels and their quality, splits (by group, time, site), coverage of the operating domain, known shifts, privacy.
3. **Model.** A simple baseline first, then the proposed design and the alternatives you rejected, with trade-offs.
4. **Training.** Objective, infrastructure and scale, back-of-envelope arithmetic, what you monitor during training.
5. **Evaluation.** Offline metrics that predict the decision-level outcome; slices; shift and stress tests; statistical confidence; online or closed-loop evaluation.
6. **Deployment and monitoring.** Serving path, latency budget, fallbacks, drift detection, feedback loop, versioning and rollback.
7. **Risks and mitigations.** Failure modes, safety, adversaries, operational risks; what you would test first.
8. **Iteration plan.** What you would build in week one versus month three, and what you would do with more resources.

## Robotics and world models

### Q1. Design runtime OoD and uncertainty monitoring for a fleet of drones running perception on embedded hardware. `[core]`

<details><summary>Answer</summary>

**Requirements.** The monitored model is the onboard perception stack (e.g. obstacle or landing-zone detection) that feeds navigation. Hazards: missed obstacles, false detections that trigger unsafe manoeuvres, silent degradation under shift. Constraints: embedded accelerator with int8 inference, a per-frame latency budget shared with perception, limited memory and uplink bandwidth. Targets are system-level: a false-alarm budget per flight hour, a maximum miss rate per hazard category, a maximum detection delay, and a defined fallback per alarm level (slow down, hover, return to launch, hand over to an operator).

**Data.** In-distribution reference features from training data; a shift catalogue (weather, lighting, altitude, motion blur, lens contamination, sensor faults, new terrain, unseen object types); labelled OoD and corruption validation sets per hazard category; fleet logs (flights as units, since frames are correlated).

**Monitor design (layered, cheapest first).**
- Input quality checks: blur, exposure, occlusion, frame drops, timestamp gaps.
- Model-intrinsic scores reusing existing activations, so no extra backbone pass: energy or max-logit per detection; a feature-space score (class-conditional Gaussians with precomputed inverse covariance, or kNN against a small bank of k-means centroids).
- Epistemic signal: a lightweight multi-head or last-layer ensemble for disagreement, if the budget allows.
- Temporal and cross-sensor consistency: track flicker, disagreement with altimeter or IMU-derived motion.
- Aggregation with hysteresis (e.g. $k$ of the last $n$ frames) into discrete alarm levels to avoid flapping.

**Thresholds.** Set on held-out in-distribution flights for the target false-alarm rate per hour, treating flights (not frames) as exchangeable units; verify miss rates per hazard with confidence intervals. Recompute everything after quantisation: scores shift when the model is quantised.

**Evaluation.** Per-hazard AUROC and FPR at the chosen recall, but mainly system metrics: false alarms per flight hour, detection delay after shift onset, and closed-loop outcomes in simulation and hardware-in-the-loop (does the fallback prevent the incident?). If adversaries are in scope, evaluate against adaptive attacks on the monitor.

**Deployment and monitoring.** On-device logging of scores and alarms, compressed uplink of flagged clips; fleet dashboards by region and season; flagged data prioritised for labelling and retraining; monitors are versioned with the model and re-validated on every model update.

**Risks.** Monitor and model share failure modes (same features), so add diverse signals; feature collapse makes some OoD inputs look in-distribution; threshold drift after retraining; alarm fatigue; adversarial patches.

**Follow-up:** How do you set thresholds when frames are strongly correlated? Calibrate at the flight or segment level, estimate false-alarm rates per hour rather than per frame, and account for hysteresis in the calibration.

*Practise: un07, un03, un11*

</details>

### Q2. Design an evaluation suite for the reliability of a latent world model used for planning. `[core]`

<details><summary>Answer</summary>

**Requirements.** The world model drives an MPC planner (manipulation or navigation). "Reliable" means: accurate in decision-relevant quantities, aware of its own uncertainty, and not exploitable by the planner, including under the shifts expected in deployment. Output: a go/no-go report per model version plus diagnostics.

**Data.** Held-out in-distribution trajectories; shifted splits (new objects, textures, lighting, camera pose, dynamics parameters); counterfactual data (several action sequences from the same start states, executed in simulation for ground truth); trajectories chosen by the planner and executed, to measure the model–reality gap on the actions that matter.

**Level 1: representation.** Probes (linear or attentive) from frozen latents to physical state; effective rank (RankMe); sensitivity to nuisances; baselines such as a random encoder and frozen foundation features.

**Level 2: prediction.** Rollout error versus horizon in probe space, and in latent space normalised by embedding variance, relative to copy-last and mean baselines. Action sensitivity: spread of predictions across counterfactual actions compared with the true spread. Uncertainty quality: coverage of predicted intervals for probed quantities per horizon (conformally calibrated), NLL or CRPS if the model is probabilistic, ensemble disagreement versus actual error (ranking quality). Exploitation gap: error on planner-chosen actions versus dataset actions.

**Level 3: closed loop.** Success rate with confidence intervals over many episodes, per shift condition; constraint violations; the gap between predicted and realised cost of executed plans (optimism); planning latency; variance across seeds.

**Stress tests.** Adversarial scenario and action search maximising the model–reality gap; long horizons; out-of-distribution goals.

**Reporting.** One dashboard linking the three levels, plus a rank-correlation analysis across checkpoints between each offline metric and closed-loop success, so the cheap metrics that actually predict success can gate future versions.

**Risks.** Overfitting to the benchmark; simulator gap in the evaluation itself; latent metrics that depend on scale; too few real-robot trials for significant differences.

**Follow-up:** Which offline metric would you expect to predict closed-loop success best? Hypothesis to test: probe-space error at the planning horizon on planner-chosen actions, not one-step latent error; verify it with the correlation analysis rather than asserting it.

*Practise: wm09, wm10, un09*

</details>

### Q3. Design the training pipeline for a JEPA-style video world model on 64 or more GPUs. `[core]`

<details><summary>Answer</summary>

**Requirements.** A video encoder plus predictor (assume a few hundred million to about a billion parameters), pretrained on a large unlabelled video corpus, then action-conditioned on a smaller robot or drone dataset. Goals: stable training without collapse, high throughput, resumable, with continuous evaluation.

**Data pipeline.** Offline: decode and re-encode to the training frame rate and resolution, cut clips, filter (static clips, scene cuts, corrupt files, near-duplicates), and write large sharded archives with metadata. Online: per-(rank, worker) shard assignment, shuffle buffers, GPU decoding or pre-extracted frames, dataset mixing weights, a separate stream for action-labelled data. Size the pipeline to exceed the model's consumption in clips per second per GPU.

**Model and objective.** ViT with spatio-temporal (tubelet) patches; predictor from context tokens and mask tokens (pretraining) or from latent state and actions (world-model stage, with AdaLN-style action conditioning); spatio-temporal multi-block masking; anti-collapse via SIGReg (or an EMA target if you keep the classic recipe).

**Parallelism and efficiency.** The model fits on a GPU, so DDP or hybrid-sharded FSDP with activation checkpointing, bf16, fused attention and compilation. Back-of-envelope: tokens per clip $\times$ clips per step gives FLOPs per step via $6N$ per token plus attention; check memory with 16 bytes per parameter plus activations.

**Distributed correctness.** SIGReg computed from all-reduced sufficient statistics (shared directions, fp32, autograd-aware all-reduce); different augmentation and masking seeds per rank; EMA updated locally; global batch and learning rate scaled together with warm-up.

**Monitoring.** Each loss term; per-dimension embedding standard deviation and effective rank (collapse detection); the normality statistic; gradient norms; clips per second, MFU, data-loader wait time and per-rank step time.

**Evaluation during training.** Frozen attentive probes on held-out tasks every few thousand steps; rollout error on held-out trajectories; a small planning suite in simulation for the action-conditioned stage.

**Reliability.** Asynchronous sharded checkpoints with data-loader position and RNG states; automatic restart; configuration and data versioning.

**Plan.** Sweep learning rate, regulariser weight and masking on 8 GPUs; fit small scaling curves; then launch the large run with the chosen settings.

**Risks.** Silent collapse, input pipeline bottlenecks, per-rank statistics bugs, loss spikes, and probe metrics that do not predict planning performance.

**Follow-up:** Throughput is half of what you estimated. What do you check? Data-loader wait time (run with synthetic data to confirm), video decode cost, exposed communication in the profiler, host–device synchronisations, and straggler ranks.

*Practise: ds05, wm03, wm09, ds01*

</details>

### Q4. Design a VLA policy training and evaluation pipeline for mobile manipulation. `[core]`

<details><summary>Answer</summary>

**Requirements.** A mobile base with an arm and several cameras performs language-specified tasks (fetch objects, open drawers, tidy surfaces) in homes or warehouses. Constraints: control frequency, end-to-end latency, onboard versus offboard compute, safety around people. Success metrics: task success rate with confidence intervals, interventions per hour, collisions (target zero).

**Data.** Teleoperated demonstrations with quality control (success labels, trimming, consistent calibration), diverse scenes and objects; public cross-embodiment robot data; simulation data; web vision-language data for co-training. Normalise actions per embodiment; log metadata (scene, object, operator); collect recovery behaviour and intervention data from deployment.

**Model.** A pretrained VLM backbone; multi-view image tokens plus proprioception; language instruction; a continuous action head (flow matching or diffusion) producing chunks of whole-body actions (base velocity, end-effector deltas, gripper); short observation history; asynchronous chunk execution to hide latency; a distilled smaller model if running onboard.

**Training.** Cross-embodiment pretraining, then fine-tuning on the target robot, co-training with VLM data to preserve language grounding; image augmentation; balanced sampling across tasks; checkpoint selection by closed-loop evaluation in simulation, because validation loss is a poor predictor of success.

**Evaluation.** Simulation benchmarks for fast iteration (checking their correlation with real results); a fixed real-world protocol: held-out objects, scenes and instruction paraphrases, $N$ trials per condition, Wilson intervals, randomised order and blinded A/B comparisons; metrics beyond success (partial progress, time, interventions, collisions); a failure taxonomy (perception, grasp, navigation, recovery, language).

**Deployment and safety.** A classical safety layer independent of the policy (speed and force limits, collision checking, workspace limits, emergency stop); uncertainty signals (disagreement among sampled action chunks, OoD scene detection) to trigger a request for help; logging and human corrections fed back as training data (DAgger-style).

**Risks.** Evaluation noise leading to wrong decisions; overfitting to evaluation scenes; latency causing oscillations; language ambiguity; unsafe behaviour under distribution shift.

**Follow-up:** Validation loss improved but real success dropped. Why? Closed-loop behaviour depends on compounding errors and multimodality, which validation loss does not measure; check action-chunk consistency, the data mix, and evaluate closed-loop before selecting checkpoints.

*Practise: rl12*

</details>

### Q5. Design a planner that uses a learned world model on a real robot or drone while respecting safety guardrails. `[deep]`

<details><summary>Answer</summary>

**Requirements.** Task goals plus hard constraints (keep-out zones, minimum separation from obstacles and people, speed limits); a control rate that bounds planning time; onboard compute limits.

**Architecture.**
- Perception encoder feeding an ensemble of latent dynamics models (or a shared encoder with several predictor heads).
- Planner (MPPI or CEM, warm-started from the previous plan) minimising task cost + guardrail costs + $\beta\times$ epistemic disagreement. Guardrail costs are computed on physical quantities decoded by probes from the latent (positions, distances).
- A safety filter independent of the learned model: a control barrier function or geofence using the classical state estimate, applied to every executed action.
- A runtime monitor: input OoD score, ensemble disagreement, and the residual between predicted and observed next state, triggering a fallback (stop, hover, return) when thresholds are crossed.

**Calibration.** Conformal bounds on probe-predicted positions per horizon step, used to inflate keep-out margins; separate validation of probe accuracy, including under shift; planner-generated trajectories in the calibration set so the bounds apply to the actions actually chosen.

**Evaluation.** Simulation with randomised dynamics and adversarial scenario search; hardware-in-the-loop; staged real-world trials. Metrics: task success, constraint violations with confidence bounds (zero observed violations bounds the rate at about $3/n$), fallback and intervention rates, the gap between predicted and realised cost (exploitation), latency.

**Risks.** The planner exploiting model errors; probes failing out of distribution; infeasible filter constraints; latency; conservative behaviour from overly wide margins; monitor false alarms.

**Follow-up:** What guarantees do you actually have? The barrier-function guarantee holds relative to the classical model and state-estimation accuracy; conformal bounds hold only under exchangeability; everything else is empirical evidence. State this explicitly in the safety case.

*Practise: wm12, wm13, wm14, un09*

</details>

### Q6. Design a teleoperation system for a quadruped with a 4-axis arm and three cameras (body, wrist, pole). If you could keep only one camera, which one? `[core]`

<details><summary>Answer</summary>

*Reported: Google DeepMind robotics design round (candidate report on Glassdoor).*

**Requirements.** Purpose (collecting demonstrations for policy learning, remote operation, or both); tasks (picking objects from the floor, opening doors, carrying while walking); operators (trained staff or not); network (local or remote); people nearby. Metrics: task success and time, operator workload, end-to-end latency (operator input to robot motion, and camera to display), data quality (synchronised, labelled episodes), faults and interventions.

**Control mapping.** Never teleoperate the leg joints: a locomotion controller (model-predictive or learned) takes body velocity and body pose commands from a joystick. Command the arm in end-effector space through inverse kinematics from a spacemouse, VR controller or leader arm. A 4-axis arm cannot reach arbitrary 6-DoF poses, so map the operator's input onto the reachable subspace (for example position plus one orientation axis) and let body height and pitch extend the reach. Modes: walk, manipulate, whole-body (the body moves to help the arm); the gripper on a trigger.

**Video and latency.** Three streams compete for bandwidth: adaptive bitrate per camera, priority to the camera the current mode needs (the wrist camera while grasping), hardware encoding with low-latency settings. Set a latency budget from the task (fine manipulation needs less latency than walking) and measure it end to end. Under high latency switch to shared autonomy: the operator sets goals and onboard controllers close the loop.

**Safety.** An onboard watchdog stops the arm and brings the robot to a stable stance when the link drops or commands go stale; speed, force and workspace limits; self-collision checking between arm and body; emergency stops reachable by the operator and by bystanders.

**Data for learning.** Time-synchronised images, proprioception and commands logged in the action space the policy will use; camera intrinsics and extrinsics; episode metadata and success labels.

**Evaluation.** Pilot tasks with several operators; success rate and completion time with confidence intervals; a standard workload questionnaire (e.g. NASA-TLX); measured latency; a failure taxonomy.

**Follow-up: only one camera?** For manipulation, the wrist camera: it sees the grasp at close range, is not occluded by the arm, and its view changes less across scenes, which helps learned policies. It loses global context for walking and body placement, so lean on the body's depth or proximity sensing for obstacle avoidance. For a locomotion-heavy task choose the body camera instead. The pole camera gives the operator the best situational awareness (a third-person view) but is the least useful as a policy input. State that the answer depends on the task mix.

*Practise: rl11, rl12*

</details>

## LLM systems

### Q7. Design an LLM serving system with KV caching and batching. `[core]`

<details><summary>Answer</summary>

**Requirements.** Model size (assume a 70B-class dense model with GQA, or a 7B-class one), traffic (requests per second, prompt and output length distributions), latency targets for time-to-first-token and inter-token latency at p50 and p99, context length, cost per million tokens, multi-tenancy.

**Memory arithmetic.** bf16 weights take 2 bytes per parameter: 140 GB for 70B, so tensor parallelism across at least two 80 GB GPUs (more to leave room for KV cache), or 4-bit weights. KV cache per token $= 2\times n_{\text{layers}}\times n_{\text{kv heads}}\times d_{\text{head}}\times$ bytes; free memory divided by this gives the maximum number of cached tokens, hence concurrent sequences.

**Architecture.** Gateway with authentication and rate limits; a router with prefix-aware load balancing (to reuse cached prefixes); inference servers with continuous batching, paged KV cache, prefix caching, chunked prefill (so long prompts do not stall decoding), optionally separate prefill and decode pools; token streaming to clients.

**Performance levers.** Tensor parallelism within a node, replicas for throughput; weight-only quantisation to speed memory-bound decoding, FP8 for prefill; KV-cache quantisation; speculative decoding for latency; CUDA graphs for small decode batches.

**Scheduling.** Admission control on KV-cache capacity, preemption (swap or recompute) when memory runs out, priority classes, a cap on batched tokens per step to protect inter-token latency.

**Evaluation.** Load tests with realistic length distributions; latency percentiles, tokens per second per GPU, cost per million tokens; quality regression suites after any quantisation or kernel change.

**Monitoring.** Queue depth, KV-cache utilisation, preemption rate, latency percentiles, error rates, GPU utilisation, drift in prompt lengths.

**Risks.** Head-of-line blocking from long prompts; out-of-memory under bursts; tail-latency spikes; silent quality regressions; noisy neighbours in multi-tenant deployments.

**Follow-up:** p99 inter-token latency spikes whenever long prompts arrive. Fix? Chunked prefill interleaved with decode steps, or separate prefill and decode pools, plus a per-step token budget.

*Practise: ar09, ar08, ds01*

</details>

### Q8. Design a hallucination detection service for an LLM product. `[core]`

<details><summary>Answer</summary>

**Requirements.** Define hallucination for the product: unsupported by the provided context (retrieval-augmented QA) versus factually wrong (open-domain). Decide the action on detection (abstain, flag spans, add citations, route to a human), the latency budget (inline versus asynchronous), and target precision and recall at the operating point, per domain and language.

**Data.** Production-like prompts and responses; claim-level labels from humans plus an LLM judge whose agreement with humans is audited; per-domain and time-based splits; adversarial and long-form cases.

**Detectors (layered by cost).**
1. Cheap, always on: token log-probabilities and entropy; a probe on hidden states trained on labelled data (white-box access needed).
2. Grounding checks for retrieval-augmented answers: decompose into atomic claims, verify each against retrieved sources with an NLI model or LLM verifier, measure citation coverage.
3. Expensive, triggered when stage 1 is uncertain or the stakes are high: sampling-based semantic entropy.
A calibrated meta-classifier combines signals; long-form answers are scored per claim.

**Thresholds and calibration.** Calibrate scores per domain; choose thresholds with conformal risk control on labelled calibration data to bound the error rate among answers shown; report risk–coverage curves.

**Evaluation.** AUROC and AUPR per domain, risk–coverage, latency and cost per request, analysis of judge-label noise, robustness to paraphrase and answer length, performance on a new base-model version.

**Deployment.** An API taking (prompt, context, response) and returning scores and flagged spans; asynchronous logging mode; UI integration; user feedback feeding labelling and probe retraining. Probes and thresholds are tied to the base model version and must be re-validated on upgrades.

**Risks.** Consistent errors that sampling methods cannot see; label noise; Goodhart effects if the LLM is later tuned against the detector; cost blow-up from sampling; privacy of logged content.

**Follow-up:** The base LLM is upgraded. What breaks? Hidden-state probes (features change), score calibration and thresholds; semantic entropy remains applicable but its thresholds shift. Re-run calibration before switching traffic.

*Practise: un08, un11*

</details>

### Q9. Design an evaluation suite for an LLM agent that handles contamination, run-to-run variance and judge bias. `[core]`

<details><summary>Answer</summary>

*Constructed practice question.*

**Requirements.** The decisions the suite informs (model selection, release gates, research claims); the capabilities and risks in scope (tool use, multi-step tasks, constraint adherence); the budget per run; reproducibility requirements.

**Tasks and environments.** Realistic tasks with programmatic success checks where possible (unit tests, final-state checks in a sandbox); a spread of difficulty and horizon; tasks that test refusal and constraint adherence; a private held-out split. Version the environments and make them as deterministic as possible (mocked tools, frozen web snapshots).

**Contamination.** Privately written tasks, canary strings, content dated after the training cutoff, perturbed and paraphrased variants (a large drop on the variants signals memorisation), overlap checks against available training data, and task rotation.

**Variance.** Runs are stochastic (sampling, environment, tools): run $k$ seeds per task; report success with confidence intervals from a bootstrap clustered by task; report pass@k and pass^k (all $k$ attempts succeed, a reliability measure); compare models pairwise on the same tasks and seeds; size the suite with a power analysis for the smallest difference that matters; fix temperature and step budgets.

**Judge bias.** Prefer programmatic checks. Where an LLM judge is unavoidable: rubrics, agreement with human labels and between judges, randomised answer order, checks for position, verbosity and self-preference bias, model identity hidden from the judge, periodic re-audits.

**Reporting.** Per-category results, cost and steps per task, a failure taxonomy (planning, tool errors, hallucinated tool outputs, giving up, unsafe actions), trajectories available for inspection, a versioned harness.

**Risks.** Overfitting to the suite; environment flakiness counted as agent failure; agents gaming the checker (for example editing the tests); leakage through internet access.

**Follow-up:** Two agents differ by 3 points. Is the difference real? Use a paired comparison over tasks with a clustered bootstrap; if the interval includes zero and between-task variance dominates, add tasks rather than more seeds of the same tasks.

*Practise: un10*

</details>

## Safety, deployment and assurance

### Q10. Build the safety case for an ML perception component, such as obstacle detection for an autonomous vehicle or UAV. `[core]`

<details><summary>Answer</summary>

**Top claim.** "The obstacle-detection component is acceptably safe for use within operational design domain X on platform Y."

**Context.** ODD definition (environments, weather, lighting, speeds, object types); system architecture and the component's role; hazard analysis identifying hazardous failure modes: missed obstacle within stopping distance, phantom obstacle causing an unsafe manoeuvre, excessive latency.

**Derived requirements.** Quantitative targets such as a maximum miss rate for obstacles above a size within a range, with a stated confidence level; a false-positive bound; p99 latency; monitoring and fallback requirements.

**Argument legs.**
1. Data: ODD coverage analysis across its dimensions, representativeness, labelling quality (audits, agreement), independence of test data from training and tuning data.
2. Design and training: architecture and training process under configuration management; robustness and uncertainty measures; documented limitations.
3. Verification: stratified testing per ODD cell with confidence intervals; simulation with importance sampling for rare scenarios; hardware-in-the-loop; field trials; corruption and shift tests; adversarial testing if in the threat model; re-verification on target hardware after quantisation.
4. Runtime assurance: OoD and uncertainty monitors with validated miss and false-alarm rates; sensor diversity (camera cross-checked by radar or lidar); a safe fallback; an argument that monitor failures are sufficiently independent of model failures.
5. Operations: logging, incident analysis, drift monitoring, retraining triggers, change management (every model change re-runs the verification suite), and continuous discovery of triggering conditions from field data.

**Residual risk.** Explicit known limitations and out-of-ODD conditions, with operational mitigations.

**Standards.** Map to ISO 26262, ISO 21448 (SOTIF), UL 4600, ISO/PAS 8800 in automotive, and learning-assurance guidance in aviation; defence programmes apply their own assurance processes with the same structure.

**Challenges.** Testing alone cannot demonstrate very low failure rates (the rule of three needs about $3/p$ failure-free trials), so the case combines testing, design arguments, monitoring and operational limits.

**Follow-up:** How do you argue about unknown unknowns? You cannot enumerate them, so reduce and manage them: conservative ODD, monitors that detect departure from it, defence in depth, field monitoring that turns unknowns into known triggering conditions, and a process that updates the case.

</details>

### Q11. Quantise a vision-language model for edge deployment without losing calibration. `[core]`

<details><summary>Answer</summary>

**Requirements.** Target hardware (int8 accelerator, possibly 4-bit weights), latency and memory budgets, accuracy tolerance, and the reliability metrics to preserve: ECE and NLL, OoD detection (AUROC, FPR at 95% TPR), selective-prediction AURC, agreement with the full-precision model. Clarify zero-shot (text-prompt classifier) versus a fine-tuned head.

**Baseline.** Full-precision metrics on in-distribution and shifted test sets, per class and per slice, with bootstrap intervals.

**Approach.**
1. Post-training quantisation: per-channel weight scales; activation calibration on representative data that includes expected deployment conditions; outlier handling (smoothing scales into weights or rotations); keep sensitive parts in higher precision (patch embedding, final projections, normalisation, the logit scale); per-layer sensitivity analysis to choose mixed precision.
2. Measure reliability, not just accuracy: flips versus full precision and on which slices; calibration; OoD scores.
3. If gaps remain: quantisation-aware training or distillation from the full-precision model (matching logits or embeddings preserves the confidence structure, not just the argmax).
4. Recalibrate after quantisation: refit the temperature (for CLIP-style models, the effective logit scale) on a calibration set; re-derive OoD and abstention thresholds on the quantised model.
5. Verify on device: compare hardware outputs with the simulated fake-quant model, since kernels and rounding can differ.

**Evaluation.** Accuracy and agreement, ECE with intervals, NLL, Brier, OoD AUROC and FPR95, AURC, per slice and under shift.

**Deployment.** Thresholds and temperatures versioned with the model binary; on-device monitoring of confidence and OoD-score distributions.

**Risks.** An unrepresentative calibration set; simulation–hardware mismatch; rare classes or tails degrading while averages look fine; OoD scores shifting silently.

**Follow-up:** Accuracy is unchanged but ECE doubled. Why, and what do you do? Quantisation noise changed the logit scale or the confidence distribution (for normalised-embedding models, perturbations are amplified by the large logit scale); refit temperature, check which layers drive the change with sensitivity analysis, and keep those in higher precision if refitting is not enough.

*Practise: un12, un13, un02, un01*

</details>

### Q12. Design continuous evaluation and shift detection for a deployed perception model (a data flywheel). `[deep]`

<details><summary>Answer</summary>

**Requirements.** A model deployed across many sites or platforms; detect degradation early, prioritise labelling, and re-validate before every redeployment. Metrics: time to detect a regression, labelling cost, and the rate of regressions reaching production.

**Telemetry.** Subsampled inputs, embeddings, predictions, confidences, monitor scores and metadata (site, sensor, time), under privacy and bandwidth constraints.

**Detection.** Two-sample tests on embeddings per site and time window (MMD or classifier two-sample tests on a low-dimensional projection); OoD-rate and confidence-distribution monitors; label-free performance proxies used only as triggers; false-discovery-rate control across the many monitors; seasonality-aware baselines.

**Labelling and ground truth.** Two streams: uncertainty- or disagreement-driven sampling to find useful training data, and stratified random audits to estimate true performance without selection bias (importance weights when combining the two).

**Retraining and release gates.** Automatic retraining pipeline; regression gates on held-out, per-slice and safety-critical metrics (no slice may regress beyond a tolerance); shadow deployment and canary release; fast rollback; every model version bundled with its thresholds and calibration.

**Risks.** Feedback loops (the model's decisions change the data collected); biased estimates from uncertainty sampling; alert fatigue; drift in labelling guidelines; privacy and security of collected data.

**Follow-up:** How do you estimate accuracy without labelling everything? Stratified random audits with confidence intervals; label-free estimates only as early warnings, confirmed by audits.

*Practise: un10, un03*

</details>

### Q13. Design an ML system for traffic monitoring from roadside cameras. `[core]`

<details><summary>Answer</summary>

*Reported: Helsing software-engineer design question (candidate report on Glassdoor).*

**Requirements.** Outputs and their users: vehicle counts and classes, speeds, queues and incidents (stopped vehicles, wrong-way driving, collisions) for operators and traffic control. Latency: seconds for incidents, minutes for statistics. Scale: number of cameras, bandwidth, edge versus central compute. Privacy (faces, number plates) and regulation; round-the-clock operation in all weather. Metrics tied to decisions: incident recall and detection delay, false alarms per camera-day, count accuracy.

**Data.** Footage across cameras, times of day, weather and seasons; detection and tracking labels; incident events, which are rare (mine operator logs, simulate or synthesise); splits by camera and by time to measure generalisation to new sites.

**Model.** On the edge: a compact detector with tracking-by-detection; a per-camera homography from image to road plane for speeds and lanes; event logic on tracks (rules first, learned classifiers for complex incidents). Centrally: aggregation, analytics and retraining.

**Edge constraints.** A quantised model within the device's compute and memory at the required frame rate; recalibrate thresholds after quantisation; send metadata and short clips rather than video.

**Evaluation.** Detection mAP and tracking metrics (MOTA or HOTA, identity switches) per condition (night, rain, glare, congestion); count error per interval; incident recall and delay against operator logs; latency and throughput on the device.

**Deployment and monitoring.** Camera health checks (blur, obstruction, a moved camera that invalidates the homography); drift detection per camera; active learning on hard cases; staged over-the-air updates with rollback.

**Risks.** New sites and viewpoints, night and weather, rare events, privacy leakage, deliberate or accidental occlusion, alarm fatigue.

**Follow-up:** A camera is knocked and now points elsewhere. Detect it (feature matching against a reference frame, or abrupt changes in track statistics), mark speed and lane outputs invalid until recalibration, and alert maintenance.

*Practise: np16*

</details>
