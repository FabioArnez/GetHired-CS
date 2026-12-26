# Algorithms cheat sheet

How to recognise the pattern a problem needs, where each pattern is used outside interviews, and one template per
pattern, ready to adapt. The interview method, the Big-O tables and the longer per-pattern explanations live in the
track guide and the pattern guides (`exercises/01_algorithms/`). Every snippet assumes these imports:

```python
from __future__ import annotations
import heapq
from bisect import bisect_left
from collections import Counter, defaultdict, deque
from functools import cache
from math import inf
```

## Pick the pattern

Read the statement three times, each time for one thing: **what it asks for** (table 2), **what it gives you**
(table 3) and **how big n is** (table 4). Each points to a few patterns; the one that shows up in all three is
usually it. Then check table 5, because many classics are a known pattern in disguise, and table 6 when two
patterns both seem to fit. Still stuck: the questions at the end of this page.

### 1. At a glance

| Clue in the problem | Reach for | Section |
|---|---|---|
| unsorted, "seen before?", pairs with a sum, counting, grouping | hash map / set | Hashing |
| "subarray sums to k", range sums | prefix sums + hash map | Hashing |
| sorted array, pairs/triplets, palindromes, in-place filtering | two pointers | Two pointers |
| longest/shortest **contiguous** run with a condition | sliding window | Sliding window |
| brackets, undo, "next greater/smaller", expression evaluation | stack, monotonic stack | Stack |
| sorted input, "minimum X such that...", O(log n) | binary search (on index or answer) | Binary search |
| reverse, middle, cycle, merge | dummy node, fast/slow pointers | Linked lists |
| depth, paths, ancestors, BST order | DFS returning a value, BFS by level | Trees |
| top k, k-th, running median, merge k sorted | heap | Heaps |
| overlapping ranges, rooms, calendars | sort by start, sweep | Intervals |
| grid, islands, shortest steps, prerequisites, connectivity | BFS/DFS, topological sort, Dijkstra, union-find | Graphs |
| all subsets/permutations/combinations, n <= 20 | backtracking | Backtracking |
| "number of ways", "min cost", "can reach", overlapping choices | DP | DP |
| best local choice is provably safe, prefixes of words, XOR | greedy, trie, bits | Greedy, trie, matrix, bits |

### 2. What the statement asks for

| Signal in the statement | Reach for | Why it works | Practise |
|---|---|---|---|
| "contains duplicate", "seen before?", a pair with a given sum, on **unsorted** data | hash set / map | an O(1) lookup replaces the inner loop of the O(n^2) brute force | alg01, alg02 |
| "anagram", "group by", "same pattern", "isomorphic" | map from a canonical key (sorted string, count tuple) to a list | equal keys mean the same group | alg03, alg04 |
| "most frequent", "top k frequent" | `Counter`, then a heap or buckets indexed by count | a count is at most n, so the buckets give O(n) | alg05 |
| "subarray sum equals k", "divisible by k", values may be **negative** | prefix sums + `Counter` of earlier prefixes | sum(a[i:j]) = P[j] - P[i], so look up P - k | alg08 |
| "encode a list of strings into one string", "serialise" | length-prefixed framing: `f"{len(s)}#{s}"` | the decoder reads the length first, so any character is safe inside | alg84 |
| "product / sum of everything except self" | a prefix pass and a suffix pass | the answer at i combines what lies left and right of i | alg06 |
| "longest consecutive run" in O(n), unsorted | set; count only from run starts (`x - 1` absent) | each number is visited at most twice | alg07 |
| sorted array, "pair / triplet with sum", "closest sum" | two pointers from both ends | moving the smaller side discards a whole row of pairs | alg10, alg11 |
| "palindrome", "reverse", "from both ends", "container", "trap water" | two pointers moving inwards | the structure is symmetric, or the shorter side bounds the answer | alg09, alg12, alg13 |
| "remove / move / dedupe in place", "O(1) extra space" | a read pointer and a write pointer | `a[:w]` is the answer so far | template below |
| longest / shortest **contiguous** part "with at most k ...", "without repeats", "containing all of" | variable sliding window | the condition is monotone: shrinking a valid window keeps it valid | alg15, alg16, alg17 |
| "every window of size k", "max of each window", moving average | fixed window; monotonic deque for max / min | one element enters and one leaves per step | alg18 |
| "buy low, sell high", best gain so far | running minimum | the best partner of each day is the cheapest earlier day | alg14 |
| "valid parentheses", "nested", "decode `3[ab]`", "simplify path", "undo" | stack | the most recently opened thing closes first | alg19, alg23 |
| "evaluate", "calculator", "postfix / RPN" | stack of operands (and of pending terms) | `*` and `/` resolve at once, `+` and `-` wait until the end | alg21, alg24 |
| "next / previous greater (smaller)", "days until warmer", "span", "largest rectangle" | monotonic stack of indices | each index is pushed and popped once: O(n) | alg22 |
| "visible from the right", "leaders", "ocean view" | scan from the right with a running max (or a monotonic stack) | an element survives only if it beats everything after it | alg83 |
| "get min in O(1)" next to push / pop | stack of `(value, min so far)` | the minimum is a property of each prefix of the stack | alg20 |
| "sorted", "rotated", "first / last position", "in O(log n)" | binary search on the index | a yes/no question halves the range | alg25 to alg28 |
| "minimum speed / capacity / days such that ...", "minimise the maximum", "maximise the minimum" | binary search on the **answer** + a greedy feasibility check | feasibility is monotone in the answer | alg29 |
| "pick at random with weights" | prefix sums + `bisect` | a uniform number lands in each item's slice of the CDF | alg30 |
| "reverse / reorder / merge / remove nodes", "middle", "cycle", "L0, Ln, L1, Ln-1, ..." | dummy head, `prev / cur / nxt`, fast and slow pointers | save `next` before rewiring; fast moves twice as far | alg31 to alg34, alg85 |
| "least recently used", "O(1) get and put with eviction" | hash map + doubly linked list (`OrderedDict`) | the map finds a node, the list keeps the recency order | alg35 |
| "depth", "height", "diameter", "balanced", "path sum" in a tree | DFS that returns a value (post-order) | the answer at a node combines its subtrees' answers | alg37, alg38, alg39 |
| "level", "row by row", "right side view", "minimum depth" | BFS level by level | the queue holds exactly one level at a time | alg40, alg41 |
| "valid BST", "k-th smallest in a BST", "in sorted order" | pass bounds down / in-order traversal | the in-order traversal of a BST is sorted | alg42, alg44 |
| "same tree", "subtree of another tree", "symmetric" | a DFS over two trees in lock-step | two trees match when the roots match and both pairs of children match | alg86 |
| "lowest common ancestor" | DFS that returns what it found | the LCA is where p and q come from different sides | alg43 |
| "serialise", "encode / decode a tree", "columns", "diagonals" | pre-order with null markers / traversal with coordinates | a traversal with nulls is unambiguous | alg45, alg46 |
| "k-th largest", "top k", "k closest" | heap of size k (a min-heap keeps the k largest) | O(n log k); the root is the k-th best | alg47, alg48 |
| "median of a stream" | two heaps (max-heap low half, min-heap high half) | the median sits on the two tops | alg49 |
| "merge k sorted", "smallest of k streams" | heap holding the head of each list | the next output is the smallest head | alg36 |
| "overlapping", "merge ranges", "insert interval" | sort by start, sweep, extend the last kept one | after sorting, an overlap can only be with the last kept interval | alg50, alg51 |
| "minimum rooms / platforms", "most at the same time" | sweep +1 / -1 events, or a heap of end times | the answer is the peak number of active intervals | alg52 |
| "max non-overlapping", "fewest to remove", "minimum arrows" | greedy: sort by **end**, keep what ends first | ending earliest leaves the most room | alg50 (Notes) |
| "intersection of two interval lists" | two pointers; advance the one that ends first | it cannot overlap anything later in the other list | alg53 |
| "islands", "regions", "connected", "flood fill" on a grid | DFS / BFS from each unvisited cell | each cell is visited once | alg54 |
| "which cells can reach the edge / both oceans", "surrounded regions" | search backwards from the border cells, then intersect | one search per border instead of one per cell | alg87 |
| "minimum steps / moves / transformations", every move costs 1 | BFS | the first time BFS reaches a node is along a shortest path | alg58, alg61 |
| "distance to the nearest ...", "minutes until all rot" | multi-source BFS | every source starts in the queue at distance 0 | alg57 |
| "cheapest / fastest path", non-negative weights | Dijkstra (heap) | the popped minimum distance is final | alg59 |
| "prerequisites", "order of tasks", "can all be finished", "build order" | topological sort (Kahn); leftovers mean a cycle | a node is ready once nothing points into it | alg56, alg89 |
| "redundant edge", "are x and y connected", edges arrive one at a time | union-find | near O(1) union and find | alg60 |
| "number of connected components", "is this graph a tree?" | union-find or DFS; a tree has n - 1 edges and is connected | each union that succeeds removes one component | alg88 |
| "copy / clone a graph" | DFS / BFS with an `old -> new` dict | the dict doubles as the visited set | alg55 |
| "all subsets / permutations / combinations", "generate all", "every way to place" | backtracking: choose, recurse, undo | the output is exponential anyway; prune early | alg62 to alg66 |
| "number of ways", "minimum cost", "maximum value", "is it possible", with overlapping choices | dynamic programming | each subproblem is solved once | alg67 to alg75 |
| "longest increasing subsequence" | DP in O(n^2), or patience sorting + `bisect` | `tails[k]` is the smallest end of an increasing run of length k + 1 | alg70 |
| two strings: "common subsequence", "edit distance", "interleave", "match a pattern" | 2-D DP over prefixes | the last characters either match or one of them is dropped | alg71, alg74 |
| "segment into words", "decode ways" | DP over prefixes of the string | `ok[i]` depends only on shorter prefixes | alg72, alg91 |
| "count / longest palindromic substrings" | expand around each of the 2n - 1 centres (or an interval DP table) | every palindrome has a centre; growing stops at the first mismatch | alg90 |
| "subset with sum", "partition into equal halves", "target sum" | 0/1 knapsack on sums | the capacity is the target sum | alg75 |
| "maximum subarray sum / product" | Kadane: best run ending here | extend the run or restart at x | alg76 |
| "can you reach the end", "minimum jumps" | greedy furthest reach | only how far you can get matters, not how | alg77 |
| "prefix", "starts with", "autocomplete", many words against one text or grid | trie | shared prefixes are stored and walked once | alg78, alg65 |
| "rotate / transpose / spiral" a matrix | transpose + reverse, or shrinking boundaries | pure index arithmetic, no extra matrix | alg79, alg80 |
| "set its row and column to zero", in place | mark in row 0 and column 0, one extra flag | the first row and column become free storage | alg92 |
| "appears once, the others twice", "missing number", "count set bits" | XOR, `x & (x - 1)`, DP on `i >> 1` | `a ^ a == 0`; `bits[i] = bits[i >> 1] + (i & 1)` | alg81 |
| "reverse the bits", "add without + or -" | shifts and masks; XOR adds without carries, `(a & b) << 1` is the carry | Python ints are unbounded: mask to 32 bits | alg93 |
| "sparse vectors", mostly zeros | dict of non-zeros; iterate over the smaller one | work proportional to the non-zeros | alg82 |

### 3. What the input looks like

| You are given | First ideas | Watch out for |
|---|---|---|
| an unsorted array | hash map / set, prefix sums, sort first if indices do not matter | sorting loses the original indices: sort `(value, index)` pairs |
| a sorted array (or one you may sort) | two pointers, binary search, merge, greedy | "rotated": one half `[lo, mid]` or `[mid, hi]` is always sorted |
| one string | `Counter` of characters, sliding window, two pointers (palindromes), stack (brackets), DP over prefixes | Unicode vs ASCII, case, spaces; strings are immutable, build with a list |
| two strings or sequences | 2-D DP over prefixes (LCS, edit distance); two pointers for "is a subsequence of" | the sentinel row and column for empty prefixes |
| many words | hash set for lookups, trie for prefixes, canonical keys for grouping | total characters, not word count, is the real n |
| a linked list | dummy head, `prev / cur / nxt`, fast and slow pointers | losing `next` before rewiring; draw the boxes |
| a binary tree | DFS returning a value, bounds passed down, BFS by level | `None` children, recursion depth on a skewed tree |
| a BST | in-order is sorted; walk left or right like binary search | duplicates: ask which side they go |
| a grid / matrix | flood fill (DFS / BFS), multi-source BFS, DP over cells, index algebra | bounds checks; mark cells visited when pushing, not when popping |
| pairs, edges, "a depends on b" | adjacency list, then BFS / DFS / topological sort / union-find / Dijkstra | edge direction; disconnected parts; self-loops |
| intervals `[start, end]` | sort by start (merge) or by end (greedy), sweep +1 / -1 events | do touching endpoints overlap? half-open or closed? |
| a stream, or queries after every element | heap, two heaps, deque, running aggregates | answer per element; you cannot look ahead |
| values in a small range (0..n, 26 letters, digits) | counting array instead of a dict, buckets, bitmask | use the value as an index |
| items with weights and a budget | knapsack DP (0/1 or unbounded) | 0/1: loop the capacity backwards |
| a yes/no check that flips once as a parameter grows | binary search on that parameter | define the search range and the check before coding |
| states and moves (a lock, a puzzle, words one letter apart) | BFS on an implicit graph | generate neighbours on the fly; store visited states as tuples or strings |

### 4. How big n is, and other constraints

CPython does about 10^7 simple operations per second; aim for well under a second.

| Constraint | Target | Usually means |
|---|---|---|
| n <= 10 | O(n! · n) | all permutations, brute force |
| n <= 20 | O(2^n · n) | subsets, backtracking, bitmask DP |
| n <= 500 | O(n^3) | interval DP, Floyd-Warshall, triple loops |
| n <= 5 000 | O(n^2) | 2-D DP, all pairs, DP over two strings |
| n <= 10^6 | O(n log n) or O(n) | sort, heap, binary search, hashing, two pointers, sliding window |
| n or values up to 10^9 and more | O(log n) or O(1) | binary search on the answer, maths |
| "O(1) extra space" | | two pointers, swaps in place, XOR, fast and slow pointers, use the array as its own hash |
| "O(n) without sorting" | | hash set, counting / bucket sort |
| "values between 1 and n" | | index marking (negate `a[v - 1]`), cyclic sort, Floyd on `i -> a[i]` |
| "k is much smaller than n" | | a size-k heap: O(n log k) |
| many queries on fixed data | | precompute: prefix sums, sorted copy + `bisect`, hash index |
| values can be negative | | sliding windows on sums break: prefix sums; Dijkstra breaks: Bellman-Ford |
| "return the answer modulo 10^9 + 7" | | counting DP (the count is huge) |
| "return all ..." | | backtracking; the output size dominates the time |

### 5. Disguises: looks like X, is really Y

| Looks like | Is really | Practise |
|---|---|---|
| "subarray sum equals k" (feels like a sliding window) | prefix sums + hash map, because negatives break the window | alg08 |
| "minimum capacity / speed / days to finish" (feels like greedy or DP) | binary search on the answer + a greedy check | alg29 |
| "word ladder", "open the lock", "minimum gene mutations" | BFS on an implicit graph of states | alg61 |
| "rotting oranges", "distance to the nearest gate" | multi-source BFS | alg57 |
| "Pacific Atlantic water flow", "cells that can escape" | reverse search from the borders (uphill) | alg87 |
| "course schedule", "build order", "alien dictionary" | topological sort | alg56, alg89 |
| "redundant connection", "accounts merge", "number of provinces" | union-find (or DFS components) | alg60, alg88 |
| "k-th smallest in a sorted matrix", "merge k sorted" | heap of frontier candidates | alg36 |
| "max non-overlapping meetings", "minimum arrows to burst balloons" | greedy by earliest end | alg50 (Notes) |
| "jump game", "gas station" | greedy furthest reach (DP works but is slower) | alg77 |
| "house robber", "decode ways", "climbing stairs", "min cost stairs" | 1-D DP with two rolling variables | alg67, alg68, alg91 |
| "partition into equal sums", "target sum with + and -" | 0/1 knapsack over sums | alg75 |
| "can the string be segmented", "concatenated words" | DP over prefixes (+ a trie for many words) | alg72 |
| "largest rectangle in a histogram", "stock span", "daily temperatures" | monotonic stack | alg22 |
| "trapping rain water" | prefix / suffix maxima, or two pointers | alg13 |
| "random pick with weight" | prefix sums + binary search | alg30 |
| "LRU cache" | hash map + doubly linked list | alg35 |
| "find the duplicate in 1..n, O(1) space" | Floyd's cycle detection on `i -> a[i]` | alg33 (Notes) |
| shortest path on a grid with obstacles | BFS; not DP, since paths may go up and left | alg58 |
| number of paths moving only right or down | DP over a DAG; not BFS | alg73 |
| "maximum subarray" | Kadane, a 1-D DP with O(1) state | alg76 |
| "symmetric tree", "same tree", "subtree of another" | a DFS that walks two trees in lock-step | alg86, alg38 (Notes) |

### 6. When two patterns both fit

| Choice | Pick the first when... | ...and the second when |
|---|---|---|
| hash map vs sort + two pointers | you need the original indices, or O(n) time | you need O(1) extra space, or the output must be sorted / deduplicated |
| sliding window vs prefix sums | all values are non-negative (the condition is monotone) | values can be negative, or you count subarrays with an exact sum |
| heap vs sort vs quickselect | k is much smaller than n, or the data is a stream (heap, O(n log k)) | you need everything in order (sort), or one k-th element on a mutable array (quickselect, O(n) average) |
| BFS vs DFS | shortest path in steps, or level by level | any path, components, cycle detection, or less code (iterative DFS for deep inputs) |
| BFS vs Dijkstra | every edge costs the same | weights differ (non-negative); 0/1 weights: deque-based 0-1 BFS |
| union-find vs DFS components | edges arrive one at a time, or "the first edge that closes a cycle" | the graph is fixed and you also need paths or an order |
| greedy vs DP | an exchange argument shows the local choice never hurts | you find a counterexample in two minutes (try coins `[1, 3, 4]`, amount 6) |
| backtracking vs DP | you must list every solution | you only count them or want the best one: memoise the recursion |
| top-down vs bottom-up DP | the recursion is easy to write, or many states are never reached | recursion depth is a problem, or you want to roll the table into O(row) memory |
| recursion vs explicit stack | depth stays small (balanced trees, n <= 1000) | depth can reach 10^4 and more (Python's limit is about 1000) |

## Hashing (alg01 to alg08, alg84)

- **Use it when** the data is unsorted and you keep asking "have I seen x?", "how many x?" or "which group does x
  belong to?": a dict or set answers in O(1) on average and turns an O(n^2) search into one pass. Prefix sums
  are the companion trick for "sum over a contiguous range", including negative values.
- **In real systems:** caches and memoisation, database hash joins and hash indexes, deduplication by content hash
  (pe06), interpreters' symbol tables (Python objects keep their attributes in dicts), event counting in
  analytics, consistent hashing to spread keys over servers, Bloom filters.
- **In ML code:** token-to-id vocabularies, n-gram and label counts, exact and MinHash deduplication of training
  data, feature hashing, caching embeddings by key. Prefix sums give integral images (any box sum in O(1)) and
  cumulative histograms.

```python
def two_sum(nums: list[int], target: int) -> list[int]:
    seen: dict[int, int] = {}                  # value -> index of an EARLIER element
    for i, x in enumerate(nums):
        if target - x in seen:
            return [seen[target - x], i]
        seen[x] = i                            # store after checking, so x does not pair with itself
    return []


def count_subarrays_with_sum(nums: list[int], k: int) -> int:
    count = prefix = 0
    seen = Counter({0: 1})                     # the empty prefix
    for x in nums:
        prefix += x
        count += seen[prefix - k]              # earlier prefixes p with prefix - p == k
        seen[prefix] += 1
    return count


def group_anagrams(words: list[str]) -> list[list[str]]:
    groups: defaultdict[tuple[str, ...], list[str]] = defaultdict(list)
    for w in words:
        groups[tuple(sorted(w))].append(w)     # canonical key; or a 26-count tuple for O(len) keys
    return list(groups.values())
```

Longest consecutive run in O(n): put everything in a set and only start counting at `x` when `x - 1` is absent.
Encode a list of strings (alg84): write `f"{len(s)}#{s}"` for each; the decoder reads digits up to `#`, then
exactly that many characters, so `#` and digits inside the strings are harmless.

## Two pointers (alg09 to alg13)

- **Use it when** the input is sorted (or symmetric) and you are looking at pairs: two indices that only move
  forwards check every useful pair in O(n), because each move rules out a whole row of pairs. Also for in-place
  filtering (a read and a write index) and for merging two sorted sequences.
- **In real systems:** the merge step of merge sort and of external sorts of files too big for memory, sort-merge
  joins in databases, intersecting sorted posting lists in a search engine, quicksort's partition, `diff`-style
  walks over two sorted logs.
- **In ML code:** aligning two timestamped sensor streams (camera and IMU frames) to their nearest partners,
  sweeping sorted scores to build ROC and precision-recall curves (un03), intersecting sorted ranges of
  annotations.

```python
def pair_with_sum(a: list[int], target: int) -> tuple[int, int] | None:   # a is sorted
    lo, hi = 0, len(a) - 1
    while lo < hi:
        s = a[lo] + a[hi]
        if s == target:
            return lo, hi
        if s < target:
            lo += 1                            # need a bigger sum
        else:
            hi -= 1
    return None


def dedupe_sorted_in_place(a: list[int]) -> int:
    w = 0                                      # a[:w] is the answer so far
    for x in a:
        if w == 0 or x != a[w - 1]:
            a[w] = x
            w += 1
    return w
```

3Sum: sort, fix `i`, run `pair_with_sum` on the rest, and skip equal neighbours (`if i > 0 and a[i] == a[i - 1]`)
to avoid duplicate triplets. Container / rain water: move the pointer at the **shorter** side.

## Sliding window (alg14 to alg18)

- **Use it when** the question is about a **contiguous** stretch (subarray, substring, time span) and the
  quantity you track can be updated in O(1) as one element enters and one leaves. The variable-size version
  needs a monotone condition (shrinking a valid window keeps it valid), which is why negative numbers break it.
- **In real systems:** TCP's sliding-window flow control, rate limiters (pe08), rolling metrics on dashboards
  ("errors in the last 5 minutes", rolling p99 latency), windowed aggregates in stream processors, "busiest
  hour" queries over logs.
- **In ML code:** moving averages of the loss, sliding-window (local) attention in long-context transformers,
  convolutions and patch extraction (np06, np15, pt16), chunking long documents with overlap for retrieval,
  frame stacking and n-step returns in RL.

```python
def longest_without_repeats(s: str) -> int:   # variable window: grow right, shrink while INVALID
    count: Counter[str] = Counter()
    best = left = 0
    for right, ch in enumerate(s):
        count[ch] += 1
        while count[ch] > 1:
            count[s[left]] -= 1
            left += 1
        best = max(best, right - left + 1)     # window is valid here
    return best


def shortest_with_sum_at_least(a: list[int], target: int) -> int:   # positives only
    best, left, total = inf, 0, 0
    for right, x in enumerate(a):
        total += x
        while total >= target:                 # shrink while VALID, recording before each shrink
            best = min(best, right - left + 1)
            total -= a[left]
            left += 1
    return 0 if best == inf else best


def max_sum_of_size_k(a: list[int], k: int) -> int:   # fixed window
    window = best = sum(a[:k])
    for i in range(k, len(a)):
        window += a[i] - a[i - k]
        best = max(best, window)
    return best


def window_maxima(a: list[int], k: int) -> list[int]:   # monotonic deque of indices, values decreasing
    dq: deque[int] = deque()
    out = []
    for i, x in enumerate(a):
        while dq and a[dq[-1]] <= x:
            dq.pop()
        dq.append(i)
        if dq[0] <= i - k:
            dq.popleft()                       # front fell out of the window
        if i >= k - 1:
            out.append(a[dq[0]])
    return out
```

Sliding windows need a condition that stays monotone as the window grows (all-positive sums, counts). With negative
numbers, use prefix sums instead.

## Stack (alg19 to alg24)

- **Use it when** the most recent unfinished thing must be finished first: nesting, matching, undo, evaluation
  order. A **monotonic** stack keeps only the candidates that can still be "the next greater element", so each
  element is pushed and popped once.
- **In real systems:** the call stack itself (any recursion can be rewritten with an explicit stack), parsers and
  compilers (bracket and tag matching, operator precedence, the JSON parser in pe11), undo / redo in editors, the
  browser's back button, turning profiler samples into nested calls (pe03), the "stock span" in trading tools.
- **In ML code:** iterative DFS over computation or config graphs, parsing nested configs and expressions,
  matching start / end events in traces to compute time per op.

```python
def valid_brackets(s: str) -> bool:
    match = {")": "(", "]": "[", "}": "{"}
    stack: list[str] = []
    for ch in s:
        if ch in match:
            if not stack or stack.pop() != match[ch]:
                return False
        else:
            stack.append(ch)
    return not stack


def days_until_warmer(temps: list[int]) -> list[int]:   # "next greater element"
    res = [0] * len(temps)
    stack: list[int] = []                      # indices still waiting; their temps are decreasing
    for i, t in enumerate(temps):
        while stack and temps[stack[-1]] < t:
            j = stack.pop()
            res[j] = i - j                     # store temps[i] instead for "next greater value"
        stack.append(i)
    return res
```

RPN: pop `b` then `a` (order matters for `-` and `/`), and truncate division towards zero with `int(a / b)`.
Min stack: push `(x, min(x, current_min))` pairs.

## Binary search (alg25 to alg30)

- **Use it when** the data is sorted, or when a yes/no question about a number flips exactly once (False ... False
  True ... True): then O(log n) checks find the boundary. "Binary search on the answer" applies to any "smallest X
  such that check(X)" with a cheap, monotone check, even when nothing in the input is sorted.
- **In real systems:** database indexes (B-trees generalise it to many keys per node), `git bisect` to find the
  commit that broke a test, finding the largest load a service sustains, looking up the version or snapshot that
  was current at time t, `bisect` for percentile and bucket lookups.
- **In ML code:** inverse-CDF sampling with `searchsorted` (alg30, np18), bucketing values (`torch.bucketize`),
  finding the largest batch size that fits in memory, picking a threshold that hits a target false-positive rate
  (un03), t-SNE's per-point search for the bandwidth that matches the perplexity.

```python
def first_true(lo: int, hi: int, ok) -> int:
    """Smallest x in [lo, hi) with ok(x) True, or hi if none. ok must be False...False True...True."""
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid                           # mid might be the answer: keep it
        else:
            lo = mid + 1
    return lo


def lower_bound(a: list[int], x: int) -> int:  # same as bisect_left(a, x)
    return first_true(0, len(a), lambda i: a[i] >= x)


def min_eating_speed(piles: list[int], h: int) -> int:   # binary search on the ANSWER (alg29)
    return first_true(1, max(piles) + 1, lambda k: sum(-(-p // k) for p in piles) <= h)


def index_of(a: list[int], x: int) -> int:     # exact match, closed interval
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] == x:
            return mid
        if a[mid] < x:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1
```

- Last position of `x`: `first_true(0, n, lambda i: a[i] > x) - 1`.
- Rotated array: one half `[lo, mid]` is always sorted; check whether the target lies inside it.
- Weighted random pick: `prefix = list(accumulate(w))`, then `bisect_right(prefix, random.random() * prefix[-1])`
  (or `bisect_right(prefix, random.randrange(prefix[-1]))` for integer weights).

## Linked lists (alg31 to alg36, alg85)

- **Use it when** you need O(1) insertion or removal next to a node you already hold, and order matters (but
  random access does not). In interviews they mostly test careful pointer rewiring: dummy heads, `prev / cur /
  nxt`, and fast and slow pointers for middles and cycles.
- **In real systems:** LRU caches (a hash map plus a doubly linked list; `OrderedDict` works this way), free lists
  in memory allocators and process lists in OS kernels, chaining inside hash tables, undo histories, the blocks
  of `collections.deque`. Floyd's cycle detection finds loops in any iterated function.
- **In ML code:** rarely by name, but the LRU pattern appears in every cache of decoded samples, embeddings or
  compiled kernels.

```python
from dataclasses import dataclass


@dataclass(eq=False)
class ListNode:
    val: int
    next: ListNode | None = None


def reverse(head: ListNode | None) -> ListNode | None:
    prev, cur = None, head
    while cur:
        nxt = cur.next                         # save before overwriting
        cur.next = prev
        prev, cur = cur, nxt
    return prev


def middle(head: ListNode | None) -> ListNode | None:   # second middle for even lengths
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    return slow


def has_cycle(head: ListNode | None) -> bool:
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
        if slow is fast:
            return True
    return False


def merge_sorted(a: ListNode | None, b: ListNode | None) -> ListNode | None:
    dummy = tail = ListNode(0)                 # a dummy head removes the "empty result" special case
    while a and b:
        if a.val <= b.val:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b
    return dummy.next


def remove_nth_from_end(head: ListNode | None, n: int) -> ListNode | None:
    dummy = ListNode(0, head)
    lead = trail = dummy
    for _ in range(n + 1):                     # gap of n nodes between trail and lead
        lead = lead.next
    while lead:
        lead, trail = lead.next, trail.next
    trail.next = trail.next.next
    return dummy.next
```

LRU cache: `OrderedDict` with `move_to_end` / `popitem(last=False)`, or a dict plus a doubly linked list with
sentinel head and tail nodes. Reorder L0, Ln, L1, Ln-1, ... (alg85): `middle`, cut after it, `reverse` the second
half, then merge the two halves alternately.

## Trees (alg37 to alg46, alg86)

- **Use it when** the data is hierarchical. Decide the traversal first: post-order DFS when a node's answer
  combines its children's answers (height, diameter, sums), pre-order when constraints flow down (BST bounds,
  depth), BFS when the question is about levels. A BST adds "in-order is sorted" and O(log n) search if balanced.
- **In real systems:** file systems, the HTML DOM, abstract syntax trees in compilers and linters, B-tree indexes
  in databases, sorted maps (balanced BSTs), k-d trees and quadtrees for spatial queries, Merkle trees in git and
  blockchains, org charts and category taxonomies, nested JSON.
- **In ML code:** decision trees, random forests and gradient boosting, k-d and ball trees for nearest neighbours,
  hierarchical clustering, Monte Carlo tree search in game-playing and planning agents, parse trees in NLP,
  nested configs and model `named_modules()` trees.

```python
@dataclass(eq=False)
class TreeNode:
    val: int
    left: TreeNode | None = None
    right: TreeNode | None = None


def height(node: TreeNode | None) -> int:      # post-order: children first, then combine
    if node is None:
        return 0
    return 1 + max(height(node.left), height(node.right))


def levels(root: TreeNode | None) -> list[list[int]]:   # BFS by level
    if root is None:
        return []
    out, q = [], deque([root])
    while q:
        level = []
        for _ in range(len(q)):                # exactly the nodes of this level
            node = q.popleft()
            level.append(node.val)
            if node.left:
                q.append(node.left)
            if node.right:
                q.append(node.right)
        out.append(level)
    return out


def is_bst(node: TreeNode | None, lo: float = -inf, hi: float = inf) -> bool:   # pre-order: pass bounds down
    if node is None:
        return True
    if not lo < node.val < hi:
        return False
    return is_bst(node.left, lo, node.val) and is_bst(node.right, node.val, hi)


def inorder(root: TreeNode | None):            # iterative; sorted order for a BST (k-th smallest: stop at k)
    stack, node = [], root
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        yield node.val
        node = node.right


def lowest_common_ancestor(root, p, q):        # p and q are nodes of this binary tree
    if root is None or root is p or root is q:
        return root
    left = lowest_common_ancestor(root.left, p, q)
    right = lowest_common_ancestor(root.right, p, q)
    return root if left and right else left or right
```

Diameter / max path sum: return the best **one-sided** path to the parent, update a `nonlocal best` with the
two-sided path through the node. Right side view: last value of each level in `levels`.

## Heaps (alg47 to alg49)

- **Use it when** you repeatedly need the smallest (or largest) item while items keep arriving: "top k", "k-th",
  "next event", "merge sorted streams", "median so far". A heap gives O(1) peek and O(log n) push and pop; a
  size-k heap answers top-k in O(n log k).
- **In real systems:** job schedulers and priority queues, timers in event loops (asyncio keeps a heap of
  deadlines), Dijkstra and A* in route planners, k-way merges in external sorting and log-structured databases,
  leaderboards, Huffman coding.
- **In ML code:** beam search (ar19) and top-k sampling (ar10), keeping the k nearest neighbours of a query, A*
  and Dijkstra in robot motion planning, keeping the best checkpoints or trials in a hyperparameter search,
  streaming quantiles of a metric.

```python
def k_largest(nums: list[int], k: int) -> list[int]:   # O(n log k): min-heap of the k best so far
    h: list[int] = []
    for x in nums:
        heapq.heappush(h, x)
        if len(h) > k:
            heapq.heappop(h)                   # drop the smallest; h[0] is the k-th largest
    return sorted(h, reverse=True)


def merge_k_sorted(lists: list[list[int]]) -> list[int]:
    h = [(lst[0], i, 0) for i, lst in enumerate(lists) if lst]   # (value, list id, position): ids break ties
    heapq.heapify(h)
    out = []
    while h:
        x, i, j = heapq.heappop(h)
        out.append(x)
        if j + 1 < len(lists[i]):
            heapq.heappush(h, (lists[i][j + 1], i, j + 1))
    return out


class RunningMedian:                           # two heaps around the middle
    def __init__(self) -> None:
        self.lo: list[int] = []                # max-heap (negated): the smaller half
        self.hi: list[int] = []                # min-heap: the larger half

    def add(self, x: int) -> None:
        heapq.heappush(self.lo, -x)
        heapq.heappush(self.hi, -heapq.heappop(self.lo))         # largest of lo moves to hi
        if len(self.hi) > len(self.lo):
            heapq.heappush(self.lo, -heapq.heappop(self.hi))     # rebalance: len(lo) >= len(hi)

    def median(self) -> float:
        if len(self.lo) > len(self.hi):
            return -self.lo[0]
        return (-self.lo[0] + self.hi[0]) / 2
```

## Intervals (alg50 to alg53)

- **Use it when** the input is ranges (time slots, positions, versions) and the question is about overlap,
  coverage or concurrency. Sort first: by start to merge, by end to keep the most non-overlapping ones; or turn
  every interval into a +1 and a -1 event and sweep to find the peak overlap.
- **In real systems:** calendars (free / busy, meeting rooms), booking systems (hotel rooms, servers, GPUs),
  merging IP ranges and firewall rules, genome annotation tools, video and audio editing timelines, coalescing
  free blocks in memory allocators.
- **In ML code:** merging overlapping predicted spans (named entities, speech or voice-activity segments),
  temporal non-maximum suppression in action detection, packing variable-length sequences into fixed-length
  batches, scheduling jobs on a GPU cluster.

```python
def merge_intervals(intervals: list[list[int]]) -> list[list[int]]:
    out: list[list[int]] = []
    for start, end in sorted(intervals):
        if out and start <= out[-1][1]:        # overlaps (touching counts; use < if it should not)
            out[-1][1] = max(out[-1][1], end)
        else:
            out.append([start, end])
    return out


def rooms_needed(intervals: list[list[int]]) -> int:   # half-open [start, end)
    events = sorted([(s, 1) for s, _ in intervals] + [(e, -1) for _, e in intervals])
    current = best = 0
    for _, delta in events:                    # at equal times, -1 sorts first: an end frees the room
        current += delta
        best = max(best, current)
    return best


def intersections(a: list[list[int]], b: list[list[int]]) -> list[list[int]]:   # two sorted lists
    i = j = 0
    out = []
    while i < len(a) and j < len(b):
        lo, hi = max(a[i][0], b[j][0]), min(a[i][1], b[j][1])
        if lo <= hi:
            out.append([lo, hi])
        if a[i][1] < b[j][1]:                  # advance the one that ends first
            i += 1
        else:
            j += 1
    return out
```

## Graphs (alg54 to alg61, alg87 to alg89)

- **Use it when** things are related to other things: explicit edges, grid cells with neighbours, or states and the
  moves between them (an implicit graph). Then pick the tool: BFS for fewest steps, DFS for reachability and
  components, topological sort for dependency order, Dijkstra for weighted shortest paths, union-find for
  connectivity as edges arrive.
- **In real systems:** maps and navigation (Dijkstra, A*), "people you may know" (BFS over friends), package
  managers and build systems (topological sort of dependencies, pe09), web crawlers (BFS over links, pe07),
  network routing protocols, garbage collectors (marking everything reachable from the roots), deadlock detection
  (a cycle in a wait-for graph), the paint-bucket tool (flood fill), spreadsheet recalculation order.
- **In ML code:** autograd runs the backward pass over the computation graph in reverse topological order; graph
  neural networks pass messages along edges (a `scatter_add` per layer); counting connected components in
  segmentation masks; motion planning on roadmaps; clustering near-duplicates with union-find over a similarity
  graph.

```python
def adjacency(edges: list[tuple[int, int]], directed: bool = False) -> defaultdict[int, list[int]]:
    adj: defaultdict[int, list[int]] = defaultdict(list)
    for u, v in edges:
        adj[u].append(v)
        if not directed:
            adj[v].append(u)
    return adj


def bfs_distances(adj, sources) -> dict:       # unweighted shortest paths; several sources = multi-source BFS
    dist = {s: 0 for s in sources}
    q = deque(sources)
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in dist:                  # mark when PUSHING, or nodes get queued many times
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def count_islands(grid: list[list[str]]) -> int:   # iterative DFS: no recursion limit on big grids
    R, C = len(grid), len(grid[0])
    seen: set[tuple[int, int]] = set()
    count = 0
    for r in range(R):
        for c in range(C):
            if grid[r][c] != "1" or (r, c) in seen:
                continue
            count += 1
            seen.add((r, c))
            stack = [(r, c)]
            while stack:
                i, j = stack.pop()
                for ni, nj in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                    if 0 <= ni < R and 0 <= nj < C and grid[ni][nj] == "1" and (ni, nj) not in seen:
                        seen.add((ni, nj))
                        stack.append((ni, nj))
    return count


def topo_order(n: int, edges: list[tuple[int, int]]) -> list[int]:   # Kahn; edge (u, v) = u before v
    adj: list[list[int]] = [[] for _ in range(n)]
    indeg = [0] * n
    for u, v in edges:
        adj[u].append(v)
        indeg[v] += 1
    q = deque(i for i in range(n) if indeg[i] == 0)
    order = []
    while q:
        u = q.popleft()
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return order if len(order) == n else []    # shorter means a cycle


def dijkstra(adj, src) -> dict:                # adj[u] = [(v, weight), ...], weights >= 0
    dist = {src: 0}
    h = [(0, src)]
    while h:
        d, u = heapq.heappop(h)
        if d > dist[u]:
            continue                           # stale entry: u was already settled with a shorter d
        for v, w in adj[u]:
            nd = d + w
            if nd < dist.get(v, inf):
                dist[v] = nd
                heapq.heappush(h, (nd, v))
    return dist


class DSU:                                     # union-find with path halving and union by size
    def __init__(self, n: int) -> None:
        self.parent = list(range(n))
        self.size = [1] * n
        self.components = n

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> bool:   # False if already connected (that edge closes a cycle)
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.components -= 1
        return True
```

- Course schedule: prerequisite `[a, b]` usually means **b before a**, so the edge is `(b, a)`.
- Cycle detection with DFS on a directed graph needs three colours (unvisited, on the stack, done), not a seen set.
- Word ladder: BFS over words; generate neighbours by wildcard patterns (`h*t`) built once.
- Clone a graph: a dict `old -> new` doubles as the visited set.
- Pacific Atlantic (alg87): BFS from each ocean's border cells moving **uphill** (`>=`), then intersect the sets.
- Valid tree (alg88): exactly `n - 1` edges and every `union` succeeds (or one BFS reaches all n nodes).
- Alien dictionary (alg89): for each adjacent pair of words only the **first** differing letter gives an edge;
  a word followed by its own proper prefix (`"abc"`, `"ab"`) is invalid; then `topo_order` over the letters.

## Backtracking (alg62 to alg66)

- **Use it when** you must list **every** solution, or search a space of choices under constraints: build a
  candidate one choice at a time, recurse, undo the choice, and prune branches that cannot succeed. It is
  exponential by nature, so it fits small inputs (n <= 20) or problems whose output is itself exponential.
- **In real systems:** Sudoku, crossword and N-queens solvers, SAT and constraint solvers (backtracking plus
  propagation), backtracking regex engines, product configurators ("which option combinations are valid?"),
  Prolog, generating combinatorial test cases.
- **In ML code:** constrained decoding (only emit tokens that keep the output valid under a grammar), program
  synthesis and theorem-proving search, enumerating small discrete hyperparameter or architecture spaces with
  pruning.

```python
def subsets(nums: list[int]) -> list[list[int]]:
    out, path = [], []

    def bt(i: int) -> None:
        if i == len(nums):
            out.append(path[:])                # copy! path keeps changing
            return
        path.append(nums[i])                   # take nums[i]
        bt(i + 1)
        path.pop()                             # undo
        bt(i + 1)                              # skip nums[i]

    bt(0)
    return out


def permutations(nums: list[int]) -> list[list[int]]:
    out, path, used = [], [], [False] * len(nums)

    def bt() -> None:
        if len(path) == len(nums):
            out.append(path[:])
            return
        for i, x in enumerate(nums):
            if used[i]:
                continue
            used[i] = True
            path.append(x)
            bt()
            path.pop()
            used[i] = False

    bt()
    return out


def combination_sum(candidates: list[int], target: int) -> list[list[int]]:
    out, path = [], []
    cands = sorted(candidates)

    def bt(start: int, remaining: int) -> None:
        if remaining == 0:
            out.append(path[:])
            return
        for i in range(start, len(cands)):     # start index: each combination once, in one order
            if cands[i] > remaining:
                break                          # sorted, so every later candidate is too big
            path.append(cands[i])
            bt(i, remaining - cands[i])        # i: reuse allowed; i + 1: each item at most once
            path.pop()

    bt(0, target)
    return out
```

Duplicates in the input: sort, then `if i > start and cands[i] == cands[i - 1]: continue`. Word search on a grid:
mark the cell (`board[r][c] = "#"`), recurse into the four neighbours, restore it.

## Dynamic programming (alg67 to alg75, alg90, alg91)

- **Use it when** the problem asks for a count, a best value or a yes/no over a sequence of choices, and the same
  subproblem would be solved again and again (overlapping subproblems), and the best answer is built from best
  answers to smaller parts (optimal substructure). If you can write the brute-force recursion, memoise it.
- **In real systems:** `diff` and spell checkers (LCS, edit distance), DNA and protein alignment, line breaking in
  text layout, shortest paths with negative edges (Bellman-Ford) and all-pairs (Floyd-Warshall), budget and
  resource allocation (knapsack), compilers choosing instructions or the order of a chain of matrix products.
- **In ML code:** Viterbi decoding for HMMs and CRFs, the CTC loss (a forward-backward DP), dynamic time warping
  for time series, value iteration and the Bellman equation in RL (rl02), GAE as a backward recursion (rl01),
  choosing the contraction order of a big `einsum`.

Say the four decisions before coding: **state**, **transition**, **base cases**, **answer** (and loop order).

```python
def climb(n: int) -> int:                      # top-down: plain recursion + @cache
    @cache
    def ways(i: int) -> int:
        if i <= 1:
            return 1
        return ways(i - 1) + ways(i - 2)
    return ways(n)


def rob(nums: list[int]) -> int:               # 1-D with two rolling variables
    best = prev = 0                            # best for nums[:i] / best for nums[:i-1]
    for x in nums:
        best, prev = max(best, prev + x), best # skip x, or take x on top of the best without its neighbour
    return best


def lcs(a: str, b: str) -> int:                # 2-D with a sentinel row and column of zeros
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[-1][-1]


def edit_distance(a: str, b: str) -> int:
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i                           # delete everything
    for j in range(n + 1):
        dp[0][j] = j                           # insert everything
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])   # delete, insert, replace
    return dp[m][n]


def knapsack_01(weights: list[int], values: list[int], capacity: int) -> int:
    dp = [0] * (capacity + 1)
    for w, v in zip(weights, values):
        for c in range(capacity, w - 1, -1):   # BACKWARDS: each item used at most once
            dp[c] = max(dp[c], dp[c - w] + v)
    return dp[capacity]


def min_coins(coins: list[int], amount: int) -> int:   # unbounded: forwards
    dp = [0] + [inf] * amount
    for c in range(1, amount + 1):
        for coin in coins:
            if coin <= c:
                dp[c] = min(dp[c], dp[c - coin] + 1)
    return -1 if dp[amount] == inf else dp[amount]


def count_coin_combinations(coins: list[int], amount: int) -> int:
    dp = [1] + [0] * amount
    for coin in coins:                         # coins OUTER: combinations; amounts outer: ordered sequences
        for c in range(coin, amount + 1):
            dp[c] += dp[c - coin]
    return dp[amount]


def lis_length(nums: list[int]) -> int:        # O(n log n) patience sorting
    tails: list[int] = []                      # tails[k] = smallest tail of an increasing run of length k + 1
    for x in nums:
        i = bisect_left(tails, x)              # bisect_right for non-decreasing runs
        if i == len(tails):
            tails.append(x)
        else:
            tails[i] = x
    return len(tails)


def word_break(s: str, words: list[str]) -> bool:
    vocab = set(words)
    ok = [True] + [False] * len(s)             # ok[i]: s[:i] can be segmented
    for i in range(1, len(s) + 1):
        ok[i] = any(ok[j] and s[j:i] in vocab for j in range(i))
    return ok[-1]


def count_palindromic_substrings(s: str) -> int:   # expand around the 2n - 1 centres: O(n^2) time, O(1) space
    count = 0
    for centre in range(2 * len(s) - 1):
        lo, hi = centre // 2, (centre + 1) // 2      # odd-length centre: lo == hi; even-length: hi == lo + 1
        while lo >= 0 and hi < len(s) and s[lo] == s[hi]:
            count += 1                              # s[lo:hi + 1] is a palindrome; track the longest here too
            lo, hi = lo - 1, hi + 1
    return count
```

| State shape | Examples |
|---|---|
| `dp[i]`: best for prefix `i` | climbing stairs, house robber, word break, LIS (O(n^2) version) |
| `dp[i][j]`: prefixes of two strings | LCS, edit distance, regex / wildcard matching |
| `dp[r][c]`: grid cell | unique paths, minimum path sum |
| `dp[c]`: capacity or amount | knapsack, coin change, partition equal subset sum |
| `dp[i][j]`: interval `i..j` | palindromic substrings (alg90), burst balloons, matrix-chain |
| `dp[mask]`: subset of n <= 20 items | travelling salesman, assignment |

Partition equal subset sum = 0/1 knapsack on booleans with capacity `sum // 2` (odd sum: impossible).
Decode ways (alg91) is `climb` with checks: one digit counts if it is not `0`, two digits if they read 10 to 26.

## Greedy, trie, matrix, bits (alg76 to alg83, alg92, alg93)

- **Greedy, use it when** a local choice can be proven never to hurt (an exchange argument: swapping it into any
  optimal solution keeps it optimal). Real systems: Huffman coding, minimum spanning trees (Kruskal, Prim),
  interval scheduling, change-making with standard coins. ML: greedy decoding, BPE merges (ar18), non-maximum
  suppression (np16), forward feature selection.
- **Trie, use it when** you look things up by prefix, or match many words against one text or grid. Real systems:
  autocomplete, spell checkers, longest-prefix matching in IP routing, word games. ML: longest-match tokenisers,
  constrained decoding to a fixed set of names, prefix trees that share the KV cache of common prompt prefixes
  in LLM servers.
- **Matrix traversal, use it when** the task is index arithmetic on a grid (rotate, transpose, spiral, diagonals).
  Real systems: image rotation, game boards, printing tables. ML: reshapes and transposes of tensors are the same
  index algebra (pt02).
- **Bits, use it when** values are small sets (a mask per subset, n <= 20), or XOR cancels pairs. Real systems: Unix
  permission flags, feature flags, bitmap indexes in databases, Bloom filters, subnet masks, checksums, chess
  bitboards. ML: packing low-bit quantised weights into bytes, binary hash codes compared by Hamming distance
  (popcount), subset enumeration in bitmask DP.

```python
def max_subarray(nums: list[int]) -> int:      # Kadane
    best = cur = nums[0]
    for x in nums[1:]:
        cur = max(x, cur + x)                  # extend, or start again at x
        best = max(best, cur)
    return best


def can_jump(nums: list[int]) -> bool:         # greedy: furthest reachable index
    reach = 0
    for i, step in enumerate(nums):
        if i > reach:
            return False
        reach = max(reach, i + step)
    return True


class Trie:
    END = "$"

    def __init__(self) -> None:
        self.root: dict = {}

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node[self.END] = True

    def _walk(self, s: str) -> dict | None:
        node = self.root
        for ch in s:
            if ch not in node:
                return None
            node = node[ch]
        return node

    def search(self, word: str) -> bool:
        node = self._walk(word)
        return node is not None and self.END in node

    def starts_with(self, prefix: str) -> bool:
        return self._walk(prefix) is not None


def rotate_in_place(m: list[list[int]]) -> None:   # 90 degrees clockwise = transpose, then reverse each row
    n = len(m)
    for i in range(n):
        for j in range(i + 1, n):
            m[i][j], m[j][i] = m[j][i], m[i][j]
    for row in m:
        row.reverse()


def spiral(m: list[list[int]]) -> list[int]:
    out: list[int] = []
    top, bottom, left, right = 0, len(m) - 1, 0, len(m[0]) - 1
    while top <= bottom and left <= right:
        out += m[top][left:right + 1]
        top += 1
        out += [m[r][right] for r in range(top, bottom + 1)]
        right -= 1
        if top <= bottom:
            out += m[bottom][left:right + 1][::-1]
            bottom -= 1
        if left <= right:
            out += [m[r][left] for r in range(bottom, top - 1, -1)]
            left += 1
    return out


def count_bits(n: int) -> list[int]:           # popcount of 0..n in O(n)
    bits = [0] * (n + 1)
    for i in range(1, n + 1):
        bits[i] = bits[i >> 1] + (i & 1)
    return bits
```

| Bit trick | Code |
|---|---|
| the element that appears once (others twice) | `functools.reduce(operator.xor, nums)` |
| power of two | `x > 0 and x & (x - 1) == 0` |
| lowest set bit / clear it | `x & -x` / `x & (x - 1)` |
| test, set, clear bit i | `x >> i & 1`, `x \| 1 << i`, `x & ~(1 << i)` |
| all subsets of n items | `for mask in range(1 << n)` |
| sub-masks of `mask` | `sub = mask` then `sub = (sub - 1) & mask` until 0 |
| reverse 32 bits | `int(f"{n:032b}"[::-1], 2)`, or shift bits out of `n` into `out` 32 times |
| add without `+` (32-bit) | `while b: a, b = (a ^ b) & M, ((a & b) << 1) & M` with `M = 0xFFFFFFFF`; signed: `a if a < 2**31 else ~(a ^ M)` |

Sparse vectors: store `{index: value}` for non-zeros and iterate over the smaller dict. Set matrix zeroes in O(1)
space (alg92): record zero rows and columns in row 0 and column 0 (one flag for column 0), fill the inner cells,
then row 0 and column 0 last.

## Edge cases to try before saying "done"

- empty input, one element, two elements;
- all equal, all distinct, already sorted, reverse sorted;
- negatives, zeros, the largest values allowed;
- no valid answer (what should you return?), several valid answers (does the order matter?);
- for strings: empty string, one character, all the same character, case and spaces;
- for graphs: disconnected components, self-loops, cycles, a single node;
- for trees: `None`, a single node, a path-shaped (skewed) tree.

## Stuck? Ask these in order

1. What does brute force repeat? Can a hash map, sorting or a running aggregate remove that work?
2. Is the input sorted, or can I sort it without losing what I need?
3. Is the answer monotone in some parameter (binary search on the answer)?
4. Would the answer for a prefix (or a smaller n) help compute the next one (DP)?
5. Is this a graph in disguise (states as nodes, moves as edges)?
6. Can I solve the special case (k = 1, all positive, n tiny) first and generalise?
