// lpy14 · Pack the Marks of a Class
//
// A mark may need more than 32 bits, so all the numbers are `i64`. A student is a tuple (homework, tests).

pub fn pack_marks(students: &[(Vec<i64>, Vec<i64>)]) -> Vec<i64> {
    // >>> SOLUTION
    let mut flat = Vec::new();
    for (homework, tests) in students {
        for marks in [homework, tests] {
            // two lists per student, so two counts
            flat.push(marks.len() as i64);
            flat.extend_from_slice(marks); // copied as they are: nobody inspects them
        }
    }
    flat
    // <<< SOLUTION
}

pub fn unpack_marks(flat: &[i64]) -> Vec<(Vec<i64>, Vec<i64>)> {
    // >>> SOLUTION
    let mut students = Vec::new();
    let mut i = 0; // at the start of every round: the count of a homework list
    while i < flat.len() {
        let middle = i + 1 + flat[i] as usize; // where the count of the test list stands
        let end = middle + 1 + flat[middle] as usize; // where the next student begins
        students.push((flat[i + 1..middle].to_vec(), flat[middle + 1..end].to_vec()));
        i = end;
    }
    students
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: O(n) time and space in both directions. `i` only moves forwards.
// * extend_from_slice appends a whole slice. extend does the same for any iterator.
// * flat[a..b] is a view and to_vec copies it. flat = &flat[end..] would also be fine here: cutting off the front of a
//   slice only moves its start, O(1). The same line on a Python list copies the rest, O(n) every time.
// * `as usize` turns a negative count into a huge number, and the slice then panics. usize::try_from(n) returns a
//   Result instead: use it when the numbers come from outside.
// * An iterator does the reading as well: let mut it = flat.iter().copied(); then it.next() gives the count and
//   it.by_ref().take(n).collect() the marks.
// <<< HIDE
