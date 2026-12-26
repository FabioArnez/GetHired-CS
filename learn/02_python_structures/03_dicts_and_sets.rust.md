## In Rust

There are two of each. `HashMap` and `HashSet` are hash tables, like `dict` and `set`: O(1) on average. `BTreeMap` and
`BTreeSet` are search trees: O(log n), and always in order of the keys. The operations on two sets exist for both kinds.
With a `BTreeSet` the results come out sorted:

```rust run like=predict4
use std::collections::BTreeSet;

fn main() {
    let (a, b) = (BTreeSet::from([1, 2, 3, 4]), BTreeSet::from([3, 4, 5]));
    let either: Vec<_> = a.union(&b).collect();
    let both: Vec<_> = a.intersection(&b).collect();
    let only_a: Vec<_> = a.difference(&b).collect();
    println!("{either:?} {both:?} {only_a:?}");

    let mut distinct: BTreeSet<i32> = [5, 3, 5, 1, 3].into_iter().collect();
    distinct.insert(1); // already there: returns false
    distinct.remove(&9); // not there: returns false
    println!("{} {:?}", distinct.len(), distinct.iter().collect::<Vec<_>>());
}
```

| Python | Rust |
|---|---|
| `key in d` | `d.contains_key(&key)`; for a set `s.contains(&key)` |
| `d[key] = v` | `d.insert(key, v)`, which returns the old value as an `Option` |
| `d[key]`, `KeyError` if missing | `d[&key]`, panics if missing |
| `d.get(key, 0)` | `d.get(&key).copied().unwrap_or(0)` |
| `del d[key]` | `d.remove(&key)`, which returns the value as an `Option` |

Three things to know:

- `d[&key] = v` does not compile: the index can only read. To change a value in place use
  `*d.entry(key).or_insert(0) += 1`.
- A `dict` remembers the order in which the keys came. A `HashMap` does not, and its order changes from one run to the
  next. Sort the keys, or use a `BTreeMap`, when the order is part of the answer.
- Tuples, strings and also a `Vec` can be keys, because the map owns its keys and nobody can change them. `f64` cannot:
  NaN is not equal to itself, so `f64` has no `Eq` and no `Hash`.
