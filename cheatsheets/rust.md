# Rust cheat sheet

Rust 2024, standard library only, for data structures and algorithms. A comment `// -> value` shows what the line gives,
printed with `{:?}`. For the patterns themselves (when to use a window, a heap, a stack), see the Algorithms sheet: they
are the same in every language.

```rust
use std::cmp::Reverse;
use std::collections::{BTreeMap, BTreeSet, BinaryHeap, HashMap, HashSet, VecDeque};
```

## Which container

| Container | Cheap | Expensive |
|---|---|---|
| `Vec` | `v[i]`, `push`, `pop`, `last`: O(1) | `insert(0, x)`, `remove(0)`, `contains`: O(n) |
| `String` | `push`, `push_str` | `clone`, `chars().nth(i)`: O(n) |
| `VecDeque` | `v[i]`, both ends: O(1) | `insert` in the middle: O(n) |
| `HashMap`, `HashSet` | `get`, `contains`, `entry`, `insert`, `remove`: O(1) on average | no order |
| `BTreeMap`, `BTreeSet` | all of these: O(log n), keys sorted, `range` | slower than the hash tables |
| `BinaryHeap` | `peek`: O(1); `push`, `pop`: O(log n) | only the largest is visible |

## Python to Rust

| Python | Rust |
|---|---|
| `nums = [0] * n` | `let mut nums = vec![0; n];` |
| `grid = [[0] * c for _ in range(r)]` | `let mut grid = vec![vec![0; c]; r];` |
| `nums.append(x)`, `nums.pop()`, `nums[-1]` | `nums.push(x)`, `nums.pop()` (an `Option`), `nums[nums.len() - 1]` |
| `for i, x in enumerate(nums)` | `for (i, &x) in nums.iter().enumerate()` |
| `for a, b in zip(xs, ys)` | `for (a, b) in xs.iter().zip(&ys)` |
| `for i in reversed(range(n))` | `for i in (0..n).rev()` |
| `x in seen`, `seen.add(x)` | `seen.contains(&x)`, `seen.insert(x)` |
| `d.get(k, 0)` | `*d.get(&k).unwrap_or(&0)` |
| `count[x] += 1` with a `Counter` | `*count.entry(x).or_insert(0) += 1;` |
| `groups[k].append(x)` with a `defaultdict` | `groups.entry(k).or_default().push(x);` |
| `heapq` (smallest first) | `BinaryHeap<Reverse<i32>>` |
| `sorted(nums, reverse=True)` | `nums.sort_by(\|a, b\| b.cmp(a));` |
| `bisect_left(nums, x)` | `nums.partition_point(\|&y\| y < x)` |
| `a[i], a[j] = a[j], a[i]` | `a.swap(i, j);` |
| `float("inf")` | `i32::MAX`, `i64::MAX`, `f64::INFINITY` |
| `x // 2` for a negative `x` | `/` rounds towards zero, `div_euclid` rounds down here |

## Parameters and loops

| You want | Write | The caller writes |
|---|---|---|
| to read a list or text | `nums: &[i32]`, `s: &str` | `f(&nums)` |
| to change the elements | `nums: &mut [i32]` | `f(&mut nums)` |
| to change the length too | `nums: &mut Vec<i32>` | `f(&mut nums)` |
| to own it | `nums: Vec<i32>`, and `mut nums` to change it | `f(nums)` |
| to read the elements | `for &x in &nums` | |
| to change the elements | `for x in &mut nums { *x += 1; }` | |

## Vec and slices

```rust
let mut v = vec![3, 1, 2];
v.push(5);
v.len();                                   // -> 4
v.last();                                  // -> Some(5)
v.pop();                                   // -> Some(5)
v.pop();                                   // -> Some(2)
v.get(9);                                  // -> None
v.insert(0, 9);                            // O(n)
v.extend([7, 8]);
v;                                         // -> [9, 3, 1, 7, 8]
&v[1..3];                                  // -> [3, 1]  a view, no copy
v[1..3].to_vec();                          // -> [3, 1]  a copy
v.remove(0);                               // -> 9  O(n)
v.swap_remove(0);                          // -> 3  O(1): the last element takes its place
v;                                         // -> [8, 1, 7]
v.reverse();
v.iter().max();                            // -> Some(8)
v.iter().map(|&x| i64::from(x)).sum::<i64>();   // -> 16  a 64-bit sum of i32 values
v.contains(&1);                            // -> true  O(n)
v.iter().position(|&x| x == 1);            // -> Some(1)
v.retain(|&x| x != 1);                     // remove all others, O(n)
v;                                         // -> [7, 8]
v.windows(2).map(|w| w[1] - w[0]).collect::<Vec<_>>();   // -> [1]
[1, 2, 3, 4, 5].chunks(2).count();         // -> 3
[[1, 2], [3, 4]].concat();                 // -> [1, 2, 3, 4]
```

Two elements at a time: `v.swap(i, j)`, or `let (left, right) = v.split_at_mut(mid);`.

Move a row out of a table without copying it: `let row = std::mem::take(&mut rows[i]);` leaves an empty one there.

## Text

```rust
let s = String::from("banana");
s.len();                                         // -> 6  bytes, not characters
let b = s.as_bytes();                            // index into ASCII text
b[1] == b'a';                                    // -> true
b[2] - b'a';                                     // -> 13  a byte is a number
(b'a' + 2) as char;                              // -> 'c'
&s[1..4];                                        // -> "ana"
s.find("nan");                                   // -> Some(2)
s.starts_with("ban");                            // -> true
s.chars().rev().collect::<String>();             // -> "ananab"
s.chars().filter(|&c| c == 'a').count();         // -> 3
let chars: Vec<char> = "né".chars().collect();   // index into any text
chars.len();                                     // -> 2
"né".len();                                      // -> 3
"to be".split_whitespace().collect::<Vec<_>>();  // -> ["to", "be"]
["to", "be"].join("-");                          // -> "to-be"
"-17".parse::<i32>().unwrap();                   // -> -17
42.to_string();                                  // -> "42"
'Q'.to_ascii_lowercase();                        // -> 'q'
'7'.to_digit(10);                                // -> Some(7)
"x".repeat(3);                                   // -> "xxx"
```

A counter for lower-case letters is an array: `let mut count = [0; 26]; count[(b - b'a') as usize] += 1;`. It can be a key of
a `HashMap`.

## Hash map and hash set

```rust
use std::collections::{HashMap, HashSet};
let mut count: HashMap<String, i32> = HashMap::new();
*count.entry("a".to_string()).or_insert(0) += 1;     // find or create, then change
count.get("a");                                      // -> Some(1)
count["a"];                                          // -> 1  panics when the key is missing
count.get("b").copied().unwrap_or(0);                // -> 0
count.contains_key("b");                             // -> false
if let Some(n) = count.get_mut("a") {
    *n += 5;
}
count.remove("a");                                   // -> Some(6)
let mut groups: HashMap<usize, Vec<&str>> = HashMap::new();
groups.entry(2).or_default().push("to");             // a new group starts empty
groups;                                              // -> {2: ["to"]}
let mut seen = HashSet::from([1, 2]);
seen.insert(2);                                      // -> false  it was there already
seen.insert(3);                                      // -> true
```

Tuples, strings, vectors and arrays can be keys: `HashSet<(usize, usize)>` for cells. For a type of your own:
`#[derive(PartialEq, Eq, Hash)]`.

## Ordered map and set

```rust
use std::collections::{BTreeMap, BTreeSet};
let m = BTreeMap::from([(10, "a"), (20, "b"), (30, "c")]);
m.first_key_value();                       // -> Some((10, "a"))
m.last_key_value();                        // -> Some((30, "c"))
m.range(15..).next();                      // -> Some((20, "b"))  the first key that is not less than 15
m.range(..15).next_back();                 // -> Some((10, "a"))  the last key below 15
let mut s = BTreeSet::from([3, 1, 2]);
s;                                         // -> {1, 2, 3}
s.pop_first();                             // -> Some(1)
```

## Queue and heap

A stack is a `Vec`: `push`, `pop`, `last`.

```rust
use std::cmp::Reverse;
use std::collections::{BinaryHeap, VecDeque};
let mut q = VecDeque::from([1, 2]);
q.push_back(3);
q.pop_front();                                         // -> Some(1)
q.front();                                             // -> Some(2)
let mut largest = BinaryHeap::from([4, 9, 2]);         // largest first
largest.peek();                                        // -> Some(9)
largest.pop();                                         // -> Some(9)
let mut smallest = BinaryHeap::new();                  // smallest first: wrap in Reverse
for x in [4, 9, 2] {
    smallest.push(Reverse(x));
}
let Reverse(x) = smallest.pop().unwrap();
x;                                                     // -> 2
let mut todo = BinaryHeap::from([(Reverse(5), 1), (Reverse(3), 2)]);   // (distance, node), nearest first
todo.pop();                                            // -> Some((Reverse(3), 2))
```

`f64` has no complete order, so it cannot go into a heap or be a key. Use integers.

## Sorting

```rust
use std::cmp::Reverse;
let mut v = vec![3, 1, 2];
v.sort();                                                       // O(n log n), keeps the order of equal elements
v;                                                              // -> [1, 2, 3]
v.sort_by(|a, b| b.cmp(a));
v;                                                              // -> [3, 2, 1]
let mut p = vec![("b", 1), ("a", 2), ("c", 2)];
p.sort_by(|x, y| y.1.cmp(&x.1).then(x.0.cmp(y.0)));             // large numbers first, then by name
p;                                                              // -> [("a", 2), ("c", 2), ("b", 1)]
p.sort_by_key(|x| (x.1, Reverse(x.0)));
p;                                                              // -> [("b", 1), ("c", 2), ("a", 2)]
let mut f: Vec<f64> = vec![2.5, -1.0];
f.sort_by(|a, b| a.total_cmp(b));
f;                                                              // -> [-1.0, 2.5]
v.sort_unstable();                                              // a little faster, no extra memory
v.dedup();                                                      // removes equal neighbours
v.iter().rev().take(2).collect::<Vec<_>>();                     // -> [3, 2]
```

## Binary search

On a sorted slice:

```rust
let v = [10, 20, 20, 30];
v.partition_point(|&x| x < 20);     // -> 1  first element >= 20
v.partition_point(|&x| x <= 20);    // -> 3  first element > 20
v.binary_search(&30);               // -> Ok(3)
v.binary_search(&25);               // -> Err(3)  where it would have to go
```

The smallest value for which a condition holds, when it is false up to some point and true from there on:

```rust
pub fn first_true(mut lo: i64, mut hi: i64, ok: impl Fn(i64) -> bool) -> i64 {
    // the answer lies in [lo, hi]
    while lo < hi {
        let mid = lo + (hi - lo) / 2; // no overflow
        if ok(mid) {
            hi = mid;
        } else {
            lo = mid + 1;
        }
    }
    lo
}
```

## Option

```rust
let some = Some(4);
let none: Option<i32> = None;
some.map(|x| x * 2);                    // -> Some(8)
none.unwrap_or(-1);                     // -> -1
some.filter(|x| x % 2 == 1);            // -> None
none.or(some);                          // -> Some(4)
some.is_some_and(|x| x > 3);            // -> true
some.max(none);                         // -> Some(4)  None is the smallest
let mut place = Some(7);
place.take();                           // -> Some(7)  and leaves None there
place;                                  // -> None
```

| You want | Write |
|---|---|
| to act only when there is a value | `if let Some(x) = found { ... }` |
| to leave the function otherwise | `let Some(x) = found else { return -1 };` |
| to pass a `None` on | `let x = found?;` |
| to loop while there is something | `while let Some(x) = stack.pop() { ... }` |

## Iterators

```rust
let v = vec![1, 2, 3, 4];
v.iter().filter(|&&x| x % 2 == 0).map(|x| x * x).collect::<Vec<_>>();   // -> [4, 16]
v.iter().any(|&x| x > 3);                                               // -> true
v.iter().all(|&x| x > 3);                                               // -> false
v.iter().fold(1, |acc, x| acc * x);                                     // -> 24
v.iter().zip(&v[1..]).map(|(a, b)| a * b).sum::<i32>();                 // -> 20
v.iter().enumerate().max_by_key(|&(_, &x)| (x % 3, x));                 // -> Some((1, 2))
v.iter().rev().skip(1).step_by(2).collect::<Vec<_>>();                  // -> [3, 1]
v.iter().scan(0, |sum, &x| { *sum += x; Some(*sum) }).collect::<Vec<_>>();   // -> [1, 3, 6, 10]
v.iter().take_while(|&&x| x < 3).count();                               // -> 2
```

## Numbers and bits

| Type | Range |
|---|---|
| `i32` | about ±2.1 * 10^9 (`i32::MIN`, `i32::MAX`) |
| `i64` | about ±9.2 * 10^18 |
| `usize` | 0 to 1.8 * 10^19, for lengths and indices: below 0 it panics |

```rust
7 / 2;                                 // -> 3
-7 / 2;                                // -> -3  towards zero
-7 % 3;                                // -> -1  the sign of the left number
(-7i32).rem_euclid(3);                 // -> 2  never negative
100_000i64 * 100_000;                  // -> 10000000000
i32::MAX.checked_add(1);               // -> None
i32::MAX.wrapping_add(1);              // -> -2147483648
0usize.saturating_sub(1);              // -> 0
3usize.abs_diff(5);                    // -> 2
300i32 as u8;                          // -> 44  `as` cuts bits off
2i64.pow(40);                          // -> 1099511627776
3.min(5);                              // -> 3
6 & 3;                                 // -> 2
6 ^ 3;                                 // -> 5
1 << 4;                                // -> 16
!0u8;                                  // -> 255  ! flips all bits
13u32.count_ones();                    // -> 3
12u32.trailing_zeros();                // -> 2
```

## Lists and trees

Given by the gym (`use gym::*;`), as on interview sites:

```rust part
pub struct ListNode { pub val: i32, pub next: Option<Box<ListNode>> }
pub struct TreeNode { pub val: i32, pub left: Option<Rc<RefCell<TreeNode>>>, pub right: Option<Rc<RefCell<TreeNode>>> }
```

```rust
use gym::*;
use std::cell::RefCell;
use std::rc::Rc;


pub fn total(head: &Option<Box<ListNode>>) -> i32 {
    let mut sum = 0;
    let mut cur = head; // walk with a reference
    while let Some(node) = cur {
        sum += node.val;
        cur = &node.next;
    }
    sum
}


pub fn reversed(mut head: Option<Box<ListNode>>) -> Option<Box<ListNode>> {
    let mut before = None;
    while let Some(mut node) = head {
        head = node.next.take(); // cut the rest off before the arrow turns
        node.next = before;
        before = Some(node);
    }
    before
}


pub fn without(head: Option<Box<ListNode>>, value: i32) -> Option<Box<ListNode>> {
    let mut head = head;
    let mut cur = &mut head; // the place that holds the next node
    while cur.is_some() {
        if cur.as_ref().unwrap().val == value {
            *cur = cur.take().unwrap().next;
        } else {
            cur = &mut cur.as_mut().unwrap().next;
        }
    }
    head
}


pub fn height(tree: &Option<Rc<RefCell<TreeNode>>>) -> i32 {
    let Some(node) = tree else { return 0 };
    let node = node.borrow();
    1 + height(&node.left).max(height(&node.right))
}
```

| You want | Write |
|---|---|
| another owner of the same node | `Rc::clone(&node)` or `node.clone()`, O(1) |
| to compare identity | `Rc::ptr_eq(&a, &b)` |
| a child, without holding the loan | `let left = node.borrow().left.clone();` |
| to change a node | `node.borrow_mut().val = 5;` |

## Templates

Breadth-first search on a grid, distances from a start:

```rust
use std::collections::VecDeque;

pub fn distances(grid: &[Vec<char>], row: usize, col: usize) -> Vec<Vec<i32>> {
    let (rows, cols) = (grid.len(), grid[0].len());
    let mut dist = vec![vec![-1; cols]; rows]; // -1: not reached
    dist[row][col] = 0;
    let mut todo = VecDeque::from([(row, col)]);
    while let Some((r, c)) = todo.pop_front() {
        for (dr, dc) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
            let (Some(nr), Some(nc)) = (r.checked_add_signed(dr), c.checked_add_signed(dc)) else { continue };
            if nr >= rows || nc >= cols || grid[nr][nc] == '#' || dist[nr][nc] != -1 {
                continue;
            }
            dist[nr][nc] = dist[r][c] + 1; // mark when it enters the queue, not when it leaves
            todo.push_back((nr, nc));
        }
    }
    dist
}
```

Cheapest paths (Dijkstra) with a heap:

```rust
use std::cmp::Reverse;
use std::collections::BinaryHeap;

pub fn cheapest(graph: &[Vec<(usize, i64)>], start: usize) -> Vec<Option<i64>> {
    // graph[u]: (v, cost)
    let mut dist: Vec<Option<i64>> = vec![None; graph.len()];
    let mut todo = BinaryHeap::from([(Reverse(0), start)]);
    while let Some((Reverse(d), u)) = todo.pop() {
        if dist[u].is_some() {
            continue; // settled before, by a cheaper way
        }
        dist[u] = Some(d);
        for &(v, cost) in &graph[u] {
            if dist[v].is_none() {
                todo.push((Reverse(d + cost), v));
            }
        }
    }
    dist
}
```

Union-find:

```rust
pub struct UnionFind {
    parent: Vec<usize>,
    size: Vec<usize>,
}

impl UnionFind {
    pub fn new(n: usize) -> Self {
        UnionFind { parent: (0..n).collect(), size: vec![1; n] }
    }

    pub fn find(&mut self, mut x: usize) -> usize {
        while self.parent[x] != x {
            self.parent[x] = self.parent[self.parent[x]]; // halves the path on the way
            x = self.parent[x];
        }
        x
    }

    /// False if they were connected already.
    pub fn join(&mut self, a: usize, b: usize) -> bool {
        let (mut a, mut b) = (self.find(a), self.find(b));
        if a == b {
            return false;
        }
        if self.size[a] < self.size[b] {
            (a, b) = (b, a);
        }
        self.parent[b] = a;
        self.size[a] += self.size[b];
        true
    }
}
```

Next greater element with a stack of indices:

```rust
pub fn next_greater(nums: &[i32]) -> Vec<i32> {
    let mut result = vec![-1; nums.len()];
    let mut waiting: Vec<usize> = Vec::new(); // indices whose answer is still open
    for (i, &x) in nums.iter().enumerate() {
        while let Some(&j) = waiting.last()
            && nums[j] < x
        {
            result[j] = x;
            waiting.pop();
        }
        waiting.push(i);
    }
    result
}
```

A table for memoised recursion: pass `memo: &mut HashMap<(usize, usize), i64>` along, or write the loop from the bottom up.

## Traps and compiler errors

| Error | Usual cause | Way out |
|---|---|---|
| E0382, use of moved value | you passed or assigned the value | pass `&x`, or `x.clone()` |
| E0502, E0499, already borrowed | a loan is still in use while you change | copy the value, use an index, or end the loan earlier |
| E0308, mismatched types | `i32` and `usize`, `&str` and `String` | `x as usize`, `s.to_string()` |
| E0507, cannot move out of a borrow | taking a field out of something you only borrowed | `take()`, `std::mem::take`, `clone()` |
| E0106, missing lifetime | a returned reference with an unclear source | return an owned value |

- `v.len() - 1` panics for an empty `v`. Write `i + 1 < v.len()`, `windows(2)` or `saturating_sub`.
- Overflow panics in a debug build and wraps silently in a release build.
- `borrow_mut()` panics while another loan of the same `RefCell` is alive.
- An iterator does nothing until something asks for its values (`collect`, `sum`, `for`).
- A `HashMap` gives its entries in another order on every run.
