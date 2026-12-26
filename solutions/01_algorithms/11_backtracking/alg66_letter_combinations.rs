// alg66 · Letter Combinations of a Phone Number
//
// `KEYPAD` is an array here instead of a dict: `KEYPAD[4]` holds the letters of digit 4. The places 0 and 1 are empty.

const KEYPAD: [&str; 10] = ["", "", "abc", "def", "ghi", "jkl", "mno", "pqrs", "tuv", "wxyz"];

pub fn letter_combinations(digits: &str) -> Vec<String> {
    // >>> SOLUTION
    fn backtrack(digits: &[u8], path: &mut String, out: &mut Vec<String>) {
        let Some((&d, rest)) = digits.split_first() else {
            out.push(path.clone()); // no digit left: the path is complete
            return;
        };
        for letter in KEYPAD[usize::from(d - b'0')].chars() {
            path.push(letter); // choose
            backtrack(rest, path, out); // explore
            path.pop(); // un-choose
        }
    }
    let mut out = Vec::new();
    if !digits.is_empty() {
        backtrack(digits.as_bytes(), &mut String::new(), &mut out); // no digits, no combinations: not one empty string
    }
    out
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n * 4^n) time and output, O(n) extra space.
// * A &str has no index by position, because characters differ in length. Digits are ASCII, so as_bytes is safe and
//   gives a slice that split_first can take apart.
// * String::push and String::pop work at the end of the string, so the String itself is the path.
// * d - b'0' is a u8, and an index must be usize: usize::from converts without any risk of losing bits.
// * To hand out one result at a time instead of a Vec, write a struct that keeps its own stack and implement Iterator
//   for it.
// <<< HIDE
