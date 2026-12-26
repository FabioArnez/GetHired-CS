// alg09 · Valid Palindrome with One Deletion
//
// The tests use ASCII only, so you may work on the bytes of `s`: one byte is one character.

pub fn almost_palindrome(s: &str) -> bool {
    // >>> SOLUTION
    let is_pal = |part: &[u8]| part.iter().eq(part.iter().rev());

    let mut rest = s.as_bytes(); // everything outside rest already matches its mirror
    while let [first, middle @ .., last] = rest {
        if first != last {
            // One of the two must go. We branch only once, so the total stays O(n).
            return is_pal(&rest[1..]) || is_pal(&rest[..rest.len() - 1]);
        }
        rest = middle;
    }
    true // fewer than two characters left
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time, O(1) extra space.
// * A slice is a pointer and a length: &rest[1..] copies nothing.
// * The pattern [first, middle @ .., last] matches slices with at least two elements, so there is no index that could
//   go wrong. With two indices, `hi = s.len() - 1` panics for the empty string (or
//   wraps around in a release build).
// * eq compares two iterators element by element and stops at the first difference.
// * s[i] does not compile for a &str. For text outside ASCII, chars() can be read from both ends (next, next_back).
// <<< HIDE
