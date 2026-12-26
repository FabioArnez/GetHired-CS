// alg06 · Product of Array Except Self
//
// In the tests, the product of any part of `nums` fits in an `i32`, and so does the product of all of them.

pub fn product_except_self(nums: &[i32]) -> Vec<i32> {
    // >>> SOLUTION
    let mut out = Vec::with_capacity(nums.len());
    let mut prefix = 1;
    for &x in nums {
        out.push(prefix); // product of everything before x
        prefix *= x;
    }
    let mut suffix = 1;
    for (o, &x) in out.iter_mut().zip(nums).rev() {
        *o *= suffix; // times product of everything after x
        suffix *= x;
    }
    out
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space besides the output.
// * Ask how large the products can get: 30^7 already exceeds an i32. Overflow panics in a debug build and wraps in a
//   release build; checked_mul returns an Option when you must notice it.
// * The last `prefix *= x` computes the product of all numbers, so it can overflow although every answer fits.
// * zip(..).rev() works because both slices know their length. It avoids indices, and with them the bounds checks and
//   the trap of counting a usize down below 0.
// * with_capacity allocates once; push then never has to move the elements.
// <<< HIDE
