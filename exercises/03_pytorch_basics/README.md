# Track 03 · PyTorch basics

The PyTorch you must be able to write from a blank file, quickly and without looking things up:
tensors and their memory layout, autograd, `nn.Module`, the training loop, optimisers, losses and
normalisation layers. Almost every ML-lab coding round (LLM labs, world-model / JEPA labs, robotics,
safety teams) assumes this layer is automatic, so that the interview can be about the model on top.

```bash
python gym.py start pt01      # read the problem, start the clock
python gym.py test pt01       # run the tests on your attempt
python gym.py hint pt01       # one hint at a time
python gym.py solution pt01   # reference solution + Notes (read the Notes even when you pass)
```

Work in order the first time: each exercise reuses ideas from the previous ones. Say shapes and dtypes
out loud while you code; interviewers listen for it.

---

## 1. Creating tensors

| Call | Notes |
|---|---|
| `torch.tensor(data, dtype=, device=)` | Always **copies**. Infers dtype: Python ints -> `int64`, floats -> `float32`, bools -> `bool`. `torch.tensor([])` is `float32`: pass `dtype=torch.long` for ids. |
| `torch.as_tensor(x)` / `torch.from_numpy(a)` | **Share memory** with a NumPy array when possible (no copy). A float64 array stays float64. |
| `torch.zeros / ones / full / empty(shape, dtype=, device=)` | `empty` is uninitialised memory: never read it before writing. |
| `torch.arange(n)`, `torch.linspace(a, b, n)` | `arange` of ints is `int64`; `arange(0., n)` is float. |
| `torch.randn / rand / randint(low, high, shape, generator=g)` | Pass a `torch.Generator().manual_seed(s)` for local reproducibility. |
| `torch.zeros_like(x)`, `x.new_zeros(shape)`, `x.new_tensor(data)` | Inherit dtype **and** device from `x`: the easy way to stay device-agnostic. |
| `torch.eye(n)`, `torch.ones(n, n).tril()` | Identity; lower-triangular (causal) mask. |

## 2. dtypes and devices

* Defaults: floats are `float32`, integer tensors `int64` (`long`), masks `bool`. Indices for
  `gather`, `nn.Embedding`, `F.cross_entropy` targets: `int64`.
* Convert with `x.float()`, `x.long()`, `x.to(torch.bfloat16)`, `x.to(device)`, `x.to(other)` (dtype and
  device of `other`). `.to` returns `x` itself when nothing changes (no copy).
* Type promotion: `int + float -> float`; `int / int -> float` (true division, use `//` for floor);
  a dimensioned tensor wins over a 0-dim tensor or Python scalar of the same kind
  (`float32 tensor * float64 0-dim tensor -> float32`).
* Integer tensors cannot `.mean()` or `.std()`; cast first. In-place ops cannot change dtype
  (`long_tensor.mul_(0.5)` fails).
* One op, one device: every operand must be on the same device. Get a model's device with
  `next(model.parameters()).device`.
* `x.item()` (one element -> Python number) and `x.tolist()` copy to the host; on GPU they synchronise.
  `x.numpy()` needs a CPU tensor without grad: `x.detach().cpu().numpy()`.

## 3. Broadcasting

Align shapes from the **right**; two sizes are compatible if they are equal or one of them is 1
(missing leading dims count as 1). The result takes the larger size.

```
(B, T, D) + (D,)        -> (B, T, D)        bias
(B, 1, D) - (1, T, D)   -> (B, T, D)        pairwise differences
(B, T)    * (B, 1)      -> (B, T)           per-row scale: keep reduced dims with keepdim=True
(4, 1)    - (4,)        -> (4, 4)  !!       silent bug: e.g. MSE between (N, 1) predictions and (N,) targets
```

Reductions: `x.sum(dim=-1, keepdim=True)` keeps the reduced axis as size 1 so the result broadcasts back
against `x`. `expand` broadcasts without copying (a view with stride 0); `repeat` copies.

## 4. view vs reshape vs contiguous

A tensor is a **view** onto a flat storage: shape + strides + offset. `x = torch.arange(6).view(2, 3)` has
strides `(3, 1)`; `x.t()` has shape `(3, 2)` and strides `(1, 3)`, same memory, **not contiguous**.

| Operation | Copies? | Notes |
|---|---|---|
| `view`, slicing, `t`/`transpose`/`permute`, `unsqueeze`/`squeeze`, `expand`, `narrow`, `diagonal`, `unfold` (tensor method) | never | Writes are visible through every view. |
| `x.view(shape)` | never | Errors if the shape cannot be expressed with strides ("view size is not compatible..."). |
| `x.reshape(shape)` | only if needed | `view` when possible, otherwise a copy. |
| `x.contiguous()` | only if not contiguous | Row-major copy. |
| `x.clone()` | always | Also keeps autograd history (use `x.detach().clone()` for a plain copy). |
| `x[idx_tensor]`, `x[mask]` (advanced indexing) | always | Returns a copy; `x[mask] = v` writes in place. |

Rule of thumb for reshaping: **view to split** an axis, **permute to reorder** axes, **reshape to merge**
axes after a permute (pt02). `flatten(start, end)` and `unflatten(dim, sizes)` are readable shortcuts.

## 5. Indexing toolkit

| Want | Use |
|---|---|
| one entry per row (`logp[i, y[i]]`) | `logp.gather(1, y[:, None]).squeeze(1)` or `logp[torch.arange(N), y]` |
| rows by index | `x.index_select(0, idx)` or `x[idx]` |
| counts / sums per index (duplicates accumulate) | `zeros.scatter_add_(0, idx, src)`, `zeros.index_add_(0, idx, src)`, `torch.bincount` |
| per-group max / mean | `torch.scatter_reduce(..., reduce="amax" / "mean", include_self=False)` |
| replace where a mask is True | `x.masked_fill(mask, value)`, `torch.where(mask, a, b)` |
| k largest / sort | `x.topk(k, dim)`, `x.sort(dim, descending=True)`, `x.argsort(dim)` |
| one-hot | `F.one_hot(y, num_classes)` (int64 result) |

`x[idx] += 1` with repeated indices adds **once** (last write wins); use `index_put_(..., accumulate=True)`
or `scatter_add_`.

## 6. In-place operations and autograd

In-place ops end in `_` (`add_`, `mul_`, `clamp_`, `zero_`), plus `x += ...`, `x[...] = ...` and
`out=`. They save memory but interact with autograd:

* A **leaf that requires grad** cannot be modified in place outside `torch.no_grad()` (that is why
  optimisers wrap `step` in `no_grad`, and why `nn.init.*` functions use it internally).
* Autograd saves some inputs/outputs for the backward pass and tracks a **version counter**. Modifying a
  saved tensor in place makes backward fail ("... modified by an inplace operation"). Typical culprits:
  `x.relu_()` / `ReLU(inplace=True)` on a tensor that is needed later, `h[:, 0] = ...` on an activation.
* `x = x + y` creates a new tensor and rebinds the name; `x += y` modifies the object other code may still
  reference. Inside `optimizer.step()`, `p = p - lr * g` does nothing to the model.
* `detach()` shares memory: an in-place edit to the detached tensor also changes the original (pt14).
* Never use `.data` in new code: it bypasses the version counter and silently gives wrong gradients.

## 7. Autograd rules

* Only tensors with `requires_grad=True` are tracked. Tensors you create are **leaves**
  (`x.is_leaf`); results of tracked ops have a `grad_fn`. Parameters are leaves with `requires_grad=True`.
* `loss.backward()` needs a **scalar** (or pass `gradient=`) and **accumulates** (`+=`) into `.grad` of
  every leaf in the graph. Hence `optimizer.zero_grad()` once per update, and gradient accumulation
  for free (pt15).
* The graph is **freed** after backward. A second backward through it needs `retain_graph=True`
  (usually a sign you should recompute instead). `create_graph=True` records the backward itself, for
  second derivatives, gradient penalties and meta-learning (pt04).
* `torch.autograd.grad(out, inputs)` returns gradients instead of writing `.grad`: use it for input
  gradients, saliency, penalties.
* Stopping gradients:

| Tool | Effect |
|---|---|
| `x.detach()` | one tensor cut from the graph (shares memory) |
| `with torch.no_grad():` | nothing inside is recorded; outputs have `requires_grad=False` |
| `with torch.inference_mode():` | like `no_grad`, faster; its tensors can never enter autograd later |
| `p.requires_grad_(False)` | freeze a parameter: no grad computed for it (pt11) |
| `model.eval()` | **not** an autograd switch: changes Dropout/BatchNorm behaviour only |

* Custom gradients: subclass `torch.autograd.Function` with static `forward(ctx, ...)` and
  `backward(ctx, grad_out)`, call via `.apply` (pt05). Check true gradients with
  `torch.autograd.gradcheck` in float64.

## 8. nn.Module patterns

```python
class Block(nn.Module):
    def __init__(self, d: int, p: float = 0.1):
        super().__init__()                          # first line, always
        self.fc = nn.Linear(d, d)                   # sub-module: registered
        self.scale = nn.Parameter(torch.ones(d))    # trainable: in parameters() and state_dict
        self.register_buffer("mask", torch.ones(d)) # not trainable: in state_dict, moves with .to()
        self.layers = nn.ModuleList([nn.Linear(d, d) for _ in range(3)])  # NOT a Python list
        self.drop = nn.Dropout(p)

    def forward(self, x):                           # call as block(x), never block.forward(x) (skips hooks)
        return self.drop(self.fc(x)) * self.scale * self.mask
```

* **Parameter vs buffer vs attribute**: parameters are trained and saved; buffers are saved and moved but
  not trained (running stats, masks; `persistent=False` to skip saving); plain tensor attributes are
  neither (they will not follow `.to(device)`).
* `model.train()` / `model.eval()` set `.training` recursively. Only some layers care (Dropout,
  BatchNorm, some custom code).
* `named_parameters()`, `named_modules()`, `named_buffers()`, `get_submodule("a.b.0")`: names are
  dotted paths, matching `state_dict()` keys.
* `state_dict()` returns references to live tensors; copy with `{k: v.detach().clone() ...}` to snapshot.
  `load_state_dict(sd, strict=True)` checks key names and shapes.
* Initialisation: `nn.Linear` uses U(-1/sqrt(fan_in), 1/sqrt(fan_in)) for weight and bias (pt06);
  re-initialise with `model.apply(fn)` or `nn.init.*_` under the hood of `reset_parameters()`.
* Hooks: `register_forward_hook(fn)` returns a handle; always `handle.remove()` (pt14).

## 9. The canonical training loop

```python
device = "cuda" if torch.cuda.is_available() else "cpu"
model = Model().to(device)                               # move the model BEFORE building the optimiser
opt = torch.optim.AdamW(param_groups, lr=3e-4, weight_decay=0.1)          # pt09, pt11
sched = torch.optim.lr_scheduler.LambdaLR(opt, lr_lambda)                 # pt10

for epoch in range(epochs):
    model.train()                                        # dropout on, BatchNorm batch stats
    running, seen = 0.0, 0
    for x, y in train_loader:
        x, y = x.to(device, non_blocking=True), y.to(device, non_blocking=True)
        opt.zero_grad(set_to_none=True)                  # 1. reset
        logits = model(x)                                # 2. forward
        loss = F.cross_entropy(logits, y)                # 3. loss (raw logits in, not softmax)
        loss.backward()                                  # 4. backward
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)   # optional, between backward and step
        opt.step()                                       # 5. update
        sched.step()                                     # per optimiser step, after it
        running += loss.item() * x.shape[0]              # .item(): never accumulate the tensor
        seen += x.shape[0]                               # epoch loss = running / seen (pt07)

    model.eval()                                         # dropout off, BatchNorm running stats
    with torch.no_grad():                                # no graph: memory and speed
        for x, y in val_loader:
            ...
```

Sanity checks before a long run: loss at step 0 is about `log(n_classes)`; the model can overfit one
batch; shapes printed once; `model.training` is what you think it is.

## 10. Device and dtype hygiene

* Build new tensors from existing ones: `torch.zeros_like(x)`, `x.new_ones(...)`, or pass
  `device=x.device, dtype=x.dtype`. Hard-coded `torch.zeros(n)` inside `forward` breaks on GPU.
* Register constants as buffers so `.to()` moves them.
* `torch.arange(T)` masks inside `forward` need `device=x.device`.
* Mixed precision: `with torch.autocast(device_type="cuda", dtype=torch.bfloat16):` around the forward
  and loss only; keep norms, softmax and losses in float32 (autocast does this for built-ins); fp16
  also needs `torch.amp.GradScaler`.
* Compare floats with `torch.testing.assert_close` / `torch.allclose`, never `==`.
* Debug NaNs with `torch.autograd.set_detect_anomaly(True)` (slow; debugging only) and
  `torch.isfinite(x).all()` checks.

## 11. Common error messages decoded

| Message (abridged) | Usual cause | Fix |
|---|---|---|
| `mat1 and mat2 shapes cannot be multiplied (2x5 and 3x4)` | Inner dims differ: a `Linear(3, 4)` got 5 features, or you forgot a transpose. | Print shapes; check `in_features`; `x @ W.T`. |
| `mat1 and mat2 must have the same dtype, but got Double and Float` (older/other kernels: `expected scalar type Float but found Double`; conv: `Input type (double) and bias type (float) should be the same`) | float64 data (often from NumPy) into a float32 model, or int data. | `x.float()`, or `torch.from_numpy(a).float()`; or `model.double()`. |
| `The size of tensor a (3) must match the size of tensor b (2) at non-singleton dimension 1` | Broadcasting failed. | Align shapes from the right; add `unsqueeze` / `keepdim=True`. |
| `view size is not compatible with input tensor's size and stride ... Use .reshape(...) instead` | `view` on a non-contiguous tensor (after `transpose`/`permute`). | `reshape`, or `.contiguous().view(...)`. |
| `shape '[4, 2]' is invalid for input of size 6` | Element count mismatch in `view`/`reshape`. | Recompute the target shape; use `-1` for one dim. |
| `a leaf Variable that requires grad is being used in an in-place operation` | In-place update of a parameter outside `no_grad` (hand-written optimiser, manual init). | Wrap in `with torch.no_grad():`. |
| `one of the variables needed for gradient computation has been modified by an inplace operation: [...] is at version 1; expected version 0` | You modified a tensor autograd saved (`relu_`, `x[...] = `, `+=` on an activation). | Use the out-of-place op; `clone()` before editing. |
| `Trying to backward through the graph a second time (or directly access saved tensors after they have already been freed)` | Second `backward` on the same graph, or a tensor from the previous step still attached (e.g. a buffer or RNN hidden state updated with grad). | Recompute the forward; `detach()` carried state; update buffers under `no_grad`; `retain_graph=True` only if you really need it. |
| `element 0 of tensors does not require grad and does not have a grad_fn` | Backward from something outside the graph: computed under `no_grad`, detached, or `.item()`ed and rewrapped; or all params frozen. | Check `requires_grad` along the path; remove the stray `no_grad`/`detach`. |
| `grad can be implicitly created only for scalar outputs` | `backward()` on a non-scalar. | Reduce first (`.mean()`, `.sum()`) or pass `gradient=`. |
| `Can't call numpy() on Tensor that requires grad` | Converting a tracked tensor. | `x.detach().cpu().numpy()`. |
| `Expected all tensors to be on the same device, but found at least two devices, cuda:0 and cpu!` | A tensor created in `forward` without `device=`, a batch not moved to the model's device, or a constant stored as a plain attribute (not moved by `.to()`). | `device=x.device`; register constants as buffers; `x.to(device)` for every batch. |
| `expected target dtype to be Long or Byte, but got Float` / `0D or 1D target tensor expected, multi-target not supported` | `F.cross_entropy` target is float or shaped `(N, 1)`. | `y.long()`, `y.view(-1)`. |
| `Target 5 is out of bounds` (GPU: `CUDA error: device-side assert triggered`) | A class id >= `num_classes`, or an unhandled padding id like -100 in a hand-written loss. | Check label range; use `ignore_index`; rerun on CPU for a readable error. |
| `Expected tensor for argument #1 'indices' to have one of the following scalar types: Long, Int` | Float token ids into `nn.Embedding`. | `tokens.long()`. |
| `mean(): could not infer output dtype. Input dtype must be either a floating point or complex dtype` | `.mean()` on an integer tensor. | `.float().mean()`. |
| `result type Float can't be cast to the desired output type Long` | In-place op that would change dtype (`long_t.mul_(0.5)`), or float targets for an int buffer. | Out-of-place op, or cast first. |
| `stack expects each tensor to be equal size, but got [3] at entry 0 and [2] at entry 1` | Default `collate_fn` on variable-length samples. | Padding `collate_fn` (pt08). |
| `Expected more than 1 value per channel when training` | BatchNorm in train mode with batch size 1. | `model.eval()` for single samples; larger batches; `drop_last=True`. |
| `cannot assign module before Module.__init__() call` | Forgot `super().__init__()`. | Call it first in `__init__`. |
| `optimizer got an empty parameter list` | Params in a Python list (not registered), all frozen, or an exhausted generator reused. | `nn.ModuleList`; check `requires_grad`; `list(model.parameters())`. |
| `Error(s) in loading state_dict ... Missing key(s) / Unexpected key(s) / size mismatch` | Architecture changed; `module.` prefix from DataParallel/DDP; wrapped in `Sequential`. | Compare `sd.keys()`; strip prefixes; `strict=False` only if you mean it. |
| `Weights only load failed` | `torch.load` (weights_only=True by default) met a non-tensor object (e.g. NumPy RNG state). | Store tensors / plain types, or `weights_only=False` for trusted files (pt15). |
| Warning: `Using a target size (torch.Size([4])) that is different to the input size (torch.Size([4, 1]))` | `F.mse_loss` broadcasting `(N, 1)` against `(N,)` to `(N, N)`: silently wrong loss. | `pred.squeeze(-1)` or `y.view(-1, 1)`. |

## 12. Exercises

| ID | Title | Level | Min | You practise |
|---|---|---|---|---|
| pt01 | Tensor Basics: dtype, device, view vs reshape | easy | 15 | storage and strides, contiguity, dtype conversion, counting parameters |
| pt02 | Reshape Gymnastics: Heads and Patches | medium | 20 | split/merge attention heads, MAE-style patchify / unpatchify |
| pt03 | gather, scatter_add, masked_fill, topk | medium | 20 | per-token log-probs, bincount, top-k filtering, segment means |
| pt04 | Autograd Mechanics | medium | 20 | `autograd.grad`, stop-gradient, straight-through, saliency, second derivatives |
| pt05 | Custom autograd.Function: Straight-Through Estimator and Gradient Reversal | medium | 25 | `ctx.save_for_backward`, STE fake quantisation, gradient reversal |
| pt06 | Writing nn.Modules: Linear and MLP | easy | 20 | Parameters, buffers, default init, `ModuleList` / `Sequential` |
| pt07 | The Canonical Training Loop | easy | 25 | `train()`/`eval()`, `no_grad`, sample-weighted metrics, `fit` |
| pt08 | Dataset, DataLoader and a Padding collate_fn | medium | 25 | map-style datasets, padding + masks, masked pooling |
| pt09 | Optimisers from Scratch: SGD with Momentum, Adam, AdamW | medium | 30 | `Optimizer` API, bias correction, decoupled weight decay |
| pt10 | Warm-up + Cosine Schedule and Gradient Clipping | medium | 20 | `LambdaLR`, global-norm clipping |
| pt11 | Parameter Groups: No-Decay Sets, LR Multipliers, Freezing | medium | 20 | no-decay rules, layer-wise LR, freezing by name |
| pt12 | Losses from Scratch | medium | 30 | CE with smoothing / ignore_index, stable BCE, focal loss, KL direction |
| pt13 | Normalisation Layers: LayerNorm, RMSNorm, BatchNorm1d | medium | 30 | reductions, running statistics, train/eval behaviour |
| pt14 | Forward Hooks: Capturing Intermediate Features | easy | 20 | hooks as a context manager, features for OoD detection |
| pt15 | Gradient Accumulation, Checkpoints and Reproducibility | medium | 25 | loss scaling, exact resume, RNG state |
| pt16 | Conv2d via unfold | medium | 25 | im2col, convolution as matmul, groups |
| pt17 | Tensor Puzzles I: Broadcasting Building Blocks | medium | 30 | one-line `ones`, `eye`, `triu`, `cumsum`, `roll` ... from `arange`, `where` and broadcasting |
| pt18 | Tensor Puzzles II: Masks, Scatter and Buckets | hard | 40 | `compress`, `bincount`, `scatter_add`, `bucketize` ... as index tables and one-hot matmuls |
