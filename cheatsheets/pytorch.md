# PyTorch cheat sheet

Signatures, shapes and the gotcha that goes with each one. Drilled in pt01 to pt16 and used in every later track
(architectures, SSL, RL, debugging, distributed). Concepts are explained in `exercises/03_pytorch_basics/README.md`.
Also here: a NumPy-to-PyTorch translation table, a compact nanoGPT-style GPT with the details interviewers probe,
and, at the very end, worked solutions to the Tensor Puzzles.

```python
import math
import torch
import torch.nn as nn
import torch.nn.functional as F
```

## Shape conventions

| Data | Shape |
|---|---|
| tabular batch | `(B, D)` |
| sequence / tokens | `(B, T)` token ids (`int64`), `(B, T, D)` embeddings |
| attention heads | `(B, H, T, Dh)` with `D = H * Dh` |
| logits over a vocabulary | `(B, T, V)` |
| images, conv layers | `(B, C, H, W)` (channels first) |
| 1-D conv / BatchNorm1d over time | `(B, C, L)` |
| ViT patches | `(B, N, C * P * P)` with `N = (H / P) * (W / P)`, row-major patch order |

## Create, dtype, device

| Want | Code |
|---|---|
| from data | `torch.tensor(data)` (copies), `torch.as_tensor(arr)`, `torch.from_numpy(arr)` (shares memory) |
| constants | `torch.zeros(B, D)`, `torch.ones_like(x)`, `torch.full((B, T), -1)`, `torch.empty(n)` (garbage) |
| ranges | `torch.arange(T)` (`int64`), `torch.linspace(0, 1, 11)` |
| random | `torch.randn(B, D)`, `torch.rand(n)`, `torch.randint(0, V, (B, T))`, `torch.randperm(n)` |
| seeded | `torch.manual_seed(0)` or `g = torch.Generator().manual_seed(0); torch.randn(3, generator=g)` |
| identity, triangle | `torch.eye(n)`, `torch.tril(torch.ones(T, T, dtype=torch.bool))` |
| match another tensor | `torch.zeros_like(x)`, `x.new_zeros(B, D)` (same dtype and device) |
| move / cast | `x.to(device)`, `x.to(torch.float32)`, `x.float()`, `x.long()`, `x.to(other)` |
| back to Python / NumPy | `x.item()` (one element), `x.tolist()`, `x.detach().cpu().numpy()` |
| device | `device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"` (the gym's tests run on CPU) |

Defaults: floats are `float32`, integers `int64`. `torch.tensor([1, 2]) / 2` gives floats; `//` floors.
Class labels and indices must be `int64` (`long`); masks are `bool`.

## Coming from NumPy

| NumPy | PyTorch | Watch out |
|---|---|---|
| `axis=`, `keepdims=` | `dim=`, `keepdim=` | singular `keepdim` |
| `x.size`, `x.shape` | `x.numel()`, `x.shape` | `x.size()` is the **shape** in PyTorch |
| `x.astype(np.float32)` | `x.to(torch.float32)`, `x.float()` | |
| `x.copy()` | `x.clone()` | `clone` stays in the autograd graph; `x.detach().clone()` for a frozen copy |
| `np.concatenate`, `np.stack`, `np.expand_dims(x, 1)` | `torch.cat`, `torch.stack`, `x.unsqueeze(1)` | |
| `np.tile(x, (2, 1))` | `x.repeat(2, 1)` | PyTorch's `repeat` is NumPy's **tile** |
| `np.repeat(x, 3, axis=0)` | `x.repeat_interleave(3, dim=0)` | |
| `np.clip(x, lo, hi)` | `x.clamp(lo, hi)`, `x.clamp(min=0)` | |
| `x.max(axis=1)` → values | `x.max(dim=1)` → `(values, indices)`; values only: `x.amax(dim=1)` | same for `min`, `median`, `mode`, `sort`, `topk` |
| `np.argsort(-x)` | `x.argsort(descending=True)` | |
| `x.var()` (`ddof=0`) | `x.var(correction=0)` | PyTorch defaults to `correction=1`, the sample variance |
| `np.where(cond)` (indices) | `torch.nonzero(cond, as_tuple=True)` | `torch.nonzero(cond)` is `(K, ndim)` like `np.argwhere` |
| `np.take_along_axis(x, idx, 1)` | `x.gather(1, idx)` | |
| `np.add.at(acc, idx, v)` | `acc.index_add_(0, idx, v)` or `scatter_add_` | |
| `x.T` on N-D arrays | `x.mT` (last two dims) or `x.permute(...)` | `x.T` on N-D tensors is deprecated |
| `np.random.default_rng(0)` | `torch.Generator().manual_seed(0)` | pass it as `generator=` |
| `np.linalg.*`, `np.einsum` | `torch.linalg.*`, `torch.einsum` | same names: `solve`, `cholesky`, `eigh`, `svd`, `slogdet`, `norm` |
| `np.allclose`, `np.testing.assert_allclose` | `torch.allclose`, `torch.testing.assert_close` | |

## Maths and reductions

| Want | Code |
|---|---|
| reduce | `x.sum(dim, keepdim=True)`, `x.mean(dim)`, `x.prod(dim)`, `x.logsumexp(dim)`, `torch.linalg.vector_norm(x, dim=-1)` |
| several dims at once | `x.mean(dim=(-2, -1))`, `x.amax(dim=(-2, -1))` |
| running ops | `x.cumsum(dim)`, `x.cumprod(dim)`, `vals, idx = x.cummax(dim)`, `torch.logcumsumexp(x, dim)` |
| differences, reverse, shift | `torch.diff(x, dim=-1)`, `x.flip(-1)`, `x.roll(1, dims=-1)` (`out[i] = x[i - 1]`) |
| clamp, interpolate | `x.clamp(min=0)`, `torch.lerp(a, b, w)` (= `a + w * (b - a)`) |
| counts, unique values | `torch.bincount(x, minlength=K)`, `vals, counts = torch.unique(x, return_counts=True)` |
| one-hot | `F.one_hot(y, num_classes=K)` (`int64`: call `.float()` before a matmul) |
| unit vectors | `F.normalize(x, dim=-1)` (= `x / x.norm(dim=-1, keepdim=True).clamp_min(1e-12)`) |
| pairwise distances | `torch.cdist(a, b)` → `(N, M)` Euclidean; `torch.cdist(a, b) ** 2` for squared |
| triangle indices | `i, j = torch.triu_indices(n, n, offset=1)` |
| NaN handling | `torch.isfinite(x).all()`, `torch.nan_to_num(x)`, `torch.nanmean(x)` |
| element-wise maximum of two tensors | `torch.maximum(a, b)` (`torch.max(a, b)` also works; `x.max()` reduces) |

## Reshape

| Want | Code |
|---|---|
| reshape (no copy, needs contiguous) | `x.view(B, T, H, Dh)` |
| reshape (copies if needed) | `x.reshape(B, -1)` |
| after `transpose` / `permute` | `.contiguous().view(...)` or just `.reshape(...)` |
| swap two dims / any order | `x.transpose(1, 2)`, `x.permute(0, 2, 3, 1)`, `x.mT` (last two) |
| add / remove a size-1 dim | `x.unsqueeze(1)`, `x[:, None]`, `x.squeeze(-1)` (always name the dim) |
| flatten / unflatten | `x.flatten(1)` → `(B, rest)`, `x.unflatten(-1, (H, Dh))` |
| broadcast without copying | `x.expand(B, -1, -1)` (only size-1 dims), copy instead: `x.repeat(B, 1, 1)` |
| join | `torch.cat([a, b], dim=-1)` (existing dim), `torch.stack([a, b], dim=0)` (new dim) |
| split | `q, k, v = x.chunk(3, dim=-1)`, `x.split([d1, d2], dim=-1)`, `x.unbind(0)` |
| split heads | `x.view(B, T, H, Dh).transpose(1, 2)` → `(B, H, T, Dh)` |
| merge heads | `y.transpose(1, 2).reshape(B, T, H * Dh)` |
| image to patches | `x.reshape(B, C, H // P, P, W // P, P).permute(0, 2, 4, 1, 3, 5).reshape(B, -1, C * P * P)` = `F.unfold(x, P, stride=P).transpose(1, 2)` (ar12) |
| sliding windows | `x.unfold(dim, size, step)`; for images `F.unfold(x, kernel_size=k, stride=s, padding=p)` → `(B, C * k * k, L)` (pt16) |

## Index, gather, scatter

| Want | Code |
|---|---|
| pick `x[i, y[i]]` per row | `x[torch.arange(B), y]` or `x.gather(1, y[:, None]).squeeze(1)` |
| gather along a dim | `x.gather(dim, idx)`: out has `idx`'s shape; for `dim=1`, `out[i][j] = x[i][idx[i][j]]` |
| gather rows of every batch element | `x.gather(1, idx[..., None].expand(-1, -1, D))` for `x (B, T, D)`, `idx (B, K)` (wm05) |
| scatter-add | `out.scatter_add_(dim, idx, src)` (`out[i][idx[i][j]] += src[i][j]` for `dim=1`), `out.index_add_(0, idx, src)` |
| scatter with max / mean | `out.scatter_reduce(dim, idx, src, reduce="amax", include_self=False)` |
| mask out | `x.masked_fill(mask, float("-inf"))` (fills where `mask` is True) |
| element-wise choice | `torch.where(cond, a, b)`; indices: `torch.nonzero(mask)` → `(K, ndim)` |
| top-k / sort | `vals, idx = x.topk(k, dim=-1)`, `vals, idx = x.sort(dim=-1, descending=True)`, `x.argsort(dim=-1)` |
| argmax | `x.argmax(dim=-1)` (`keepdim=True` to keep the dim) |
| sample from probabilities | `torch.multinomial(probs, num_samples=1)` (rows need not sum to 1) |
| random subset per row | `torch.rand(B, T).argsort(dim=-1)[:, :k]` (wm05) |
| bins / inverse CDF | `torch.searchsorted(cdf, u)`, `torch.bucketize(x, boundaries)` |
| boolean select | `x[mask]` → 1-D (or `(K, D)` with a `(B, T)` mask on `(B, T, D)`) |

## einsum and matrix products

`a @ b` and `torch.matmul` broadcast leading (batch) dims: `(B, H, T, Dh) @ (B, H, Dh, S) → (B, H, T, S)`.
`torch.bmm` needs exactly 3-D. `*` is element-wise.

| Operation | einsum |
|---|---|
| attention scores | `torch.einsum("bhqd,bhkd->bhqk", q, k)` |
| attention output | `torch.einsum("bhqk,bhkd->bhqd", p, v)` |
| per-row dot product | `torch.einsum("bd,bd->b", a, b)` |
| similarity matrix | `torch.einsum("nd,md->nm", a, b)` (= `a @ b.T`) |
| batched linear map | `torch.einsum("btd,de->bte", x, w)` (= `x @ w`) |
| per-expert weights | `torch.einsum("btd,edh->bteh", x, w)` |

## Autograd

| Want | Code |
|---|---|
| track gradients | `w = torch.randn(3, requires_grad=True)` or `w.requires_grad_()` |
| backpropagate | `loss.backward()` (loss must be a scalar, otherwise pass `gradient=`) |
| gradients accumulate | call `opt.zero_grad(set_to_none=True)` (or `w.grad = None`) every step |
| stop gradient | `x.detach()` (shares storage), `with torch.no_grad():`, `@torch.inference_mode()` |
| straight-through estimator | `x + (q - x).detach()`: forward value `q`, gradient of identity |
| gradient of a non-leaf | `h.retain_grad()` before `backward`, or a hook `h.register_hook(fn)` |
| gradients as tensors | `torch.autograd.grad(out, [x], create_graph=True)` (higher order, gradient penalties) |
| backward twice through a graph | `loss.backward(retain_graph=True)` the first time |
| check a custom backward | `torch.autograd.gradcheck(fn, (x.double().requires_grad_(),))` |
| find the op that made a NaN | `torch.autograd.set_detect_anomaly(True)` (slow; debugging only) |
| freeze parameters | `p.requires_grad_(False)` for each, or `module.requires_grad_(False)` |
| EMA of weights (a teacher network, wm04) | `with torch.no_grad():` then `for pt, ps in zip(teacher.parameters(), student.parameters()): pt.lerp_(ps, 1 - m)` |
| per-sample gradients, Jacobians | `torch.func.vmap(torch.func.grad(loss_fn), in_dims=(None, 0, 0))(params, xb, yb)`, `torch.func.jacrev(f)(x)` |
| call a module with other weights | `torch.func.functional_call(model, params_dict, (x,))` (meta-learning, ensembles) |

```python
class RoundSTE(torch.autograd.Function):          # pt05
    @staticmethod
    def forward(ctx, x):
        return torch.round(x)

    @staticmethod
    def backward(ctx, grad_out):
        return grad_out                            # pretend round() was the identity


class GradReverse(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x, lambd: float):
        ctx.lambd = lambd                          # non-tensors go on ctx; tensors via ctx.save_for_backward
        return x.view_as(x)

    @staticmethod
    def backward(ctx, grad_out):
        return -ctx.lambd * grad_out, None         # one gradient per forward input (None for non-tensors)


y = RoundSTE.apply(torch.randn(4, requires_grad=True))   # call .apply, never forward() directly
```

Leaf tensors that require grad cannot be modified in place outside `torch.no_grad()`. An in-place op on a tensor
that backward still needs raises "modified by an inplace operation": replace `x += y` with `x = x + y`.

## nn.Module

```python
class MLP(nn.Module):                              # pt06
    def __init__(self, d_in: int, d_hidden: int, d_out: int, p_drop: float = 0.1) -> None:
        super().__init__()                         # first line, always
        self.fc1 = nn.Linear(d_in, d_hidden)
        self.fc2 = nn.Linear(d_hidden, d_out)
        self.drop = nn.Dropout(p_drop)
        self.blocks = nn.ModuleList([nn.Linear(d_hidden, d_hidden) for _ in range(2)])   # not a Python list
        self.scale = nn.Parameter(torch.ones(d_hidden))          # learnable, appears in .parameters()
        self.register_buffer("mask", torch.tril(torch.ones(8, 8)), persistent=False)   # moves with .to()

    def forward(self, x: torch.Tensor) -> torch.Tensor:          # call model(x), not model.forward(x)
        h = self.drop(F.gelu(self.fc1(x))) * self.scale
        for blk in self.blocks:
            h = h + blk(h)
        return self.fc2(h)


def init_weights(m: nn.Module) -> None:
    if isinstance(m, nn.Linear):
        nn.init.trunc_normal_(m.weight, std=0.02)  # also: xavier_uniform_, kaiming_normal_(nonlinearity="relu")
        if m.bias is not None:
            nn.init.zeros_(m.bias)

model = MLP(16, 64, 4)
model.apply(init_weights)                          # recursive over every submodule
n_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
```

- `nn.Linear(d_in, d_out)`: `weight` is `(d_out, d_in)`, `y = x @ W.T + b`; applies to the last dim of any shape.
- `model.train()` / `model.eval()` switch dropout and batch-norm behaviour. They do **not** disable gradients.
- `model.state_dict()` / `model.load_state_dict(sd)` hold parameters **and** persistent buffers.
- `named_parameters()`, `named_modules()`, `children()`; weight tying: `self.head.weight = self.tok_emb.weight`.
- Forward hook (pt14): `h = layer.register_forward_hook(lambda mod, inp, out: feats.append(out.detach()))`,
  then `h.remove()`.

## The training loop

```python
def train(model, train_loader, val_loader, epochs: int, device: str = "cpu") -> None:   # pt07
    model.to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=0.01)
    for epoch in range(epochs):
        model.train()
        for xb, yb in train_loader:
            xb, yb = xb.to(device), yb.to(device)
            logits = model(xb)
            loss = F.cross_entropy(logits, yb)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)   # returns the norm before clipping
            opt.step()

        model.eval()
        correct = total = 0
        with torch.no_grad():
            for xb, yb in val_loader:
                pred = model(xb.to(device)).argmax(-1)
                correct += (pred == yb.to(device)).sum().item()
                total += yb.numel()
        print(f"epoch {epoch}: loss {loss.item():.4f}, val acc {correct / total:.3f}")
```

| Extra | How |
|---|---|
| gradient accumulation (pt15) | `(loss / accum).backward()`; step, clip and zero only when `(i + 1) % accum == 0` |
| LR schedule | `sched.step()` after `opt.step()`, once per step (or per epoch, as the schedule expects) |
| mixed precision, bf16 | `with torch.autocast(device_type="cuda", dtype=torch.bfloat16): loss = ...` (no scaler) |
| mixed precision, fp16 | `scaler = torch.amp.GradScaler("cuda")`; `scaler.scale(loss).backward()`; `scaler.unscale_(opt)` before clipping; `scaler.step(opt)`; `scaler.update()` |
| checkpoint | `torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(), "step": step}, path)` |
| resume | `ck = torch.load(path, map_location="cpu")` (`weights_only=True` is the default since 2.6), then `load_state_dict` each part |
| reproducibility | seed `random`, `numpy` and `torch`; `torch.use_deterministic_algorithms(True)`; seed the DataLoader `generator` |
| overfit one batch | first sanity check: the loss on a single repeated batch must go to about 0 |

## Data

```python
from torch.utils.data import DataLoader, Dataset, TensorDataset
from torch.nn.utils.rnn import pad_sequence


class SeqDataset(Dataset):                         # pt08
    def __init__(self, seqs: list[list[int]], labels: list[int]) -> None:
        self.seqs, self.labels = seqs, labels

    def __len__(self) -> int:
        return len(self.seqs)

    def __getitem__(self, i: int):
        return torch.tensor(self.seqs[i]), self.labels[i]


def collate(batch, pad_id: int = 0):
    seqs, labels = zip(*batch)
    lengths = torch.tensor([len(s) for s in seqs])
    x = pad_sequence(seqs, batch_first=True, padding_value=pad_id)          # (B, T_max)
    mask = torch.arange(x.size(1))[None, :] < lengths[:, None]              # True on real tokens
    return x, torch.tensor(labels), mask


loader = DataLoader(SeqDataset([[1, 2, 3], [4]], [0, 1]), batch_size=2, shuffle=True,
                    collate_fn=collate, generator=torch.Generator().manual_seed(0))
simple = DataLoader(TensorDataset(torch.randn(100, 8), torch.randint(0, 3, (100,))), batch_size=32)
```

Masked mean over real tokens: `(h * mask[..., None]).sum(1) / mask.sum(1, keepdim=True).clamp(min=1)`.

## Optimisers and schedules

| Optimiser | Update (per parameter, gradient `g`) |
|---|---|
| SGD + momentum (PyTorch form) | `buf = mu * buf + g`; `p -= lr * buf` (Nesterov: `p -= lr * (g + mu * buf)`) |
| Adam | `m = b1*m + (1-b1)*g`; `v = b2*v + (1-b2)*g**2`; `m_hat = m / (1 - b1**t)`; `v_hat = v / (1 - b2**t)`; `p -= lr * m_hat / (sqrt(v_hat) + eps)` |
| Adam with L2 | add `wd * p` to `g` first (decay gets rescaled by Adam) |
| AdamW | Adam step plus decoupled `p -= lr * wd * p` |

```python
decay, no_decay = [], []                           # pt11: no weight decay on biases and norm weights
for name, p in model.named_parameters():
    if p.requires_grad:
        (decay if p.ndim >= 2 else no_decay).append(p)
opt = torch.optim.AdamW([{"params": decay, "weight_decay": 0.1},
                         {"params": no_decay, "weight_decay": 0.0}], lr=3e-4, betas=(0.9, 0.95))


def warmup_cosine(step: int, warmup: int = 100, total: int = 1000, min_ratio: float = 0.1) -> float:   # pt10
    if step < warmup:
        return (step + 1) / warmup                 # conventions differ: follow the exercise statement
    t = min(1.0, (step - warmup) / max(1, total - warmup))
    return min_ratio + (1 - min_ratio) * 0.5 * (1 + math.cos(math.pi * t))

sched = torch.optim.lr_scheduler.LambdaLR(opt, warmup_cosine)   # multiplies each group's base lr
```

Group options: `opt.param_groups[i]["lr"]`; a per-group `"lr"` key overrides the default (LR multipliers).

## Losses

| Loss | Inputs | Notes |
|---|---|---|
| `F.cross_entropy(logits, y)` | logits `(N, C)` raw, `y (N,)` `int64` | applies log-softmax itself; for `(B, T, V)` pass `logits.reshape(-1, V)`, `y.reshape(-1)` or `logits.transpose(1, 2)`; `ignore_index=-100`, `label_smoothing=0.1`; `y` may also be `(N, C)` probabilities |
| `F.nll_loss(log_probs, y)` | after `F.log_softmax(logits, -1)` | |
| `F.binary_cross_entropy_with_logits(z, y)` | same shapes, `y` **float** | stable; `pos_weight` for imbalance; avoid `sigmoid` + `F.binary_cross_entropy` |
| `F.mse_loss(pred, y)`, `F.l1_loss` | same shapes | mean over all elements; check shapes match (`(N, 1)` vs `(N,)`) |
| `F.smooth_l1_loss(pred, y, beta=1.0)`, `F.huber_loss(delta=1.0)` | same shapes | robust regression |
| `F.kl_div(log_q, p, reduction="batchmean")` | input **log**-probs, target probs | computes KL(p ‖ q); `log_target=True` if `p` is in log space too |
| `F.cosine_similarity(a, b, dim=-1)` | | `F.normalize(x, dim=-1)` then `a @ b.T` for a matrix |
| `F.gaussian_nll_loss(mu, y, var)` | | `var` must be positive (`F.softplus`) |
| InfoNCE / CLIP (wm01) | `logits = a @ b.T / tau`, `labels = torch.arange(N)` | `(F.cross_entropy(logits, labels) + F.cross_entropy(logits.T, labels)) / 2` |

`reduction="none"` returns per-element losses for masking or weighting.

## Layers and functional ops

| Layer | Input → output | Notes |
|---|---|---|
| `nn.Embedding(V, D)` | `(B, T)` long → `(B, T, D)` | `padding_idx` gets no gradient |
| `nn.Conv2d(C_in, C_out, k, stride, padding)` | `(B, C_in, H, W)` → `(B, C_out, H', W')` | `H' = floor((H + 2p - d(k - 1) - 1) / s) + 1`; `padding="same"` for stride 1 |
| `nn.ConvTranspose2d` | | `H' = (H - 1)s - 2p + d(k - 1) + output_padding + 1` |
| `nn.MaxPool2d(2)`, `nn.AdaptiveAvgPool2d(1)` | | global pooling: `x.mean((-2, -1))` |
| `nn.LayerNorm(D)` | normalises the last dim | `eps=1e-5`; RMSNorm: `x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + eps) * w` |
| `nn.BatchNorm1d(C)` | `(B, C)` or `(B, C, L)` | statistics per channel over batch (and length); uses running stats in `eval()`; `nn.BatchNorm2d` for images |
| `nn.Dropout(p)` | | scales kept units by `1 / (1 - p)` in training; identity in `eval()` |
| `nn.LSTM(D, Hd, batch_first=True)` | `(B, T, D)` → `out (B, T, Hd), (h, c)` | `h, c` are `(layers, B, Hd)` |
| `nn.MultiheadAttention(D, H, batch_first=True)` | `attn(q, k, v, key_padding_mask=, attn_mask=)` | its boolean masks mean **True = ignore** |
| `F.scaled_dot_product_attention(q, k, v, attn_mask=None, is_causal=False)` | `(B, H, T, Dh)` | its boolean mask means **True = attend** (the opposite of `nn.MultiheadAttention`) |
| `F.pad(x, (left, right, top, bottom))` | | pads the **last** dim first |
| `F.interpolate(x, scale_factor=2, mode="nearest")` | | `mode="bilinear"` for images |

Activations: `F.relu`, `F.gelu`, `F.silu` (SwiGLU: `F.silu(x @ W1) * (x @ W3)`), `torch.tanh`, `torch.sigmoid`,
`F.softplus`, `torch.softmax(x, dim=-1)`, `F.log_softmax(x, dim=-1)`, `torch.logsumexp(x, dim=-1)`.

## Attention and decoding snippets

```python
def attention(q, k, v, causal: bool = False, pad_mask=None):   # (B, H, T, Dh); pad_mask (B, S) True = real
    scores = q @ k.transpose(-2, -1) / math.sqrt(q.size(-1))    # (B, H, T, S)
    if causal:
        T, S = scores.shape[-2:]
        keep = torch.ones(T, S, dtype=torch.bool, device=q.device).tril(diagonal=S - T)   # works with a KV cache
        scores = scores.masked_fill(~keep, float("-inf"))
    if pad_mask is not None:
        scores = scores.masked_fill(~pad_mask[:, None, None, :], float("-inf"))
    return torch.softmax(scores, dim=-1) @ v                    # a fully masked row gives NaN: avoid it


def sample_next(logits, temperature: float = 1.0, top_k: int | None = None, top_p: float | None = None):
    logits = logits / max(temperature, 1e-8)                    # (B, V)
    if top_k is not None:
        kth = logits.topk(top_k, dim=-1).values[..., -1:]
        logits = logits.masked_fill(logits < kth, float("-inf"))
    probs = torch.softmax(logits, dim=-1)
    if top_p is not None:
        sorted_p, idx = probs.sort(dim=-1, descending=True)
        drop = sorted_p.cumsum(-1) - sorted_p > top_p           # keep the smallest prefix with mass >= top_p
        sorted_p = sorted_p.masked_fill(drop, 0.0)
        return idx.gather(-1, torch.multinomial(sorted_p, 1))   # (B, 1)
    return torch.multinomial(probs, 1)


def rotate_half(x):                                             # RoPE, "half-split" convention (ar06)
    x1, x2 = x.chunk(2, dim=-1)
    return torch.cat([-x2, x1], dim=-1)

def apply_rope(x, pos, base: float = 10000.0):                  # x (B, H, T, Dh), pos (T,)
    inv_freq = base ** (-torch.arange(0, x.size(-1), 2, dtype=torch.float32) / x.size(-1))
    ang = pos[:, None].float() * inv_freq[None, :]              # (T, Dh / 2)
    cos, sin = ang.cos().repeat(1, 2), ang.sin().repeat(1, 2)   # (T, Dh)
    return x * cos + rotate_half(x) * sin
```

- KV cache (ar09): `k = torch.cat([k_cache, k_new], dim=2)` on `(B, H, T, Dh)`; queries are only the new tokens.
- GQA (ar08): `k.repeat_interleave(H // H_kv, dim=1)` before the score matmul.
- Greedy decoding: `logits[:, -1].argmax(-1, keepdim=True)`, then `torch.cat([ids, next_id], dim=1)`.

## Probability distributions

```python
from torch.distributions import Categorical, Independent, Normal, kl_divergence

mu, log_std = torch.zeros(4, 2, requires_grad=True), torch.zeros(4, 2, requires_grad=True)
policy = Independent(Normal(mu, log_std.exp()), 1)   # diagonal Gaussian; log_prob sums over the last dim
action = policy.rsample()                            # reparameterised: gradients reach mu and log_std
logp = policy.log_prob(action)                       # (4,)
tokens = Categorical(logits=torch.randn(4, 3))       # pass logits, not probabilities
kl = kl_divergence(tokens, Categorical(logits=torch.zeros(4, 3)))   # (4,), KL(tokens || uniform)
```

| Want | Code |
|---|---|
| sample without / with gradients | `d.sample()` (no gradient; REINFORCE uses `log_prob`), `d.rsample()` (reparameterisation trick) |
| log-density, entropy | `d.log_prob(x)`, `d.entropy()` |
| treat the last dims as one event | `Independent(Normal(mu, std), 1)`: `log_prob` returns one value per row |
| tanh-squashed Gaussian (rl07) | `TransformedDistribution(Normal(mu, std), [TanhTransform(cache_size=1)])` (from `torch.distributions.transforms`) |
| KL between distributions | `kl_divergence(p, q)` (closed form when registered, e.g. two Normals, two Categoricals) |

## A GPT in the nanoGPT style (ar04, ar05, ar10)

Karpathy's nanoGPT (github.com/karpathy/nanoGPT) is the reference most interviewers have in mind for "write a small
GPT". Its author marked it deprecated in November 2025 in favour of the larger nanochat, but `model.py` and
`train.py` are still the clearest compact version. This keeps its names (`c_attn`, `c_proj`, `wte`, `wpe`, `ln_f`);
ar05 asks you to write the same model, so try that first.

```python
from dataclasses import dataclass


@dataclass
class GPTConfig:                       # GPT-2 small: vocab 50304, block 1024, 12 layers, 12 heads, 768 wide
    vocab_size: int = 65               # characters of tiny Shakespeare
    block_size: int = 64               # longest context
    n_layer: int = 2
    n_head: int = 4
    n_embd: int = 64
    dropout: float = 0.0


class CausalSelfAttention(nn.Module):
    def __init__(self, cfg: GPTConfig) -> None:
        super().__init__()
        self.n_head, self.dropout = cfg.n_head, cfg.dropout
        self.c_attn = nn.Linear(cfg.n_embd, 3 * cfg.n_embd)   # q, k and v from ONE matmul
        self.c_proj = nn.Linear(cfg.n_embd, cfg.n_embd)
        self.resid_drop = nn.Dropout(cfg.dropout)

    def forward(self, x: torch.Tensor) -> torch.Tensor:      # (B, T, C)
        B, T, C = x.shape
        q, k, v = self.c_attn(x).split(C, dim=2)
        q, k, v = (t.view(B, T, self.n_head, C // self.n_head).transpose(1, 2) for t in (q, k, v))   # (B, H, T, Dh)
        p = self.dropout if self.training else 0.0
        y = F.scaled_dot_product_attention(q, k, v, is_causal=True, dropout_p=p)   # flash kernel when available
        y = y.transpose(1, 2).contiguous().view(B, T, C)      # merge the heads
        return self.resid_drop(self.c_proj(y))


class FeedForward(nn.Module):          # nanoGPT calls it MLP
    def __init__(self, cfg: GPTConfig) -> None:
        super().__init__()
        self.c_fc = nn.Linear(cfg.n_embd, 4 * cfg.n_embd)
        self.c_proj = nn.Linear(4 * cfg.n_embd, cfg.n_embd)
        self.drop = nn.Dropout(cfg.dropout)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.drop(self.c_proj(F.gelu(self.c_fc(x))))   # exact GELU, as GPT-2


class Block(nn.Module):
    def __init__(self, cfg: GPTConfig) -> None:
        super().__init__()
        self.ln_1, self.attn = nn.LayerNorm(cfg.n_embd), CausalSelfAttention(cfg)
        self.ln_2, self.mlp = nn.LayerNorm(cfg.n_embd), FeedForward(cfg)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = x + self.attn(self.ln_1(x))                       # pre-LN: normalise each sub-layer's INPUT
        return x + self.mlp(self.ln_2(x))


class GPT(nn.Module):
    def __init__(self, cfg: GPTConfig) -> None:
        super().__init__()
        self.cfg = cfg
        self.wte = nn.Embedding(cfg.vocab_size, cfg.n_embd)   # token embeddings
        self.wpe = nn.Embedding(cfg.block_size, cfg.n_embd)   # learned absolute positions
        self.drop = nn.Dropout(cfg.dropout)
        self.h = nn.ModuleList([Block(cfg) for _ in range(cfg.n_layer)])
        self.ln_f = nn.LayerNorm(cfg.n_embd)                  # final norm: pre-LN leaves the stream un-normalised
        self.lm_head = nn.Linear(cfg.n_embd, cfg.vocab_size, bias=False)
        self.wte.weight = self.lm_head.weight                 # weight tying: one (V, C) matrix
        self.apply(self._init_weights)
        for name, p in self.named_parameters():               # residual projections: shrink with depth
            if name.endswith("c_proj.weight"):
                nn.init.normal_(p, mean=0.0, std=0.02 / math.sqrt(2 * cfg.n_layer))

    @staticmethod
    def _init_weights(m: nn.Module) -> None:
        if isinstance(m, (nn.Linear, nn.Embedding)):
            nn.init.normal_(m.weight, mean=0.0, std=0.02)
        if isinstance(m, nn.Linear) and m.bias is not None:
            nn.init.zeros_(m.bias)

    def forward(self, idx: torch.Tensor, targets: torch.Tensor | None = None):   # idx (B, T) int64
        B, T = idx.shape
        assert T <= self.cfg.block_size, f"sequence of {T} tokens > block_size {self.cfg.block_size}"
        x = self.drop(self.wte(idx) + self.wpe(torch.arange(T, device=idx.device)))
        for block in self.h:
            x = block(x)
        x = self.ln_f(x)
        if targets is None:                                   # inference: only the last position is needed
            return self.lm_head(x[:, [-1], :]), None          # (B, 1, V); the list index keeps the time dim
        logits = self.lm_head(x)                              # (B, T, V)
        loss = F.cross_entropy(logits.view(-1, logits.size(-1)), targets.view(-1), ignore_index=-1)
        return logits, loss

    @torch.no_grad()
    def generate(self, idx: torch.Tensor, max_new_tokens: int, temperature: float = 1.0, top_k: int | None = None):
        for _ in range(max_new_tokens):                       # call model.eval() first
            logits, _ = self(idx[:, -self.cfg.block_size:])  # crop: there are only block_size positions
            logits = logits[:, -1, :] / temperature
            if top_k is not None:
                kth = logits.topk(min(top_k, logits.size(-1))).values[:, [-1]]
                logits = logits.masked_fill(logits < kth, float("-inf"))
            next_id = torch.multinomial(torch.softmax(logits, dim=-1), num_samples=1)
            idx = torch.cat([idx, next_id], dim=1)
        return idx


def get_batch(data: torch.Tensor, block_size: int, batch_size: int, generator=None):   # data: 1-D token ids
    ix = torch.randint(len(data) - block_size, (batch_size,), generator=generator)
    x = torch.stack([data[i:i + block_size] for i in ix])
    y = torch.stack([data[i + 1:i + 1 + block_size] for i in ix])          # the same windows, shifted by one
    return x, y


@torch.no_grad()
def estimate_loss(model: nn.Module, data: torch.Tensor, block_size: int, batch_size: int = 8, iters: int = 10) -> float:
    model.eval()
    losses = torch.stack([model(*get_batch(data, block_size, batch_size))[1] for _ in range(iters)])
    model.train()
    return losses.mean().item()
```

| Detail interviewers ask about | nanoGPT's choice | Why |
|---|---|---|
| vocabulary size | GPT-2's 50257 padded to 50304 | a multiple of 64 makes the matmuls faster |
| q, k, v | one `c_attn` Linear of width `3C`, split, then `F.scaled_dot_product_attention(is_causal=True)` | one big matmul beats three small ones; the fused kernel never materialises `T x T` |
| block wiring | pre-LN `x + attn(ln_1(x))`, `x + mlp(ln_2(x))`, then a final `ln_f` | trains more stably at depth than post-LN |
| init | N(0, 0.02) for Linear and Embedding weights, zero biases; every `c_proj.weight` N(0, 0.02 / sqrt(2 · n_layer)) | each layer adds two residual branches; the scaling keeps the residual stream's variance from growing with depth |
| weight tying | `wte.weight = lm_head.weight` | saves `V · C` parameters (about 39M in GPT-2 small); `get_num_params` therefore subtracts only `wpe` |
| loss | `F.cross_entropy(logits.view(-1, V), targets.view(-1), ignore_index=-1)` | targets of -1 are skipped |
| inference forward | `lm_head` on `x[:, [-1], :]` only | saves `T - 1` big vocabulary matmuls per step |
| `generate` | crop to `block_size`, divide by temperature, optional top-k, `torch.multinomial`, append | no KV cache (ar09 adds one) |
| weight decay | parameters with `dim >= 2` (matmul weights, embeddings) get 0.1; biases and LayerNorm gains get 0 | the `decay` / `no_decay` groups in "Optimisers and schedules" |
| optimiser | AdamW, lr 6e-4, betas (0.9, 0.95), gradient clipping at 1.0 | GPT-3 settings |
| schedule | linear warmup, cosine decay to `min_lr = lr / 10` | `warmup_cosine` above |
| data | one long `uint16` token file read with `np.memmap`; random windows; `y` is `x` shifted by one | no padding and no epochs |
| gradient accumulation | `loss / grad_accum_steps` before `backward`; under DDP, gradients sync only on the last micro-step (`require_backward_grad_sync`) | the same update as one big batch |
| precision and speed | bf16 autocast (a `GradScaler` only for fp16), TF32 matmuls, `torch.compile` (checkpoint keys gain `_orig_mod.`) | |
| MFU | FLOPs per token about `6N + 12 · L · H · Q · T` (Q = head size), divided by the GPU's peak | the second term is attention |
| first sanity check | the initial loss is about `ln(vocab_size)`: 4.17 for 65 characters, 10.8 for GPT-2's vocabulary | anything far above means a broken init or masking |

## Performance and memory

| Want | How |
|---|---|
| compile the model | `model = torch.compile(model)`; the first call is slow; `state_dict` keys gain `_orig_mod.` |
| faster float32 matmuls on recent GPUs | `torch.set_float32_matmul_precision("high")` (TF32) |
| keep the GPU fed | `DataLoader(..., num_workers=4, pin_memory=True)`, then `x.to(device, non_blocking=True)` |
| time GPU code | `torch.cuda.synchronize()` before reading the clock: kernels run asynchronously |
| trade compute for memory | `torch.utils.checkpoint.checkpoint(block, x, use_reentrant=False)` (pt15) |
| peak memory | `torch.cuda.reset_peak_memory_stats()`, then `torch.cuda.max_memory_allocated()` |
| profile | `with torch.profiler.profile() as prof: ...`, then `print(prof.key_averages().table(sort_by="cpu_time_total"))` |
| avoid hidden host-device syncs | `.item()`, `print(t)`, `if t.any():` and boolean-mask indexing all wait for the GPU |
| inference | `model.eval()` and `@torch.inference_mode()`, bf16 autocast, a KV cache (ar09) |

## torch.distributed (ds02 to ds07)

| Call | Effect |
|---|---|
| `dist.init_process_group("gloo", rank=r, world_size=w)` | the gym's harness does this for you (`gymlib/distributed.py`) |
| `dist.get_rank()`, `dist.get_world_size()` | |
| `dist.all_reduce(t, op=dist.ReduceOp.SUM)` | **in place**; divide by the world size yourself for a mean |
| `dist.all_gather(list_of_tensors, t)` | fills a pre-allocated list; **no gradient** flows back |
| `torch.distributed.nn.functional.all_gather(t)` | differentiable version, returns a tuple (ds04) |
| `dist.all_gather_into_tensor(out, t)` | `out` has `world_size * t.shape[0]` rows |
| `dist.broadcast(t, src=0)` | in place |
| `dist.reduce_scatter_tensor(out, t)` | sum, then each rank keeps its slice |
| `dist.send(t, dst)`, `dist.recv(t, src)`, `dist.isend` / `irecv` + `.wait()` | point-to-point (ring all-reduce, ds07) |
| `dist.barrier()` | wait for everyone |

DDP: `model = nn.parallel.DistributedDataParallel(model)` averages gradients during `backward`. Use
`DistributedSampler(ds)` and call `sampler.set_epoch(epoch)` every epoch. Per-rank statistics (batch norm, SIGReg,
InfoNCE negatives) are **local** unless you gather or all-reduce them (ds05, ds06).

## Error messages decoded

| Message | Usual cause | Fix |
|---|---|---|
| `mat1 and mat2 shapes cannot be multiplied (AxB and CxD)` | `B != C` in a Linear or matmul | print shapes; check `in_features` and `flatten(1)` |
| `view size is not compatible with input tensor's size and stride` | `.view` after `transpose` / `permute` | `.reshape` or `.contiguous().view` |
| `Expected all tensors to be on the same device` | a tensor created without `device=` | `x.new_zeros`, `torch.zeros(..., device=x.device)`, register buffers |
| `expected target dtype to be Long or Byte, but got Float` (cross-entropy), `Expected tensor for argument #1 'indices' to have one of the following scalar types: Long, Int` (embedding) | float class labels or token ids | `.long()` |
| `result type Float can't be cast to the desired output type Long` | in-place float op on an int tensor | convert first |
| `Trying to backward through the graph a second time` | reusing a graph (RNN state, cached tensor) | `.detach()` carried state, or `retain_graph=True` if intended |
| `one of the variables needed for gradient computation has been modified by an inplace operation` | `x += ...`, `relu_(...)`, slicing assignment on a saved tensor | out-of-place ops |
| `element 0 of tensors does not require grad and does not have a grad_fn` | loss built under `no_grad`, or from `.detach()` / `.item()` / NumPy | keep the computation in torch |
| `grad can be implicitly created only for scalar outputs` | `backward()` on a non-scalar | reduce with `.mean()` / `.sum()` |
| `Boolean value of Tensor with more than one value is ambiguous` | `if tensor:` or `and`/`or` on tensors | `.any()`, `.all()`, `&`, `\|` |
| `CUDA error: device-side assert triggered` | label or index out of range | reproduce on CPU for a readable error |
| loss is `nan` | log(0), division by 0, `-inf - -inf` in a fully masked softmax, LR too high | `torch.isfinite(t).all()`, clamp, `eps`, lower LR, clip |
| loss does not decrease | missing `zero_grad`, `eval()` left on, wrong labels, LR, detached graph | overfit one batch first |

## Quick numbers (ds01, ar track)

- Linear layer: `d_in * d_out + d_out` parameters. Transformer block: about `12 * D**2` (attention `4 D**2`,
  MLP with 4x width `8 D**2`).
- Training compute: about `6 * params * tokens` FLOPs (2 forward + 4 backward); inference about `2 * params` per token.
- Mixed-precision Adam: about 16 bytes per parameter (bf16 weights and gradients 2 + 2, fp32 master copy 4, Adam
  `m` and `v` 4 + 4), before activations.
- KV cache: `2 * layers * B * T * H_kv * Dh * bytes_per_element`.
- Attention memory without fused kernels: `B * H * T * T` scores per layer.

## Testing and debugging helpers

```python
torch.testing.assert_close(mine, ref, rtol=1e-5, atol=1e-6)    # informative message on mismatch
assert x.shape == (B, T, D), x.shape
print(x.shape, x.dtype, x.device, x.requires_grad, x.grad_fn)
torch.set_printoptions(precision=4, sci_mode=False)
for name, p in model.named_parameters():
    if p.grad is None:
        print("no gradient reaches", name)                      # frozen, unused, or graph broken
```

## Tensor Puzzles: worked solutions (spoilers)

Sasha Rush's Tensor Puzzles (github.com/srush/Tensor-Puzzles) rebuild 21 common tensor functions in **one line**
each (under 80 columns), using only `arange`, `where`, indexing, broadcasting, arithmetic, comparisons, `@`,
`.shape` and the puzzles before it: no `sum`, `view`, other `torch.*` calls or loops. Solve them in the original
notebook first; come here to compare. The tests check every line below against the real function and the rules.

The moves behind all of them: `arange(n)[:, None] OP arange(m)` builds an `(n, m)` table of index relations;
`x @ table` sums over the rows the table selects (a one-hot table turns `@` into a gather or a scatter-add);
integer index arrays (`a[idx]`) reorder, repeat or select; `where` replaces `if`.

```python
def arange(i): return torch.arange(i)  # the two helpers the rules allow

def where(q, a, b): return torch.where(q, a, b)

def ones(i): return arange(i) * 0 + 1  # (i,)

def sum_(a): return ones(a.shape[0]) @ a[:, None]  # (1,); "sum" in the original

def outer(a, b): return a[:, None] * b[None, :]  # (i, j)

def diag(a): return a[arange(a.shape[0]), arange(a.shape[0])]  # (i,) from (i, i)

def eye(j): return where(arange(j)[:, None] == arange(j), 1, 0)  # (j, j)

def triu(j): return where(arange(j)[:, None] <= arange(j), 1, 0)  # ones on and above the diagonal

def cumsum(a): return a @ triu(a.shape[0])  # out[k] = a[0] + ... + a[k]

def diff(a, i): return a - where(arange(i) > 0, a[arange(i) - 1], 0)  # out[0] = a[0]

def vstack(a, b): return where(arange(2)[:, None] == 0, a, b)  # (2, i)

def roll(a, i): return a[(arange(i) + 1) % i]  # out[k] = a[k + 1], wrapping

def flip(a, i): return a[i - 1 - arange(i)]

def compress(g, v, i): return v @ where(g[:, None] & (cumsum(g * 1)[:, None] == arange(i) + 1), 1, 0)

def pad_to(a, i, j): return a @ where(arange(i)[:, None] == arange(j), 1, 0)  # truncate or zero-pad to (j,)

def sequence_mask(values, length): return where(arange(values.shape[1]) < length[:, None], values, 0)

def bincount(a, j): return ones(a.shape[0]) @ eye(j)[a]  # (j,): one-hot rows, summed

def scatter_add(values, link, j): return values @ eye(j)[link]  # out[link[k]] += values[k]

def flatten(a, i, j): return a[arange(i * j) // j, arange(i * j) % j]  # row-major

def linspace(i, j, n): return i + (j - i) * arange(n) / max(n - 1, 1)  # i, j: (1,) float tensors

def heaviside(a, b): return where(a == 0, b, where(a > 0, 1, 0))

def repeat(a, d): return outer(ones(d[0]), a)  # (d[0], i)

def bucketize(v, boundaries): return where(v[:, None] >= boundaries, 1, 0) @ ones(boundaries.shape[0])
```

`compress` sends `v[k]` (where `g[k]` is true) to output slot `cumsum(g)[k] - 1`. `sum_` is `sum` in the original,
renamed so it does not hide Python's builtin. Integer tensors throughout, as in the puzzles.
