// ldp04 · Plank Mixes for a Path
//
// The counts need more than 32 bits, so they are `u64`. The tests stay below 2^63.

pub fn count_mixes(lengths: &[usize], n: usize) -> u64 {
    // >>> SOLUTION
    let mut ways = vec![0; n + 1]; // ways[c]: mixes of the plank lengths handled so far that cover exactly c
    ways[0] = 1; // the empty path: one mix, no planks
    // Plank lengths outside: a mix is built one length after the other.
    for &plank in lengths {
        for c in plank..=n {
            ways[c] += ways[c - plank]; // upwards: ways[c - plank] may already contain this length
        }
    }
    ways[n]
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(len(lengths) * n) time, O(n) space.
// * The type of the cells comes from the return type: ways[n] must be a u64, so vec![0; n + 1] is a Vec<u64>. Without
//   such a hint, a whole number is an i32.
// * The range plank..=n is empty when the plank is longer than the path. It needs no test, and c - plank is never
//   below 0.
// * Lengths and positions are usize, counts are u64. Keep the two apart, then no conversion is needed anywhere.
// * Even 64 bits have a limit: with 30 plank lengths and n = 5000 the count can have more than 40 digits. In a debug
//   build the addition panics then.
// <<< HIDE
