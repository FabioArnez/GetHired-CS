## In Rust

The partition of quicksort is the same walk. The function takes a slice, `&mut [i32]`, so `lo` and `hi` are not
needed: the caller passes the part that it wants to have rearranged.

```rust run like=predict2
fn partition(nums: &mut [i32]) -> usize {
    let hi = nums.len() - 1;
    let pivot = nums[hi];
    let mut i = 0; // the boundary: everything before it is smaller than the pivot
    for j in 0..hi {
        if nums[j] < pivot {
            nums.swap(i, j);
            i += 1;
        }
    }
    nums.swap(i, hi); // the pivot goes to its final position
    i
}

fn main() {
    let mut nums = [6, 1, 8, 3, 9, 4];
    let p = partition(&mut nums);
    println!("{p} {nums:?}");
}
```

In practice you call the library, and you choose the call by what you need:

```rust
let mut words = ["pear", "fig", "plum", "kiwi"];
words.sort_by_key(|w| w.len());          // stable: equal lengths keep the order they had
words.sort_unstable_by_key(|w| w.len()); // equal lengths may come out in any order
words.select_nth_unstable(1);            // only position 1 is right: O(n)
```

Three things to know:

- `sort` is stable, like Python's, and may use extra memory of size O(n). `sort_unstable` works in place and is often
  faster. For plain numbers nobody can see the difference in the result.
- For the two recursive calls, `let (left, right) = nums.split_at_mut(p);` gives two parts that can be changed
  independently. Two overlapping `&mut` slices do not compile.
- With positions in place of slices, `p - 1` is a trap: when the pivot is the smallest value, `p` is 0 and a `usize`
  cannot go below it. A debug build panics. Pass the end as "one past the last position" instead.
