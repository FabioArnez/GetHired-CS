// alg82 · Dot Product of Sparse Vectors
//
// The tests read the stored entries through `nz()`, which returns the map index -> value.
#include "gym.hpp"

class SparseVector {
public:
    SparseVector(const vector<int>& nums) {
        // >>> SOLUTION
        for (int i = 0; i < ssize(nums); ++i)
            if (nums[i] != 0) entries[i] = nums[i];
        // === STUB
        // // TODO: store only the non-zero entries
        // throw NotImplemented();
        // <<< SOLUTION
    }

    const unordered_map<int, int>& nz() const { return entries; }

    long long dot(const SparseVector& other) const {
        // >>> SOLUTION
        // Go over the sparser vector, look up in the denser one.
        if (entries.size() > other.entries.size()) return other.dot(*this);
        long long total = 0;
        for (auto [i, x] : entries)
            if (auto it = other.entries.find(i); it != other.entries.end()) total += 1LL * x * it->second;
        return total;
        // <<< SOLUTION
    }

private:
    unordered_map<int, int> entries;  // index -> value
};

// >>> HIDE
// Notes
// -----
// Complexity: O(n) to build, O(min(nnz)) per product on average, O(nnz) memory.
// * The private members of `other` are visible: access is per class, not per object.
// * other.entries[i] would not compile: operator[] may insert, so it does not exist for a const map. find does.
// * For real vectors, sorted arrays of (index, value) and two pointers are faster than hashing: they go through memory
//   in order. With very different sizes, search the longer one with lower_bound.
// * 1LL * x * y computes in 64 bits from the start; long long total = x * y would overflow first and widen later.
// <<< HIDE
