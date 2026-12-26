## In Rust

The second technique, the next of many, with a `BinaryHeap`. `Reverse` puts the earliest minute on top:

```rust run like=run2
use std::cmp::Reverse;
use std::collections::BinaryHeap;

fn next_departures(timetables: &[Vec<i32>], n: usize) -> Vec<(i32, usize)> {
    let mut heap = BinaryHeap::new(); // (minute, line, position)
    for (line, times) in timetables.iter().enumerate() {
        if let Some(&minute) = times.first() {
            heap.push(Reverse((minute, line, 0))); // 1. the front of every source
        }
    }
    let mut out = Vec::new();
    while out.len() < n {
        let Some(Reverse((minute, line, pos))) = heap.pop() else { break }; // 2. the smallest front
        out.push((minute, line));
        if let Some(&following) = timetables[line].get(pos + 1) {
            heap.push(Reverse((following, line, pos + 1))); // 3. the next item of the same source
        }
    }
    out
}

fn main() {
    let timetables = [vec![4, 9, 15], vec![2, 11], vec![6, 7, 8]];
    println!("{:?}", next_departures(&timetables, 5));
}
```

The step "the worst leaves, x takes its place" of the first technique is a change through `peek_mut`:

```rust
use std::cmp::Reverse;
use std::collections::BinaryHeap;

fn challenge(heap: &mut BinaryHeap<Reverse<i32>>, x: i32) {
    if let Some(mut worst) = heap.peek_mut() {
        if x > worst.0 {
            worst.0 = x; // the heap sifts the new item down when `worst` goes out of scope
        }
    }
}
```

Four things to know:

- For the k **best** (largest) you need the worst of them on top, so wrap the items in `Reverse`. For the k
  **smallest** the plain max-heap is the right one.
- `Reverse` around the whole tuple turns every part round. For a mixed order, wrap single parts:
  `(points, Reverse(name))` has the most points on top and, among equal points, the first name.
- Every part of the entry must implement `Ord`, also a part that never decides. Put an index into the entry and leave
  the data in a `Vec`.
- Without a stream, `select_nth_unstable(k)` on a mutable slice splits off the k smallest in O(n).
