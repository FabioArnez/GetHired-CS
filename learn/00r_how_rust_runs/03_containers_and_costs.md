+++
id = "rust3"
title = "Containers and what they cost"
minutes = 45
tier = "core"
requires = ["rust1", "rust2"]
leads_to = ["alg02", "alg04", "alg19"]
summary = "Choose between Vec, HashMap, BTreeMap, VecDeque and BinaryHeap, and know the cost of each operation."
+++

**After this lesson you can** pick the container that makes an operation cheap, count and group with `entry`, and sort by
any key.

## Start with a guess

::: predict
What does this program print?

```rust
use std::collections::HashMap;

fn main() {
    let mut count: HashMap<char, i32> = HashMap::new();
    for c in "noon".chars() {
        *count.entry(c).or_insert(0) += 1;
    }
    println!("{:?} {:?} {}", count.get(&'n'), count.get(&'x'), count.len());
}
```

`entry(c).or_insert(0)` finds the entry of `c`, creates it with 0 if it is missing, and lends it to you with `&mut`. The
`*` reaches the number itself. `get` only looks: it returns an `Option` and inserts nothing.
:::

## The table to know

The costs use the usual names. O(1): the same few steps whatever the size n. O(log n): about 20 steps for a million
elements. O(n): a step per element. The next module explains them from the start.

| container | what it is | cheap | expensive |
|---|---|---|---|
| `Vec` | elements in one block | `v[i]`, `push`, `pop`, `last`: O(1) | `insert(0, x)`, `remove(0)`, `contains`: O(n) |
| `String` | a `Vec` of bytes | `push`, `push_str` | `clone`, `insert(0, c)`, `chars().nth(i)`: O(n) |
| `VecDeque` | a block with two open ends | also `push_front`, `pop_front`: O(1) | `insert` in the middle: O(n) |
| `HashMap`, `HashSet` | hash tables | `contains`, `get`, `entry`, `insert`, `remove`: O(1) on average | anything about order |
| `BTreeMap`, `BTreeSet` | sorted trees | all of these: O(log n), and they keep the keys sorted | |
| `BinaryHeap` | a heap | `peek`: O(1); `push`, `pop`: O(log n) | looking at anything but the largest |

`Vec` is also the stack (`push`, `pop`), and `VecDeque` is the queue (`push_back`, `pop_front`). All but `Vec` and `String`
need a line such as `use std::collections::HashMap;`.

::: quiz
A queue is kept in a `Vec`: new items go in with `push`, and the oldest comes out with `remove(0)`. What does it cost to
take out all n items?

- [ ] O(n), one step per item :: `remove(0)` leaves a gap at the front. What happens to the other elements?
- [x] O(n²), because every `remove(0)` moves all the elements behind it :: Right. A `VecDeque` with `pop_front` needs O(1) per item.
- [ ] O(log n) per item, the vector is searched by halving :: Nothing is searched here, the position is known. The work comes after the element is taken out.
- [ ] It does not compile, a `Vec` can only `pop` at the end :: `remove(0)` exists. That is what makes this mistake easy.
:::

## Counting and grouping

```rust run
use std::collections::HashMap;

fn main() {
    let words = ["red", "blue", "red", "green", "blue", "red"];
    let mut count: HashMap<&str, i32> = HashMap::new();
    for w in words {
        *count.entry(w).or_insert(0) += 1;
    }

    // Most frequent first; the same count in alphabetical order.
    let mut ranking: Vec<(&str, i32)> = count.into_iter().collect();
    ranking.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(b.0)));
    for (word, n) in ranking {
        println!("{word} {n}");
    }
}
```

For groups, `or_default()` starts with an empty vector: `groups.entry(key).or_default().push(x)`. A `HashMap` gives its
entries in an order that changes from run to run. Sort them, or use a `BTreeMap`.

## Sorting

`v.sort()` takes O(n log n), and equal elements keep their order. The other forms:

| you want | write |
|---|---|
| from large to small | `v.sort_by(\|a, b\| b.cmp(a))` or `v.sort(); v.reverse();` |
| by a key | `v.sort_by_key(\|x\| x.len())` |
| by a key, large to small | `v.sort_by_key(\|x\| std::cmp::Reverse(x.len()))` |
| by two criteria | `v.sort_by(\|a, b\| a.0.cmp(&b.0).then(b.1.cmp(&a.1)))` |
| numbers of type `f64` | `v.sort_by(\|a, b\| a.total_cmp(b))` |

::: quiz
`people` is a `Vec<(String, i32)>` of names and ages. Which line sorts from old to young, and people of the same age by
name?

- [ ] `people.sort();` :: A tuple is compared from its first field on. Which field is that?
- [ ] `people.sort_by(|a, b| a.1.cmp(&b.1).then(a.0.cmp(&b.0)));` :: Who comes first here, the younger or the older one?
- [x] `people.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));` :: Yes. `b` before `a` turns the order of the ages around; the names stay in alphabetical order.
- [ ] `people.sort_by(|a, b| b.cmp(a));` :: This turns everything around, and it compares the names first.
:::

On a sorted slice, `v.partition_point(|&x| x < t)` gives the index of the first element that is not less than `t`, in
O(log n) steps. `v.binary_search(&t)` returns `Ok(index)`, or `Err(index)` with the place where `t` would have to go.

## Heaps

::: predict
What does this program print?

```rust
use std::cmp::Reverse;
use std::collections::BinaryHeap;

fn main() {
    let mut a = BinaryHeap::from([5, 1, 8]);
    let mut b: BinaryHeap<Reverse<i32>> = [5, 1, 8].into_iter().map(Reverse).collect();
    println!("{:?} {:?}", a.pop(), b.pop());
}
```

A `BinaryHeap` gives the **largest** element first. `Reverse` turns the comparison around, so the smallest comes first, still
wrapped: take it out with `if let Some(Reverse(x)) = b.pop()`. Python's `heapq` always has the smallest first.
:::

`f64` cannot go into a heap or be a key of a map, because it has no complete order (NaN). Use integers where you can.

## Iterators

A chain such as `nums.iter().filter(|&&x| x > 0).map(|x| x * 2).collect()` does nothing until its last part asks for
values: `collect`, `sum`, `count`, `max`, `any`, or a `for` loop. `collect` builds what the type asks for, so name it:
`let out: Vec<i32> = ...`. A chain costs the same as the loop that you would write by hand.

## Your turn

::: exercise lrust05 complete
Group words by their length. One line does it with `entry`.
:::

::: exercise lrust06 write
Sort by two criteria that go in opposite directions.
:::

::: explain
When would you take a `BTreeMap` instead of a `HashMap`, although its operations cost O(log n) instead of O(1)?
---
When the order of the keys matters: to walk through them sorted, to find the smallest or the largest, or to ask for all
keys in a range (`range(a..b)`). Its output is also the same on every run, while the order of a `HashMap` changes.
:::
