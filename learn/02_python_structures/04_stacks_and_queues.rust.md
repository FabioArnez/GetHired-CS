## In Rust

A stack is a `Vec` with `push`, `last` and `pop`. A queue is a `VecDeque` with `push_back` and `pop_front`. Taking an
item returns an `Option`, so the check for an empty container is part of the type. Here is the help desk of the lesson:

```rust run like=trace2
use std::collections::VecDeque;

fn served_order<'a>(events: &[Option<&'a str>]) -> Vec<&'a str> {
    let mut waiting = VecDeque::new();
    let mut served = Vec::new();
    for event in events {
        match event {
            Some(who) => waiting.push_back(*who), // joins at the back
            None => {
                if let Some(who) = waiting.pop_front() {
                    served.push(who); // None from pop_front: nobody was waiting
                }
            }
        }
    }
    served
}

fn main() {
    let events = [Some("ed"), Some("jo"), None, Some("kim"), None, None, None];
    println!("{:?}", served_order(&events));
}
```

| Python | Rust | cost |
|---|---|---|
| `stack.append(x)`, `stack[-1]`, `stack.pop()` | `v.push(x)`, `v.last()`, `v.pop()` | O(1) |
| `queue.append(x)`, `queue[0]`, `queue.popleft()` | `d.push_back(x)`, `d.front()`, `d.pop_front()` | O(1) |
| `queue.appendleft(x)` | `d.push_front(x)` | O(1) |
| `queue[i]` | `d[i]` | O(1), in Python O(n) in the middle |

Three things to know:

- The loop "until it is empty" is `while let Some(x) = stack.pop() { ... }`. It checks and takes in one step, and inside
  the loop you may push again.
- `last()` and `front()` lend you the item. While you use that loan, you cannot push or pop. If the item is a number,
  copy it out: `if let Some(&top) = stack.last()`.
- `Vec::remove(0)` is the slow queue of the lesson: every other item moves one place. `swap_remove(0)` is O(1) but
  changes the order, so it is not a queue.
