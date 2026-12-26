// alg82 · Dot Product of Sparse Vectors
//
// The tests read the stored entries through `nz()`, which returns the map index -> value.
use std::collections::HashMap;

pub struct SparseVector {
    entries: HashMap<usize, i32>, // index -> value
}

impl SparseVector {
    pub fn new(nums: &[i32]) -> Self {
        // >>> SOLUTION
        let entries = nums.iter().enumerate().filter(|&(_, &x)| x != 0).map(|(i, &x)| (i, x)).collect();
        SparseVector { entries }
        // === STUB
        // // TODO: store only the non-zero entries
        // todo!()
        // <<< SOLUTION
    }

    pub fn nz(&self) -> &HashMap<usize, i32> {
        &self.entries
    }

    pub fn dot(&self, other: &SparseVector) -> i64 {
        // >>> SOLUTION
        if self.entries.len() > other.entries.len() {
            return other.dot(self); // go over the sparser vector, look up in the denser one
        }
        self.entries
            .iter()
            .filter_map(|(i, &x)| other.entries.get(i).map(|&y| i64::from(x) * i64::from(y)))
            .sum()
        // <<< SOLUTION
    }
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) to build, O(min(nnz)) per product on average, O(nnz) memory.
// * filter_map keeps the Some values: "look it up, and multiply if it is there" in one step.
// * collect builds a HashMap from pairs, because the field's type asks for one.
// * i64::from(x) is a conversion that can never lose anything; `x as i64` would also compile when it can.
// * For real vectors, sorted Vec<(usize, i32)> and two pointers are faster than hashing.
// <<< HIDE
