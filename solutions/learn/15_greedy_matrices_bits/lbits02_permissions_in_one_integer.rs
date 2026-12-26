// lbits02 · Permissions in One Integer
//
// `perms` is a `u64` here: 64 switches. So 0 <= k <= 63, and there are at most 64 names. The operator that turns every
// bit around is written `!` in Rust, not `~`.

pub fn grant(perms: u64, k: u32) -> u64 {
    // >>> SOLUTION
    perms | (1 << k) // set: on, whatever it was
    // <<< SOLUTION
}

pub fn revoke(perms: u64, k: u32) -> u64 {
    // >>> SOLUTION
    perms & !(1 << k) // clear: !mask is on everywhere except at k
    // <<< SOLUTION
}

pub fn allowed(perms: u64, k: u32) -> bool {
    // >>> SOLUTION
    perms & (1 << k) != 0 // test: keep only switch k and see whether anything is left
    // <<< SOLUTION
}

pub fn names_of(perms: u64, names: &[String]) -> Vec<String> {
    // >>> SOLUTION
    let mut held = vec![];
    for (k, name) in names.iter().enumerate() {
        if (perms >> k) & 1 == 1 {
            held.push(name.clone()); // the other way to test: bring switch k to position 0
        }
    }
    held
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(1) for the first three functions, O(number of names) for the fourth.
// * The 1 in 1 << k takes its type from perms, so the mask has 64 bits. On a line of its own, let mask = 1 << k;
//   would be an i32 unless something later says otherwise. 1u64 << k is always clear.
// * A shift by 64 or more panics in a debug build. In a release build only the lowest 6 bits of k count, so 1u64 <<
//   64 is 1. checked_shl returns None instead.
// * & binds tighter than != in Rust, so allowed needs no brackets around perms & (..). In C and C++ it does.
// * name.clone() copies the text. Returning Vec<&String> would be cheaper, but then the answer would borrow from
//   names.
// <<< HIDE
