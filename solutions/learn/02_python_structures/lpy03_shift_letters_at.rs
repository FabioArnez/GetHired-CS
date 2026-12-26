// lpy03 · Shift the Letters at Given Positions
//
// The text holds only a to z, so one letter is one byte: a `u8`, and b'a' is the byte of the letter a.
// `%` keeps the sign of the left side: -1 % 26 is -1 here, and not 25 as in Python.

pub fn shift_at(text: &str, moves: &[(usize, i32)]) -> String {
    let mut letters: Vec<u8> = text.bytes().collect(); // 1. a vector of bytes: its slots can be changed by index
    for &(position, shift) in moves {
        // 2. every move is a tuple, unpacked into two names
        // 3. replace the letter at `position`: letter -> number 0..25, add `shift`, wrap round (the result must not
        //    be negative), number -> letter.
        // >>> SOLUTION
        let number = i32::from(letters[position] - b'a') + shift;
        letters[position] = b'a' + number.rem_euclid(26) as u8;
        // <<< SOLUTION
    }
    // 4. build the string once, from the bytes.
    // >>> SOLUTION
    String::from_utf8(letters).unwrap() // the bytes are all a to z, so this cannot fail
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n + m) time, O(n) extra space for the bytes.
// * rem_euclid(26) always gives 0 to 25, for negative numbers too. With % you would have to add 26 first.
// * The sum is an i32 on purpose. A u8 holds 0 to 255 only, so a negative shift would not fit.
// * letters[i] = c does not compile for a String: it is UTF-8, and another character may need another number of bytes.
//   Hence the way over Vec<u8>, or over Vec<char> when the text is not plain ASCII.
// * String::from_utf8 checks the bytes, O(n), and takes over their memory. Nothing is copied.
// <<< HIDE
