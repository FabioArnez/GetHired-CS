// lback03 · Dice That Add Up

pub fn dice_rolls(k: i32, total: i32) -> Vec<Vec<i32>> {
    let mut result: Vec<Vec<i32>> = vec![];
    extend(k, total, &mut vec![], &mut result);
    result
}

/// `rolls` dice are still to be rolled, and they must add up to `left`. `path` holds the faces rolled so far.
fn extend(rolls: i32, left: i32, path: &mut Vec<i32>, result: &mut Vec<Vec<i32>>) {
    if rolls == 0 {
        if left == 0 {
            result.push(path.clone());
        }
        return;
    }
    let rest = rolls - 1; // the dice still to roll after this one
    // the faces in rising order
    for face in 1..=6 {
        // 1. Check, too small: `face` is so small that the other `rest` dice cannot make up what is
        //    missing. Go on to the next face.
        // >>> SOLUTION
        if left - face > 6 * rest {
            continue;
        }
        // <<< SOLUTION
        // 1. Check, too large: `face` leaves less than the other `rest` dice show at the least.
        //    Decide: go on to the next face, or leave the loop?
        // >>> SOLUTION
        if left - face < rest {
            break;
        }
        // <<< SOLUTION
        path.push(face); // 2. choose
        extend(rest, left - face, path, result); // 3. explore
        path.pop(); // 4. undo
    }
}

// >>> HIDE
// Notes
// -----
// Complexity: at most (number of results) * (k + 1) calls, because every call can be completed.
// * The numbers are i32 and not usize. left - face can be negative, and with usize the subtraction would panic before
//   the check sees it.
// * The other way with usize is to turn the check round: `left < face + rest`. Only additions, so nothing goes below
//   0.
// * Both checks together say that left - face lies in rest..=6 * rest. `(rest..=6 * rest).contains(&(left - face))`
//   tests that in one line, but then the loop cannot stop early.
// <<< HIDE
