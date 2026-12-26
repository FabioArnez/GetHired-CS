"""alg82 · Dot Product of Sparse Vectors  (medium · 20 min)

Pattern: hash map of non-zeros; iterate over the smaller side     Similar: LeetCode 1570
Why it matters: sparse representations are everywhere in ML: bag-of-words and TF-IDF
features, one-hot and hashed categorical features, sparse retrieval, sparse-autoencoder
activations. The interview asks for a class, then probes the trade-offs: hash map vs sorted
index lists, and what to do when one vector is far sparser than the other.

Problem
-------
Implement `SparseVector(nums)` for a list of integers `nums` that is mostly zeros:

  * The constructor stores ONLY the non-zero entries, in an attribute `nz`: a dict mapping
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


class SparseVector:
    def __init__(self, nums: list[int]) -> None:
        # TODO: store only the non-zero entries in self.nz, a dict {index: value}
        raise NotImplementedError

    def dot(self, other: SparseVector) -> int:
        # TODO: your code here
        raise NotImplementedError
