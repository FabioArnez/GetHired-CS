## In Rust

The heap is `BinaryHeap`, and it turns the rule of `heapq` round: the **largest** item is on top. For the smallest on
top, wrap every item in `Reverse`. It holds one value and compares the other way round.

```rust run like=predict3
use std::cmp::Reverse;
use std::collections::BinaryHeap;

fn main() {
    let mut heap = BinaryHeap::new();
    for job in [(2, "send"), (1, "write"), (2, "plan"), (1, "call")] {
        heap.push(Reverse(job)); // the smallest pair is on top
    }
    let mut order = Vec::new();
    while let Some(Reverse((_, name))) = heap.pop() {
        order.push(name); // the pattern takes the wrapper and the pair apart
    }
    println!("{order:?}");
}
```

| Python | Rust | cost |
|---|---|---|
| `heapq.heapify(items)` | `BinaryHeap::from(v)`, which takes the vector over | O(n) |
| `heapq.heappush(heap, x)` | `heap.push(x)` | O(log n) |
| `heap[0]` | `heap.peek()`, an `Option` | O(1) |
| `heapq.heappop(heap)` | `heap.pop()`, an `Option` | O(log n) |

Three things to know:

- For the largest first, push the plain values. Do not negate them as in Python: with a `usize` that is not possible at
  all.
- The items need a total order, the trait `Ord`. `f64` does not have it, because of NaN. Use whole numbers, or a small
  struct whose `cmp` calls `total_cmp`.
- `heap.iter()` visits the items in no useful order. `into_sorted_vec()` gives them in ascending order, O(n log n). You
  cannot change an item in the middle: when a priority changes, push the item again and skip the old copy when it comes
  out.
