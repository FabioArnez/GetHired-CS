# Arrays and hashing

**The idea:** spend O(n) memory on a hash map or set so that "have I seen X?", "how many X?" and "where is
X?" cost O(1) instead of a scan. This is the most common way to turn an O(n^2) brute force into O(n).

## How to recognise it

- The brute force has an **inner loop that searches** for something (a complement, a duplicate, a match).
- The problem talks about **counts, frequencies, duplicates, anagrams, groups**.
- You need O(n) on **unsorted** input (if it is sorted, also consider two pointers: `02_two_pointers`).
- "Sum of a contiguous range equals k" with negative numbers: **prefix sums + a hash map**.

Ask yourself: *what would I look up if lookups were free?* That thing becomes the key.

## Templates

```python
# 1. Seen-set: stop at the first repeat
seen = set()
for x in nums:
    if x in seen:
        return True
    seen.add(x)

# 2. Complement map: "does an earlier element complete this one?"   (alg01)
index_of = {}
for j, x in enumerate(nums):
    if target - x in index_of:          # look up BEFORE inserting: never pair x with itself
        return [index_of[target - x], j]
    index_of[x] = j

# 3. Counting
from collections import Counter
counts = Counter(nums)                  # or a 26-slot list for lowercase letters: counts[ord(ch) - ord('a')]

# 4. Group by a canonical key                                        (alg04)
from collections import defaultdict
groups = defaultdict(list)
for w in words:
    groups["".join(sorted(w))].append(w)    # the key must be hashable: str or tuple, never list

# 5. Prefix sums + counts of earlier prefixes                        (alg08)
seen = defaultdict(int)
seen[0] = 1                             # the empty prefix
total = count = 0
for x in nums:
    total += x
    count += seen[total - k]            # earlier prefixes P with total - P == k
    seen[total] += 1

# 6. Bucket by count (counts are integers in 1..n)                   (alg05)
buckets = [[] for _ in range(len(nums) + 1)]
for value, c in counts.items():
    buckets[c].append(value)
```

## Common bugs

- **Inserting before checking** in the complement map: an element pairs with itself (`[3]`, target 6).
- **Unhashable keys**: `d[[1, 2]]` raises `TypeError`. Use `tuple(...)` or a string.
- **Forgetting the empty prefix** (`seen[0] = 1`) in prefix-sum counting: misses slices that start at index 0.
- **Keying by `set(word)`** for anagrams: loses the counts (`"aab"` and `"abb"` collide).
- **Relying on `Counter.most_common` for ties**: equal counts come out in first-seen order.
- **Iterating over the list instead of the set** when duplicates exist: repeats work (the O(n^2) trap in alg07).
- **Reading a `defaultdict` to check membership** (`if d[k]:`) inserts `k`. Use `k in d`.
- **Mutating the input** (for example sorting it in place) when the problem did not allow it.

## Complexity notes

Hash operations are O(1) **on average**; the worst case is O(n) with many collisions. Say "average" once and
move on unless asked. Space is O(n) for the map, O(k) when keys come from a fixed alphabet of size k (26
letters: O(1)). When memory is the constraint, the usual alternative is to **sort** (O(n log n) time,
O(1) extra) and scan neighbours.

## Exercises (easiest first)

| id | Title | Difficulty | Target |
|---|---|---|---|
| alg02 | Contains Duplicate | easy | 10 min |
| alg03 | Valid Anagram | easy | 10 min |
| alg01 | Two Sum | easy | 15 min |
| alg04 | Group Anagrams | medium | 20 min |
| alg05 | Top K Frequent Elements | medium | 20 min |
| alg06 | Product of Array Except Self | medium | 20 min |
| alg07 | Longest Consecutive Sequence | medium | 25 min |
| alg08 | Subarray Sum Equals K | medium | 25 min |
| alg84 | Encode and Decode a List of Strings | medium | 15 min |

Warm-ups that feed into this group: py01 (Counter), py02 (defaultdict grouping), py04 (prefix sums),
py13 (set vs list membership). alg06 is the odd one out (prefix/suffix products, no hashing), included
here because it is the same "precompute so you don't repeat work" idea; it leads to alg13. alg84 is
about strings rather than hashing: it trains designing an unambiguous format (length-prefixed framing),
the same idea as alg46's tree serialisation.
