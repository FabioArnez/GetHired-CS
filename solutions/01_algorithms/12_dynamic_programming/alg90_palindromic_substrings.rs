// alg90 · Palindromic Substrings: Count and Longest
//
// The tests use ASCII text only, so you may compare bytes (`s.as_bytes()`).

// >>> HIDE
/// How many palindromes have their centre at lo, hi: the same index for odd lengths, neighbours for even ones.
fn rings(s: &[u8], lo: usize, hi: usize) -> usize {
    let leftwards = s[..=lo].iter().rev();
    leftwards.zip(&s[hi..]).take_while(|(a, b)| a == b).count()
}

// <<< HIDE
pub fn count_palindromes(s: &str) -> usize {
    // >>> SOLUTION
    let s = s.as_bytes();
    (0..s.len()).map(|i| rings(s, i, i) + rings(s, i, i + 1)).sum()
    // <<< SOLUTION
}

pub fn longest_palindrome(s: &str) -> String {
    // >>> SOLUTION
    let bytes = s.as_bytes();
    let (mut start, mut longest) = (0, 0);
    for i in 0..bytes.len() {
        let (odd, even) = (rings(bytes, i, i), rings(bytes, i, i + 1));
        let length = (2 * odd - 1).max(2 * even); // odd is at least 1: a single character is a palindrome
        if length > longest {
            longest = length; // strictly longer: on a tie the earlier one stays
            start = i - (length - 1) / 2;
        }
    }
    s[start..start + longest].to_string()
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n^2) time, O(1) extra space.
// * With indices, lo would have to go below 0, which a usize cannot. Zipping the reversed left part with the right part
//   ends at both borders by itself.
// * &s[n..] is the empty slice, so the last character needs no special case for its even centre.
// * For text outside ASCII, bytes are wrong: comparing them can cut a character in two. Collect into a Vec<char> first
//   (O(n) memory).
// * The function returns a new String. fn longest_palindrome(s: &str) -> &str would give a view into s without a copy:
//   the lifetime of the result is that of s.
// <<< HIDE
