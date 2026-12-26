+++
id = "cpp2"
title = "Pointers, numbers and undefined behaviour"
minutes = 40
tier = "core"
requires = ["cpp1"]
leads_to = ["alg33", "alg25"]
summary = "Follow pointers safely, choose the right integer type, and know what C++ does not check for you."
+++

**After this lesson you can** walk along linked nodes without following a null pointer, say when an `int` is too
small, and name the mistakes that C++ does not report.

## Start with a guess

::: predict
`ListNode` has two fields, `val` and `next`, and a constructor `ListNode(val, next)`. `show(p)` prints the values from
`p` on, in the form `1 -> 2 -> nullptr`. What does this print?

```cpp
int main() {
    ListNode* a = new ListNode(1);
    ListNode* b = a;
    b->val = 7;
    a->next = new ListNode(2);
    cout << show(b) << "\n";
}
```

There is one first node, and both pointers hold its address. `b = a` copies the address, not the node. So `b` sees the
new value and the new neighbour.
:::

## Pointers

A pointer holds the address of an object, or `nullptr` for "nothing". `p->val` means `(*p).val`: go to the object, then
take the field. Lists and trees in interviews are built from them:

```cpp part
struct ListNode {
    int val;
    ListNode* next;
};
```

Before every `->` ask: can this pointer be null here? The order of a condition matters, because `&&` stops at the first
part that is false.

::: quiz
You want to stop at the last node of a list that may be empty. Which loop is safe for an empty list, and stops on the
last node otherwise?

- [ ] `while (p->next) p = p->next;` :: Try it with an empty list: `p` is null before the first round.
- [ ] `while (p->next && p) p = p->next;` :: Both checks are there. Which one runs first when `p` is null?
- [x] `while (p && p->next) p = p->next;` :: Yes. `p` is checked first, and `p->next` is only read when there is a node.
- [ ] `while (p) p = p->next;` :: This is safe, but look at where `p` ends: one step too far.
:::

**Who frees the nodes?** What you create with `new` lives until somebody calls `delete`. Interview code usually ignores
this, and the gym does too. Say one sentence about it: "in production I would use `unique_ptr`, or an object that owns
all nodes". For your own classes, use containers and `unique_ptr` from the start, and you never write `delete`.

## References and pointers that go stale

A vector keeps its elements in one block of memory. When the block is full, `push_back` moves everything to a larger
one. Every pointer, reference and iterator into the old block is then useless.

```cpp part
int& first = v[0];
v.push_back(4);   // may move all elements
first = 1;        // undefined: first may refer to memory that was given back
```

So take an index instead of a reference when the vector may grow, and do not `push_back` or `erase` in a loop
`for (int x : v)` over the same vector. `unordered_map` keeps references to its elements valid, but its iterators
become invalid when it grows.

## Numbers have a size

| type | bits | range |
|---|---|---|
| `int` | 32 | about ±2.1 * 10^9 |
| `long long` | 64 | about ±9.2 * 10^18 |
| `size_t`, the type of `v.size()` | 64 | 0 to 1.8 * 10^19, never negative |

Read the constraints of a problem with this table next to you. Up to 10^5 values of up to 10^9 add up to 10^14: the sum
needs `long long`, although every value fits in an `int`.

The type of the **operands** decides how a calculation is done, not the variable that receives the result:

```cpp part
long long area = width * height;        // int * int: overflows first, is widened afterwards
long long area = 1LL * width * height;  // computed in 64 bits
```

::: quiz
`lo` and `hi` are of type `int` and can be as large as 2 * 10^9. Which line computes the middle without overflow?

- [ ] `int mid = (lo + hi) / 2;` :: What is the largest value that `lo + hi` can reach before the division?
- [ ] `long long mid = (lo + hi) / 2;` :: The variable is large enough. In which type is the sum computed?
- [x] `int mid = lo + (hi - lo) / 2;` :: Right. The difference of two values in range fits, and so does every step after it.
- [ ] `int mid = lo / 2 + hi / 2;` :: No overflow here, but try `lo = 3`, `hi = 5`: each division drops a half.
:::

### The trap of `size()`

::: predict
`size()` returns an unsigned number, which cannot be negative. `true` is printed as 1 and `false` as 0. What does this
print?

```cpp
int main() {
    vector<int> empty;
    cout << (empty.size() - 1 > 100) << "\n";
    cout << (ssize(empty) - 1 > 100) << "\n";
}
```

0 - 1 does not exist for an unsigned type: it wraps around to the largest value, 18446744073709551615. A loop
`for (int i = 0; i < v.size() - 1; ++i)` therefore runs off the end of an empty vector. `ssize(v)` (C++20) gives a
signed number, and so does `(int)v.size()`.
:::

::: predict
Division of integers. What does this print?

```cpp
int main() {
    cout << 7 / 2 << " " << -7 / 2 << " " << -7 % 2 << "\n";
}
```

C++ cuts off the fraction, so it rounds towards zero, and the remainder has the sign of the left number. Python rounds
down instead: there `-7 // 2` is -4 and `-7 % 2` is 1. When you need a remainder from 0 to m - 1, write
`((x % m) + m) % m`.
:::

## Undefined behaviour

For some mistakes the C++ standard promises nothing: an index outside a vector (`v[i]`), a null or stale pointer, an
overflow of a signed integer, a variable that was never set, a function that ends without its `return`. The program
may crash, print nonsense, or work on your computer and fail on another one.

The gym compiles your code so that most of these stop the program, and the message names the line where it can. Try it:

```cpp run
int main() {
    vector<int> v{1, 2, 3};
    cout << "the sum is ";
    int sum = 0;
    for (int i = 0; i < ssize(v); ++i) sum += v[i];  // change < to <= and run it again
    cout << sum << "\n";
}
```

On other computers, `v.at(i)` checks the index and throws `out_of_range`. In an interview, say which check you rely on.

## Your turn

::: exercise lcpp03 complete
Walk along a list and add up its values. Look at the constraints before you choose the type of the sum.
:::

::: exercise lcpp04 write
Compare neighbours in a vector that may be empty. This is where the trap of `size()` waits.
:::

::: explain
Why can a loop with the condition `i < v.size() - 1` read far outside a vector, and for which input? Name one way to
write it safely.
---
`size()` is unsigned. For an empty vector, `v.size() - 1` wraps around to a huge number, so the condition is true for
every `i` and the loop reads memory that does not belong to the vector. Safe forms are `i + 1 < v.size()` and
`i < ssize(v) - 1`.
:::
