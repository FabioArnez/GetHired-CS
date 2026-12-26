"""alg82 · Dot Product of Sparse Vectors  (medium · 20 min)

Pattern: hash map of non-zeros; iterate over the smaller side     Similar: LeetCode 1570
Why it matters: sparse representations are everywhere in ML: bag-of-words and TF-IDF
features, one-hot and hashed categorical features, sparse retrieval, sparse-autoencoder
activations. The interview asks for a class, then probes the trade-offs: hash map vs sorted
index lists, and what to do when one vector is far sparser than the other.

Problem
-------
Implement `SparseVector(nums)` for a list of integers `nums` that is mostly zeros:

  * The constructor stores ONLY the non-zero entries, {{in an attribute `nz`: a dict mapping :: in a map from}}
    index -> value (the tests read it). Store nothing whose size grows with len(nums).
  * dot(other) -> int returns the dot product with another SparseVector of the same length.
    It must cost O(min(nnz(self), nnz(other))) where nnz = number of non-zeros: when one
    vector is much sparser, the cost must depend on the sparser one only.

Examples
--------
    a = SparseVector([0, 2, 0, 0, 5])
    b = SparseVector([1, 3, 0, 0, 4])
    a.nz        ->  {1: 2, 4: 5}
    a.dot(b)    ->  26          2 * 3 + 5 * 4
    b.dot(a)    ->  26
    SparseVector([0, 0]).dot(SparseVector([5, 0]))  ->  0

Constraints
-----------
1 <= len(nums) <= 10^6, |nums[i]| <= 100.

Aim for
-------
O(n) construction, O(min(nnz_a, nnz_b)) per dot product, O(nnz) memory.
"""

from __future__ import annotations

# >>> HIDE
# gym: property SparseVector.nz
HINTS = [
    "{{Build the dict with a comprehension over enumerate(nums) :: Fill an unordered_map in a loop "
    "over the indices :: Collect the HashMap from nums.iter().enumerate()}}, keeping only x != 0.",
    "A dot product only gets contributions from indices that are non-zero in BOTH vectors. Loop over "
    "one {{dict :: map}} and look each index up in the other.",
    "Loop over the SMALLER {{dict (swap if needed) and use other.get(i, 0) (or `if i in other`) :: "
    "map (swap if needed) and use find, not [], which would add the key, :: map (swap if needed) and "
    "use other.get(&i)}} for the lookup: each lookup is O(1).",
]
# <<< HIDE


class SparseVector:
    def __init__(self, nums: list[int]) -> None:
        # >>> SOLUTION
        self.nz: dict[int, int] = {i: x for i, x in enumerate(nums) if x != 0}
        # === STUB
        # # TODO: store only the non-zero entries in self.nz, a dict {index: value}
        # raise NotImplementedError
        # <<< SOLUTION

    def dot(self, other: SparseVector) -> int:
        # >>> SOLUTION
        small, large = self.nz, other.nz
        if len(small) > len(large):
            small, large = large, small  # iterate over the sparser vector, look up in the denser
        total = 0
        for i, x in small.items():
            y = large.get(i)
            if y is not None:
                total += x * y
        return total
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: construction O(n); dot O(min(nnz_a, nnz_b)) expected (hash lookups); memory O(nnz).
#
# The alternative interviewers ask about: sorted (index, value) pairs.
#   * Two-pointer merge, like merging two sorted lists: advance the pointer with the smaller
#     index; multiply when indices match. O(nnz_a + nnz_b), no hashing, cache-friendly, and the
#     representation is exactly the CSR / COO format of scipy.sparse and torch.sparse.
#   * One vector MUCH sparser (k << K non-zeros)?  For each of its k indices, binary-search the
#     other's sorted index list: O(k log K), better than the O(k + K) merge when k log K < K.
#     (Galloping / exponential search improves this further when the matches are clustered.)
#   * Hash map (this solution): O(min(k, K)) lookups, but hashing costs memory (tens of bytes
#     per entry in a Python dict) and random access is cache-unfriendly for huge vectors.
#
# Common bugs:
#   * Storing the dense list "just in case": defeats the purpose (memory O(n)).
#   * Always iterating over self: O(nnz(self)) even when other is almost empty.
#   * Keeping explicit zeros in the dict (harmless for the dot product, but wastes memory and
#     breaks nnz counts).
#
# Follow-ups interviewers ask:
#   * Vectors too big for memory?  Stream both sorted index lists from disk and merge.
#   * Many queries against one fixed set of vectors (retrieval)?  An inverted index: for each
#     dimension, the list of (vector id, value). Score a sparse query by walking only the lists
#     of its non-zero dimensions. This is how BM25 / SPLADE-style sparse retrieval works.
#   * Sparse matrix times dense vector?  CSR: row pointers + column indices + values; one pass
#     over the non-zeros.
# Related: alg01 (hash-map lookups), alg81 (bit tricks for very compact sets).
# <<< HIDE
