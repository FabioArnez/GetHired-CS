The Rust versions of the templates in algorithms.md: one block for each Python block, in the same order. The page and
`gym.py cheat` show them in place of the Python ones to those who work in Rust. `ListNode` and `TreeNode` are given.

## Imports

```rust
use gym::*;
use std::cell::RefCell;
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap, HashSet, VecDeque};
use std::rc::Rc;

type List = Option<Box<ListNode>>;
type Tree = Option<Rc<RefCell<TreeNode>>>;
```

## Hashing

```rust
pub fn two_sum(nums: &[i32], target: i32) -> Vec<usize> {
    let mut seen = HashMap::new();             // value -> index of an EARLIER element
    for (i, &x) in nums.iter().enumerate() {
        if let Some(&j) = seen.get(&(target - x)) {
            return vec![j, i];
        }
        seen.insert(x, i);                     // store after checking, so x does not pair with itself
    }
    vec![]
}


pub fn count_subarrays_with_sum(nums: &[i32], k: i64) -> usize {
    let mut seen = HashMap::from([(0, 1)]);    // the empty prefix
    let (mut prefix, mut count) = (0i64, 0);
    for &x in nums {
        prefix += x as i64;
        count += seen.get(&(prefix - k)).unwrap_or(&0);  // earlier prefixes p with prefix - p == k
        *seen.entry(prefix).or_insert(0) += 1;
    }
    count
}


pub fn group_anagrams(words: &[String]) -> Vec<Vec<String>> {
    let mut groups: HashMap<Vec<char>, Vec<String>> = HashMap::new();
    for w in words {
        let mut key: Vec<char> = w.chars().collect();
        key.sort_unstable();                   // canonical key: the sorted letters
        groups.entry(key).or_default().push(w.clone());
    }
    groups.into_values().collect()             // in no particular order
}
```

## Two pointers

```rust
pub fn pair_with_sum(a: &[i32], target: i32) -> Option<(usize, usize)> { // a is sorted
    let (mut lo, mut hi) = (0, a.len().checked_sub(1)?);  // None for an empty slice: 0 - 1 would panic
    while lo < hi {
        let s = a[lo] + a[hi];
        if s == target {
            return Some((lo, hi));
        }
        if s < target {
            lo += 1;                           // need a bigger sum
        } else {
            hi -= 1;
        }
    }
    None
}


pub fn dedupe_sorted_in_place(a: &mut [i32]) -> usize {
    let mut w = 0;                             // a[..w] is the answer so far
    for r in 0..a.len() {                      // by index: an iterator would keep a borrowed
        if w == 0 || a[r] != a[w - 1] {
            a[w] = a[r];
            w += 1;
        }
    }
    w                                          // Vec has this built in: a.dedup()
}
```

## Sliding window

```rust
pub fn longest_without_repeats(s: &str) -> usize { // variable window: grow right, shrink while INVALID
    let s: Vec<char> = s.chars().collect();    // a &str has no s[i]
    let mut count: HashMap<char, i32> = HashMap::new();
    let (mut best, mut left) = (0, 0);
    for (right, &ch) in s.iter().enumerate() {
        *count.entry(ch).or_insert(0) += 1;
        while count[&ch] > 1 {
            *count.get_mut(&s[left]).unwrap() -= 1;
            left += 1;
        }
        best = best.max(right - left + 1);     // window is valid here
    }
    best
}


pub fn shortest_with_sum_at_least(a: &[i32], target: i32) -> usize { // positives only
    let (mut best, mut left, mut total) = (usize::MAX, 0, 0);
    for (right, &x) in a.iter().enumerate() {
        total += x;
        while total >= target {                // shrink while VALID, recording before each shrink
            best = best.min(right - left + 1);
            total -= a[left];
            left += 1;
        }
    }
    if best == usize::MAX { 0 } else { best }
}


pub fn max_sum_of_size_k(a: &[i32], k: usize) -> i32 { // fixed window
    let mut window: i32 = a[..k].iter().sum();
    let mut best = window;
    for i in k..a.len() {
        window += a[i] - a[i - k];
        best = best.max(window);
    }
    best
}


pub fn window_maxima(a: &[i32], k: usize) -> Vec<i32> { // monotonic deque of indices, values decreasing
    let mut dq: VecDeque<usize> = VecDeque::new();
    let mut out = vec![];
    for (i, &x) in a.iter().enumerate() {
        while dq.back().is_some_and(|&j| a[j] <= x) {
            dq.pop_back();
        }
        dq.push_back(i);
        if dq[0] + k <= i {                    // not i - k: that would go below 0
            dq.pop_front();                    // front fell out of the window
        }
        if i + 1 >= k {
            out.push(a[dq[0]]);
        }
    }
    out
}
```

## Stack

```rust
pub fn valid_brackets(s: &str) -> bool {
    let mut stack = vec![];
    for ch in s.chars() {
        let opening = match ch {
            ')' => '(',
            ']' => '[',
            '}' => '{',
            _ => {
                stack.push(ch);
                continue;
            }
        };
        if stack.pop() != Some(opening) {      // pop gives an Option: None for an empty stack
            return false;
        }
    }
    stack.is_empty()
}


pub fn days_until_warmer(temps: &[i32]) -> Vec<usize> { // "next greater element"
    let mut res = vec![0; temps.len()];
    let mut stack: Vec<usize> = vec![];        // indices still waiting; their temps are decreasing
    for (i, &t) in temps.iter().enumerate() {
        while let Some(&j) = stack.last()
            && temps[j] < t
        {
            stack.pop();
            res[j] = i - j;                    // store t instead for "next greater value"
        }
        stack.push(i);
    }
    res
}
```

## Binary search

```rust
/// Smallest x in lo..hi with ok(x) true, or hi if none. ok must be false...false true...true.
pub fn first_true(mut lo: i32, mut hi: i32, ok: impl Fn(i32) -> bool) -> i32 {
    while lo < hi {
        let mid = lo + (hi - lo) / 2;          // lo + hi could overflow
        if ok(mid) {
            hi = mid;                          // mid might be the answer: keep it
        } else {
            lo = mid + 1;
        }
    }
    lo
}


pub fn lower_bound_index(a: &[i32], x: i32) -> usize { // the library has it: partition_point
    a.partition_point(|&y| y < x)
}


pub fn min_eating_speed(piles: &[i32], h: i64) -> i32 { // binary search on the ANSWER (alg29)
    let most = *piles.iter().max().unwrap();
    first_true(1, most + 1, |k| piles.iter().map(|&p| (p as i64 + k as i64 - 1) / k as i64).sum::<i64>() <= h)
}


pub fn index_of(a: &[i32], x: i32) -> Option<usize> {
    let (mut lo, mut hi) = (0, a.len());       // half-open: hi = mid - 1 would go below 0 with usize
    while lo < hi {
        let mid = lo + (hi - lo) / 2;
        match a[mid].cmp(&x) {
            std::cmp::Ordering::Equal => return Some(mid),
            std::cmp::Ordering::Less => lo = mid + 1,
            std::cmp::Ordering::Greater => hi = mid,
        }
    }
    None
}
```

## Linked lists

```rust
pub fn reverse_list(mut head: List) -> List {
    let mut prev = None;
    while let Some(mut node) = head {
        head = node.next.take();               // cut the rest off before overwriting
        node.next = prev;
        prev = Some(node);
    }
    prev
}


pub fn middle(head: List) -> List {            // second middle for even lengths
    let (mut slow, mut fast) = (&head, &head); // two shared loans of the same list are fine
    while let Some(next) = fast.as_ref().and_then(|node| node.next.as_ref()) {
        slow = &slow.as_ref().unwrap().next;
        fast = &next.next;
    }
    slow.clone()                               // a copy: the list still owns its nodes
}


pub fn has_cycle(head: Option<Rc<RefCell<SharedNode>>>) -> bool { // Box owns its node, so only Rc can form a cycle
    let step = |node: Option<Rc<RefCell<SharedNode>>>| node.and_then(|n| n.borrow().next.clone());
    let (mut slow, mut fast) = (head.clone(), head);
    loop {
        slow = step(slow);
        fast = step(step(fast));
        match (&slow, &fast) {
            (Some(a), Some(b)) if Rc::ptr_eq(a, b) => return true,  // the same node, not the same value
            (_, None) => return false,
            _ => {}
        }
    }
}


pub fn merge_sorted(mut a: List, mut b: List) -> List {
    let mut dummy = ListNode::new(0);          // a dummy head removes the "empty result" special case
    let mut tail = &mut dummy;
    while let (Some(x), Some(y)) = (&a, &b) {
        let smaller = if x.val <= y.val { &mut a } else { &mut b };
        let mut node = smaller.take().unwrap();
        *smaller = node.next.take();
        tail = tail.next.insert(node);         // insert stores the node and lends it back
    }
    tail.next = a.or(b);
    dummy.next
}


pub fn remove_nth_from_end(mut head: List, n: usize) -> List {
    let (mut len, mut cur) = (0, &head);       // two passes: a second pointer into a list that you change is not allowed
    while let Some(node) = cur {
        len += 1;
        cur = &node.next;
    }
    let mut place = &mut head;                 // the place that holds the node to remove; no dummy needed
    for _ in 0..len - n {
        place = &mut place.as_mut().unwrap().next;
    }
    *place = place.take().unwrap().next;
    head
}
```

## Trees

```rust
pub fn height(node: &Tree) -> i32 {            // post-order: children first, then combine
    let Some(node) = node else { return 0 };
    let node = node.borrow();
    1 + height(&node.left).max(height(&node.right))
}


pub fn levels(root: Tree) -> Vec<Vec<i32>> {   // BFS by level
    let mut out = vec![];
    let mut q: VecDeque<_> = root.into_iter().collect();  // empty for None
    while !q.is_empty() {
        let mut level = vec![];
        for _ in 0..q.len() {                  // exactly the nodes of this level: len() is read ONCE
            let node = q.pop_front().unwrap();
            let node = node.borrow();
            level.push(node.val);
            q.extend(node.left.clone());       // extend with an Option adds nothing or one
            q.extend(node.right.clone());
        }
        out.push(level);
    }
    out
}


pub fn is_bst(node: &Tree, lo: i64, hi: i64) -> bool { // pre-order: pass bounds down; start with i64::MIN, i64::MAX
    let Some(node) = node else { return true };
    let node = node.borrow();
    let val = node.val as i64;
    lo < val && val < hi && is_bst(&node.left, lo, val) && is_bst(&node.right, val, hi)
}


pub fn inorder(root: Tree) -> Vec<i32> {       // iterative; sorted order for a BST (k-th smallest: stop at k)
    let (mut out, mut stack, mut node) = (vec![], vec![], root);
    loop {
        while let Some(n) = node {
            node = n.borrow().left.clone();
            stack.push(n);
        }
        let Some(n) = stack.pop() else { return out };
        out.push(n.borrow().val);
        node = n.borrow().right.clone();
    }
}


pub fn lowest_common_ancestor(root: Tree, p: i32, q: i32) -> Tree { // p and q are values of this tree, all different
    let node = root?;                          // None for an empty subtree
    if node.borrow().val == p || node.borrow().val == q {
        return Some(node);
    }
    let left = lowest_common_ancestor(node.borrow().left.clone(), p, q);
    let right = lowest_common_ancestor(node.borrow().right.clone(), p, q);
    if left.is_some() && right.is_some() { Some(node) } else { left.or(right) }
}
```

## Heaps

```rust
pub fn k_largest(nums: &[i32], k: usize) -> Vec<i32> { // O(n log k): min-heap of the k best so far
    let mut h = BinaryHeap::new();             // BinaryHeap is a MAX-heap: Reverse turns it round
    for &x in nums {
        h.push(Reverse(x));
        if h.len() > k {
            h.pop();                           // drop the smallest; h.peek() is the k-th largest
        }
    }
    h.into_sorted_vec().into_iter().map(|Reverse(x)| x).collect()  // sorted by Reverse: largest first
}


pub fn merge_k_sorted(lists: &[Vec<i32>]) -> Vec<i32> {
    let mut h: BinaryHeap<_> = lists.iter().enumerate()
        .filter(|(_, l)| !l.is_empty())
        .map(|(i, l)| Reverse((l[0], i, 0)))   // (value, list id, position)
        .collect();
    let mut out = vec![];
    while let Some(Reverse((x, i, j))) = h.pop() {
        out.push(x);
        if let Some(&next) = lists[i].get(j + 1) {
            h.push(Reverse((next, i, j + 1)));
        }
    }
    out
}


#[derive(Default)]
pub struct RunningMedian {                     // two heaps around the middle
    lo: BinaryHeap<i32>,                       // max-heap: the smaller half
    hi: BinaryHeap<Reverse<i32>>,              // min-heap: the larger half
}

impl RunningMedian {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn add(&mut self, x: i32) {
        self.lo.push(x);
        self.hi.push(Reverse(self.lo.pop().unwrap()));  // largest of lo moves to hi
        if self.hi.len() > self.lo.len() {     // rebalance: len(lo) >= len(hi)
            self.lo.push(self.hi.pop().unwrap().0);
        }
    }

    pub fn median(&self) -> f64 {
        let low = *self.lo.peek().unwrap() as f64;
        if self.lo.len() > self.hi.len() { low } else { (low + self.hi.peek().unwrap().0 as f64) / 2.0 }
    }
}
```

## Intervals

```rust
pub fn merge_intervals(mut intervals: Vec<Vec<i32>>) -> Vec<Vec<i32>> {
    intervals.sort_unstable();
    let mut out: Vec<Vec<i32>> = vec![];
    for iv in intervals {
        match out.last_mut() {
            Some(last) if iv[0] <= last[1] => last[1] = last[1].max(iv[1]),  // overlaps (touching counts)
            _ => out.push(iv),
        }
    }
    out
}


pub fn rooms_needed(intervals: &[Vec<i32>]) -> i32 { // half-open [start, end)
    let mut events: Vec<(i32, i32)> = intervals.iter().flat_map(|iv| [(iv[0], 1), (iv[1], -1)]).collect();
    events.sort_unstable();                    // at equal times, -1 sorts first: an end frees the room
    let (mut current, mut best) = (0, 0);
    for (_, delta) in events {
        current += delta;
        best = best.max(current);
    }
    best
}


pub fn intersections(a: &[Vec<i32>], b: &[Vec<i32>]) -> Vec<Vec<i32>> { // two sorted lists
    let (mut i, mut j) = (0, 0);
    let mut out = vec![];
    while i < a.len() && j < b.len() {
        let (lo, hi) = (a[i][0].max(b[j][0]), a[i][1].min(b[j][1]));
        if lo <= hi {
            out.push(vec![lo, hi]);
        }
        if a[i][1] < b[j][1] {                 // advance the one that ends first
            i += 1;
        } else {
            j += 1;
        }
    }
    out
}
```

## Graphs

```rust
pub fn adjacency(n: usize, edges: &[(usize, usize)], directed: bool) -> Vec<Vec<usize>> { // nodes 0..n
    let mut adj = vec![vec![]; n];
    for &(u, v) in edges {
        adj[u].push(v);
        if !directed {
            adj[v].push(u);
        }
    }
    adj
}


/// Unweighted shortest paths; several sources = multi-source BFS. None: not reached.
pub fn bfs_distances(adj: &[Vec<usize>], sources: &[usize]) -> Vec<Option<i32>> {
    let mut dist = vec![None; adj.len()];
    for &s in sources {
        dist[s] = Some(0);
    }
    let mut q: VecDeque<(usize, i32)> = sources.iter().map(|&s| (s, 0)).collect();
    while let Some((u, d)) = q.pop_front() {
        for &v in &adj[u] {
            if dist[v].is_none() {             // mark when PUSHING, or nodes get queued many times
                dist[v] = Some(d + 1);
                q.push_back((v, d + 1));
            }
        }
    }
    dist
}


pub fn count_islands(mut grid: Vec<Vec<char>>) -> i32 { // takes the grid: it serves as the visited set
    let (rows, cols) = (grid.len(), grid[0].len());
    let mut count = 0;
    for r in 0..rows {
        for c in 0..cols {
            if grid[r][c] != '1' {
                continue;
            }
            count += 1;
            grid[r][c] = '0';
            let mut stack = vec![(r, c)];      // iterative DFS: a deep recursion overflows the stack
            while let Some((i, j)) = stack.pop() {
                for (di, dj) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
                    let (Some(ni), Some(nj)) = (i.checked_add_signed(di), j.checked_add_signed(dj)) else { continue };
                    if ni < rows && nj < cols && grid[ni][nj] == '1' {
                        grid[ni][nj] = '0';
                        stack.push((ni, nj));
                    }
                }
            }
        }
    }
    count
}


pub fn topo_order(n: usize, edges: &[(usize, usize)]) -> Vec<usize> { // Kahn; edge (u, v) = u before v
    let mut adj = vec![vec![]; n];
    let mut indeg = vec![0; n];
    for &(u, v) in edges {
        adj[u].push(v);
        indeg[v] += 1;
    }
    let mut q: VecDeque<usize> = (0..n).filter(|&i| indeg[i] == 0).collect();
    let mut order = vec![];
    while let Some(u) = q.pop_front() {
        order.push(u);
        for &v in &adj[u] {
            indeg[v] -= 1;
            if indeg[v] == 0 {
                q.push_back(v);
            }
        }
    }
    if order.len() == n { order } else { vec![] }  // shorter means a cycle
}


pub fn dijkstra(adj: &[Vec<(usize, i64)>], src: usize) -> Vec<Option<i64>> { // adj[u]: (v, weight >= 0)
    let mut dist: Vec<Option<i64>> = vec![None; adj.len()];
    dist[src] = Some(0);
    let mut h = BinaryHeap::from([(Reverse(0), src)]);
    while let Some((Reverse(d), u)) = h.pop() {
        if dist[u].is_some_and(|best| d > best) {
            continue;                          // stale entry: u was already settled with a shorter d
        }
        for &(v, w) in &adj[u] {
            let nd = d + w;
            if dist[v].is_none_or(|old| nd < old) {
                dist[v] = Some(nd);
                h.push((Reverse(nd), v));
            }
        }
    }
    dist
}


pub struct DSU {                               // union-find with path halving and union by size
    parent: Vec<usize>,
    size: Vec<usize>,
    pub components: usize,
}

impl DSU {
    pub fn new(n: usize) -> Self {
        DSU { parent: (0..n).collect(), size: vec![1; n], components: n }
    }

    pub fn find(&mut self, mut x: usize) -> usize { // &mut self: looking up shortens the paths
        while self.parent[x] != x {
            self.parent[x] = self.parent[self.parent[x]];
            x = self.parent[x];
        }
        x
    }

    pub fn join(&mut self, a: usize, b: usize) -> bool { // false if already connected
        let (mut a, mut b) = (self.find(a), self.find(b));
        if a == b {
            return false;
        }
        if self.size[a] < self.size[b] {
            (a, b) = (b, a);
        }
        self.parent[b] = a;
        self.size[a] += self.size[b];
        self.components -= 1;
        true
    }
}
```

## Backtracking

```rust
pub fn subsets(nums: &[i32]) -> Vec<Vec<i32>> {
    // a closure cannot call itself: write an inner fn and pass everything it changes
    fn bt(nums: &[i32], i: usize, path: &mut Vec<i32>, out: &mut Vec<Vec<i32>>) {
        if i == nums.len() {
            out.push(path.clone());            // copy! path keeps changing
            return;
        }
        path.push(nums[i]);                    // take nums[i]
        bt(nums, i + 1, path, out);
        path.pop();                            // undo
        bt(nums, i + 1, path, out);            // skip nums[i]
    }
    let mut out = vec![];
    bt(nums, 0, &mut vec![], &mut out);
    out
}


pub fn permutations(nums: &[i32]) -> Vec<Vec<i32>> {
    fn bt(nums: &[i32], used: &mut [bool], path: &mut Vec<i32>, out: &mut Vec<Vec<i32>>) {
        if path.len() == nums.len() {
            out.push(path.clone());
            return;
        }
        for i in 0..nums.len() {
            if used[i] {
                continue;
            }
            used[i] = true;
            path.push(nums[i]);
            bt(nums, used, path, out);
            path.pop();
            used[i] = false;
        }
    }
    let mut out = vec![];
    bt(nums, &mut vec![false; nums.len()], &mut vec![], &mut out);
    out
}


pub fn combination_sum(mut cands: Vec<i32>, target: i32) -> Vec<Vec<i32>> {
    fn bt(cands: &[i32], remaining: i32, path: &mut Vec<i32>, out: &mut Vec<Vec<i32>>) {
        if remaining == 0 {
            out.push(path.clone());
            return;
        }
        for (i, &x) in cands.iter().enumerate() {  // each combination once, in one order
            if x > remaining {
                break;                         // sorted, so every later candidate is too big
            }
            path.push(x);
            bt(&cands[i..], remaining - x, path, out);  // [i..]: reuse allowed; [i + 1..]: each item at most once
            path.pop();
        }
    }
    cands.sort_unstable();
    let mut out = vec![];
    bt(&cands, target, &mut vec![], &mut out);
    out
}
```

## Dynamic programming

```rust
pub fn climb(n: usize) -> u64 {                // top-down: plain recursion + a table of known answers
    fn ways(i: usize, memo: &mut [Option<u64>]) -> u64 {
        if i <= 1 {
            return 1;
        }
        if let Some(known) = memo[i] {
            return known;
        }
        let answer = ways(i - 1, memo) + ways(i - 2, memo);
        memo[i] = Some(answer);
        answer
    }
    ways(n, &mut vec![None; n + 1])
}


pub fn rob(nums: &[i32]) -> i32 {              // 1-D with two rolling variables
    let (mut best, mut prev) = (0, 0);         // best without the last element / without the last two
    for &x in nums {
        (best, prev) = (best.max(prev + x), best);  // skip x, or take x on top of prev
    }
    best
}


pub fn lcs(a: &str, b: &str) -> usize {        // 2-D with a sentinel row and column of zeros
    let (a, b) = (a.as_bytes(), b.as_bytes()); // bytes can be indexed; fine for ASCII
    let mut dp = vec![vec![0; b.len() + 1]; a.len() + 1];
    for i in 1..=a.len() {
        for j in 1..=b.len() {
            dp[i][j] = if a[i - 1] == b[j - 1] { dp[i - 1][j - 1] + 1 } else { dp[i - 1][j].max(dp[i][j - 1]) };
        }
    }
    dp[a.len()][b.len()]
}


pub fn edit_distance(a: &str, b: &str) -> usize {
    let (a, b) = (a.as_bytes(), b.as_bytes());
    let (m, n) = (a.len(), b.len());
    let mut dp = vec![vec![0; n + 1]; m + 1];
    for i in 0..=m {
        dp[i][0] = i;                          // delete everything
    }
    for j in 0..=n {
        dp[0][j] = j;                          // insert everything
    }
    for i in 1..=m {
        for j in 1..=n {
            dp[i][j] = if a[i - 1] == b[j - 1] {
                dp[i - 1][j - 1]
            } else {
                1 + dp[i - 1][j].min(dp[i][j - 1]).min(dp[i - 1][j - 1])  // delete, insert, replace
            };
        }
    }
    dp[m][n]
}


pub fn knapsack_01(weights: &[usize], values: &[i32], capacity: usize) -> i32 {
    let mut dp = vec![0; capacity + 1];
    for (&w, &v) in weights.iter().zip(values) {
        for c in (w..=capacity).rev() {        // BACKWARDS: each item used at most once
            dp[c] = dp[c].max(dp[c - w] + v);
        }
    }
    dp[capacity]
}


pub fn min_coins(coins: &[usize], amount: usize) -> Option<usize> { // unbounded: forwards
    let mut dp: Vec<Option<usize>> = vec![None; amount + 1];
    dp[0] = Some(0);
    for c in 1..=amount {
        dp[c] = coins.iter().filter(|&&coin| coin <= c).filter_map(|&coin| dp[c - coin]).min().map(|k| k + 1);
    }
    dp[amount]
}


pub fn count_coin_combinations(coins: &[usize], amount: usize) -> u64 {
    let mut dp = vec![0; amount + 1];
    dp[0] = 1;
    for &coin in coins {                       // coins OUTER: combinations; amounts outer: ordered sequences
        for c in coin..=amount {
            dp[c] += dp[c - coin];
        }
    }
    dp[amount]
}


pub fn lis_length(nums: &[i32]) -> usize {     // O(n log n) patience sorting
    let mut tails: Vec<i32> = vec![];          // tails[k] = smallest tail of an increasing run of length k + 1
    for &x in nums {
        let i = tails.partition_point(|&t| t < x);  // t <= x for non-decreasing runs
        if i == tails.len() {
            tails.push(x);
        } else {
            tails[i] = x;
        }
    }
    tails.len()
}


pub fn word_break(s: &str, words: &[String]) -> bool {
    let vocab: HashSet<&str> = words.iter().map(String::as_str).collect();
    let mut ok = vec![false; s.len() + 1];     // ok[i]: s[..i] can be segmented
    ok[0] = true;
    for i in 1..=s.len() {
        ok[i] = (0..i).any(|j| ok[j] && vocab.contains(&s[j..i]));  // s[j..i] counts bytes: ASCII only
    }
    ok[s.len()]
}


pub fn count_palindromic_substrings(s: &str) -> usize { // expand around the 2n - 1 centres: O(n^2) time, O(1) space
    let s = s.as_bytes();
    let mut count = 0;
    for centre in 0..(2 * s.len()).saturating_sub(1) {
        let (mut left, mut hi) = (centre / 2 + 1, centre.div_ceil(2));  // left = lo + 1, so it stops at 0
        while left > 0 && hi < s.len() && s[left - 1] == s[hi] {
            count += 1;                        // s[left - 1..=hi] is a palindrome; track the longest here too
            left -= 1;
            hi += 1;
        }
    }
    count
}
```

## Greedy, trie, matrix, bits

```rust
pub fn max_subarray(nums: &[i32]) -> i32 {     // Kadane
    let (mut best, mut cur) = (nums[0], nums[0]);
    for &x in &nums[1..] {
        cur = x.max(cur + x);                  // extend, or start again at x
        best = best.max(cur);
    }
    best
}


pub fn can_jump(nums: &[usize]) -> bool {      // greedy: furthest reachable index
    let mut reach = 0;
    for (i, &step) in nums.iter().enumerate() {
        if i > reach {
            return false;
        }
        reach = reach.max(i + step);
    }
    true
}


#[derive(Default)]
struct TrieNode {
    children: HashMap<char, TrieNode>,         // the map owns the nodes below: no Box needed
    is_word: bool,
}

#[derive(Default)]
pub struct Trie {
    root: TrieNode,
}

impl Trie {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn insert(&mut self, word: &str) {
        let mut node = &mut self.root;
        for ch in word.chars() {
            node = node.children.entry(ch).or_default();
        }
        node.is_word = true;
    }

    fn walk(&self, s: &str) -> Option<&TrieNode> {
        s.chars().try_fold(&self.root, |node, ch| node.children.get(&ch))  // stops at the first None
    }

    pub fn search(&self, word: &str) -> bool {
        self.walk(word).is_some_and(|node| node.is_word)
    }

    pub fn starts_with(&self, prefix: &str) -> bool {
        self.walk(prefix).is_some()
    }
}


pub fn rotate_in_place(m: &mut Vec<Vec<i32>>) { // 90 degrees clockwise = transpose, then reverse each row
    let n = m.len();
    for i in 0..n {
        for j in i + 1..n {
            (m[i][j], m[j][i]) = (m[j][i], m[i][j]);  // swap() would need two loans of m
        }
    }
    for row in m {
        row.reverse();
    }
}


pub fn spiral(m: &[Vec<i32>]) -> Vec<i32> {
    let mut out = vec![];
    let (mut top, mut bottom, mut left, mut right) = (0, m.len(), 0, m[0].len());  // half-open: no index below 0
    while top < bottom && left < right {
        out.extend(&m[top][left..right]);
        top += 1;
        out.extend((top..bottom).map(|r| m[r][right - 1]));
        right -= 1;
        if top < bottom {
            out.extend(m[bottom - 1][left..right].iter().rev());
            bottom -= 1;
        }
        if left < right {
            out.extend((top..bottom).rev().map(|r| m[r][left]));
            left += 1;
        }
    }
    out
}


pub fn count_bits(n: usize) -> Vec<usize> {    // popcount of 0..=n in O(n); x.count_ones() does one number
    let mut bits = vec![0; n + 1];
    for i in 1..=n {
        bits[i] = bits[i >> 1] + (i & 1);
    }
    bits
}
```
