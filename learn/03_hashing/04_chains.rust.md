## In Rust

The three steps are the same. The links are a `BTreeMap` here, which walks its keys in sorted order: the order of a
`HashMap` changes from run to run. With a `HashMap` the code does not change and each step is O(1) on average.

```rust run like=trace1
use std::collections::{BTreeMap, HashSet};

fn teams<'a>(next_runner: &BTreeMap<&'a str, &'a str>) -> Vec<Vec<&'a str>> {
    // 1. collect the successors
    let has_previous: HashSet<&str> = next_runner.values().copied().collect();
    let mut result = Vec::new();
    for &first in next_runner.keys() {
        if has_previous.contains(first) {
            continue;                                      // 2. skip what is not a start
        }
        let mut team = vec![first];
        let mut runner = first;
        while let Some(&next) = next_runner.get(runner) {  // 3. walk from the start to the end
            runner = next;
            team.push(runner);
        }
        result.push(team);
    }
    result
}

fn main() {
    let links = BTreeMap::from([("jo", "pat"), ("al", "jo"), ("ed", "li"), ("pat", "su")]);
    println!("{:?}", teams(&links));
}
```

Three things to know:

- `while let Some(&next) = map.get(runner)` asks whether there is a next item and fetches it, with one lookup.
- The variable that walks can be a reference. `runner = next` then copies an address, not the text. In a map with `String`
  keys, `let mut runner = first;` is a `&String` that points into the map, and nothing has to be cloned.
- `next_runner.values().any(|&r| r == first)` is a scan of O(n) for each question. No map finds a value quickly, which is
  why the successors go into a set.
