# 13 · Greedy, trie, matrix and bits

A mixed bag of short patterns that turn up as warm-ups, or as the second question of a coding
round. Each one comes down to a single idea you should be able to state in one sentence and
defend with a short argument.

| Pattern | The one idea | Exercises |
|---|---|---|
| Greedy scan | keep one running summary (best so far, furthest reach, max to the right) | alg76, alg77, alg83 |
| Trie | a tree of prefixes; each node is a prefix, a flag marks complete words | alg78 |
| Matrix manipulation | derive the index mapping, then move elements with swaps or shrinking bounds | alg79, alg80, alg92 |
| Bits | XOR cancels pairs; shifts and masks read and build numbers bit by bit | alg81, alg93 |
| Sparse vectors | store only the non-zeros; iterate over the smaller side | alg82 |

## Greedy

A greedy algorithm makes the locally best choice and never reconsiders it. It is fast and short,
and **often wrong**, so the interview is about the justification.

**Recognise it**: a one-pass scan where one number summarises everything seen so far, or a
choice where taking the "biggest / earliest / furthest" option provably never hurts.

**Justify it** with one of:

* **An invariant.** Jump Game (alg77): "the reachable indices always form a prefix [0, reach]", so
  one integer is the whole state. Ocean view (alg83): "a building sees the ocean exactly when it
  is taller than the maximum to its right".
* **An exchange argument.** Take an optimal solution that differs from the greedy one at the first
  choice; show you can swap in the greedy choice without making it worse.
* **Dominance.** Keeping only the maximum is safe when a larger value can do everything a smaller
  one can (a larger reach contains a smaller reach).

**Refute it** with a small counterexample: coin change with coins [1, 3, 4] and amount 6 (greedy
uses 4 + 1 + 1, the optimum is 3 + 3), so that one needs DP (alg69). A good habit, used by every test
in this gym: compare your fast solution with a brute force on many small random inputs.

Greedy and DP overlap. Kadane (alg76) is a DP whose state, "best sum ending here", fits in one
variable, and it reads as the greedy rule "drop a negative running prefix".

Template: the running-summary scan.

```python
best = cur = nums[0]                  # initialise from the data, not from 0, when values can be negative
for x in nums[1:]:
    cur = max(x, cur + x)             # update the summary of "everything up to here"
    best = max(best, cur)             # and the answer
```

Related: a **monotonic stack** keeps a whole ordered summary instead of one number (next greater
element, the left-to-right ocean view variant in alg83's notes). Group 04 covers stacks.

## Trie (prefix tree)

**Recognise it**: many strings, and questions about **prefixes** (autocomplete, "does any word start
with ...", longest match, many words searched on one grid).

Each node represents a prefix. It holds its children (one per next character) and a flag saying
whether the prefix is itself a stored word. The flag is the easy thing to forget: after inserting
"apple", the prefix "app" is on a path but is not a word.

```python
class Node:
    __slots__ = ("children", "is_word")
    def __init__(self):
        self.children: dict[str, "Node"] = {}
        self.is_word = False

def walk(root, s):                    # the node for prefix s, or None
    node = root
    for ch in s:
        node = node.children.get(ch)
        if node is None:
            return None
    return node
```

Every operation is O(L) for a string of length L, independent of how many words are stored.
Compact variant for interviews: nested dicts with a sentinel key, `node = node.setdefault(ch, {})`
and `node["$"] = True` at the end of a word.

Where tries show up in ML work: longest-match subword tokenisers, and constrained decoding (only the
children of the current trie node are allowed next tokens; mask the other logits).

## Matrix manipulation

**Recognise it**: rotate, transpose, traverse in spiral or diagonal order, set rows or columns in
place. There is no clever algorithm; the skill is index bookkeeping without off-by-one errors.

* **Derive the mapping first.** Rotating an n x n matrix clockwise sends (r, c) to (c, n - 1 - r).
  Write it down, check one corner, then decompose it into easy in-place steps (transpose, then
  reverse each row).
* **Shrinking boundaries** for layer-by-layer traversal: `top, bottom, left, right`, inclusive; move
  a boundary inwards after each side; guard the return passes when a single row or column remains
  (alg80).
* **Direction vectors** for walking: `DIRS = [(0, 1), (1, 0), (0, -1), (-1, 0)]`; turn with
  `d = (d + 1) % 4`.
* **In place** means O(1) extra memory. `matrix = new` only rebinds a local name, and
  `matrix[:] = new` still allocates a full copy. Swap elements instead.

Common bugs: `[[0] * n] * m` (one row object repeated), non-square inputs, empty inputs (`[]`,
`[[]]`), and forgetting that Python silently accepts negative indices (`grid[-1]` is the last row,
not an error).

## Bit manipulation

**Recognise it**: "every element appears twice except one", powers of two, subsets of a small set,
counting set bits, "O(1) extra space" on integer data.

| Expression | Meaning |
|---|---|
| `x & 1` | lowest bit (is x odd?) |
| `x >> 1` | x // 2, drops the lowest bit |
| `x << k` | x * 2^k; `1 << k` is the mask for bit k |
| `(x >> k) & 1` | bit k of x |
| `x & (x - 1)` | x with its lowest set bit cleared (x is a power of two iff this is 0, for x > 0) |
| `x & -x` | only the lowest set bit |
| `a ^ a == 0`, `a ^ 0 == a` | XOR cancels pairs, in any order |
| `x.bit_count()`, `x.bit_length()` | popcount, number of bits (Python 3.10+) |

Python ints are unbounded and behave like two's complement with infinitely many sign bits: XOR
tricks work for negative numbers, but "count the bits of -1" is infinite unless you mask to a
fixed width (`x & 0xFFFFFFFF`).

Subsets as integers: `for mask in range(1 << n)` enumerates all subsets of n items, and
`(mask >> i) & 1` says whether item i is in. Bitsets also make subset-sum DP fast (alg75's notes).

## Sparse vectors

Store only what is non-zero: a dict `{index: value}`, or two parallel sorted lists (indices, values).
A dot product then only visits indices that are non-zero in **both** vectors:

* hash map: loop over the smaller dict, look up in the larger: O(min(nnz_a, nnz_b));
* sorted lists: two-pointer merge O(nnz_a + nnz_b), or binary search from the much sparser side,
  O(k log K).

This is the representation behind bag-of-words and TF-IDF features, sparse retrieval (inverted
indices) and the CSR format of `scipy.sparse` and `torch.sparse`.

## How to talk these through

* Greedy: state the rule, then **why it is safe** (invariant, exchange argument or dominance), then
  test it against a counterexample you tried to build.
* Trie: describe the node first (children + end flag), then each method as a walk.
* Matrix: write the index mapping on the whiteboard and check a corner before coding; name your
  boundaries and say whether they are inclusive.
* Bits: name the identity you rely on (`x ^ x = 0`, `i >> 1 < i`) and say what happens for 0 and
  for negative numbers.

## Exercises, easiest first

| Id | Exercise | What it adds |
|---|---|---|
| alg81 | Single Number and Counting Bits | XOR cancellation; a DP on `i >> 1` |
| alg93 | Reverse Bits and Add Without Plus | shifts and masks; carries with AND; 32-bit wrap-around in Python |
| alg76 | Maximum Subarray (Kadane) | best-ending-here scan; all-negative edge case |
| alg83 | Buildings With an Ocean View | right-to-left running max; monotonic stack variant |
| alg77 | Jump Game | greedy with an invariant; why it beats the O(n^2) DP |
| alg79 | Rotate an Image In Place | index algebra; transpose + reverse; true in-place |
| alg80 | Spiral Matrix | shrinking boundaries; single row / column guards |
| alg92 | Set Matrix Zeroes | marker storage in the first row and column; O(1) extra space |
| alg82 | Dot Product of Sparse Vectors | class design; hash map vs sorted merge vs binary search |
| alg78 | Implement a Trie | node design; prefix vs word; O(L) operations |
