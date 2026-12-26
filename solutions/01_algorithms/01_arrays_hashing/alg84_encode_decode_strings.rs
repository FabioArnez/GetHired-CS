// alg84 · Encode and Decode a List of Strings
//
// `len()` of a string counts bytes, and slices `&s[a..b]` are cut at byte positions: use the same unit in both functions.

pub fn encode(strs: &[String]) -> String {
    // >>> SOLUTION
    // The length says where the payload ends, so its content does not matter.
    strs.iter().map(|s| format!("{}#{s}", s.len())).collect()
    // <<< SOLUTION
}

pub fn decode(s: &str) -> Vec<String> {
    // >>> SOLUTION
    let mut out = Vec::new();
    let mut rest = s;
    while let Some((len, tail)) = rest.split_once('#') {
        let len: usize = len.parse().unwrap(); // the first '#' ends the length: digits contain none
        let (payload, next) = tail.split_at(len);
        out.push(payload.to_string());
        rest = next;
    }
    out
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(total length) for both.
// * rest is a &str: moving it forward changes a pointer and a length, nothing is copied. The Python habit of cutting
//   the front off a string costs O(n) each time; here it is free.
// * Slicing in the middle of a character panics. Byte lengths taken from whole strings always fall on borders.
// * An iterator of Strings can be collected into one String. In a loop, push_str or write! appends in place.
// <<< HIDE
