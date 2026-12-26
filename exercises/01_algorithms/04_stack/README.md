# 04 · Stack

A stack answers one question in O(1): **what is the most recent thing that is still open / still
waiting?** In Python a plain `list` is the stack: `append` pushes, `pop()` pops, `[-1]` peeks.

## Recognise it

- **Nesting and matching**: brackets, tags, "the closer must match the latest unmatched opener"
  (alg19, alg23). Push openers, pop on closers.
- **Expression evaluation**: postfix/RPN (alg21), infix with precedence (alg24). Operands wait on the
  stack until their operator arrives.
- **"Next greater / next smaller element"**, "how many days until…", spans, histogram areas: a
  **monotonic stack** of indices that are still waiting for their answer (alg22).
- **O(1) queries on a changing stack** (current minimum, maximum): store a summary next to each
  element (alg20).
- Anything recursive you must make iterative (Python's recursion limit is about 1000): an explicit
  stack replaces the call stack.

## Templates

**Matching** (alg19, alg23):

```python
match = {")": "(", "]": "[", "}": "{"}
stack = []
for ch in s:
    if ch in match:
        if not stack or stack[-1] != match[ch]:
            return False             # closer with no matching opener on top
        stack.pop()
    else:
        stack.append(ch)             # push indices instead of chars when you must know WHERE
return not stack                     # leftovers were never closed
```

**Monotonic stack: next greater element to the right** (alg22):

```python
ans = [0] * len(a)                   # or [-1] * n: "no greater element"
stack = []                           # indices still waiting; their values are non-increasing
for i, x in enumerate(a):
    while stack and x > a[stack[-1]]:
        j = stack.pop()
        ans[j] = i - j               # or a[i], or i: whatever the problem wants
    stack.append(i)
```

Variants: `<` for next smaller; iterate right-to-left for "previous greater"; `>=` if equal values
should count. Each index is pushed once and popped at most once, so it is O(n) overall even though the
`while` can pop many items in one step.

**Evaluating with pending operators** (alg21, alg24): numbers go on the stack; an operator pops its
operands (right operand first!) and pushes the result. For infix with two precedence levels, apply `*`
and `/` immediately to the top of the stack and defer `+`/`-` by pushing `+num` / `-num`, then sum.

**Augmented stack** (alg20): push `(x, summary_of_everything_below_and_x)`, e.g. `(x, min(x, current_min))`.

## Python pitfalls that show up here

- **Division**: `//` floors (`-7 // 2 == -4`); most problems (and C/Java) truncate toward zero
  (`-3`). Use `q = abs(a) // abs(b)` and fix the sign, or `int(a / b)` only for small values
  (it goes through a float).
- `stack[-1]` / `stack.pop()` on an empty list raises `IndexError`: check `if stack` first.
- `"-11".isdigit()` is `False`: test for operators, not for digits.
- Building a string with `s = s[:i] + s[i + 1:]` in a loop is O(n²): collect characters in a list
  and `"".join` once.

## Common bugs

- Forgetting the final check (`return not stack`) or the leftover items at the end.
- Operand order for `-` and `/` (`a b -` is `a - b`: pop `b` first).
- Forgetting to flush the last number when parsing (alg24): handle the end of the string explicitly.
- Monotonic stack with values instead of indices (you usually need the distance or the position).

## Exercises (easiest first)

| id | Problem | Level | Target |
|---|---|---|---|
| alg19 | Valid Parentheses | easy | 10 min |
| alg20 | Min Stack | medium | 20 min |
| alg21 | Evaluate Reverse Polish Notation | medium | 20 min |
| alg22 | Daily Temperatures (monotonic stack) | medium | 25 min |
| alg23 | Minimum Remove to Make Valid Parentheses | medium | 25 min |
| alg24 | Basic Calculator II | medium | 30 min |

Start with `python gym.py start alg19`.
