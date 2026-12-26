+++
id = "pyds2"
title = "Strings and tuples: values that cannot change"
minutes = 35
tier = "core"
requires = ["pyds1"]
leads_to = ["py07"]
summary = "Build and edit text in O(n) with a list and join, do arithmetic on characters, and use tuples as fixed records."
+++

**After this lesson you can** build and edit text without a hidden O(n²) cost, turn characters into numbers and
back, and use tuples for small fixed records that you can unpack, compare and use as keys.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
The same three steps, once with a string and once with a list. Work out what this prints.

```python
s = "cat"
t = s
s += "s"

nums = [1, 2]
other = nums
nums += [3]

print(s, t, nums, other)
```

A list can be changed in place: `nums += [3]` extends the one list that both names refer to, so `other` shows
the 3 as well. A string cannot be changed at all. `s += "s"` builds a new string `"cats"` and makes the name
`s` refer to it; `t` still refers to the old string `"cat"`.
:::

## A string cannot change

A string is a row of characters. Reading it works as for a list, with the same costs: `s[0]`, `s[-1]` and
`len(s)` are O(1), `for ch in s` visits every character, and a slice `s[a:b]` copies b - a characters into a new
string.

The difference is that a string is **immutable**: once it is built, it never changes. `s[0] = "b"` raises a
`TypeError`. Every operation that seems to change a string builds a new one instead:

```text
s = "cat"          s -->  | c | a | t |

s += "s"                  | c | a | t |           the old string, untouched
                   s -->  | c | a | t | s |       a new string: 3 characters copied, 1 added
```

Two consequences:

- Building a string of k characters costs O(k), whatever the operation. `s + t` copies both strings:
  O(len(s) + len(t)).
- A method never changes the string it is called on. `s.upper()`, `s.strip()` and `s.replace("a", "o")` each
  **return** a new string. A line that says only `name.strip()` does nothing useful; write
  `name = name.strip()`.

## Why `+=` in a loop can cost O(n²)

Take a loop that adds one character to a growing string in every round. Round 1 builds a string of 1
character, round 2 copies that character and adds one, and round k copies k - 1 characters and adds one. In
total:

| characters in the final string | characters copied on the way, about n²/2 |
|---|---|
| 1 000 | 500 000 |
| 100 000 | 5 000 000 000 |

This is the string version of `insert(0, x)` in a loop: every round pays for everything built so far.

Now the honest detail. CPython, the usual Python, has a shortcut: when no other name refers to the string, it
can sometimes extend it in place, and then `s += piece` in a loop behaves like O(n). The shortcut is not part of
the language. It disappears as soon as a second name refers to the string, it never applies to
`s = piece + s`, and other Python implementations, such as PyPy, do not have it. You must not rely on it, and
interviewers expect the idiom that is O(n) everywhere:

1. **Collect the pieces** in a list with `append`: O(1) each.
2. **Join once.** `"".join(parts)` adds up the lengths, builds one string of the final size and copies every
   piece into it once: O(total length).

```python
def spell(word):
    parts = []                         # 1. collect the pieces
    for ch in word:
        parts.append(ch.upper())
    return "-".join(parts)             # 2. join once
```

The string in front of `.join` is the separator that goes between the pieces. `spell("abc")`, one row per
round:

| `ch` | `parts` after the append |
|---|---|
| a | ['A'] |
| b | ['A', 'B'] |
| c | ['A', 'B', 'C'] |

Then `"-".join(parts)` gives `"A-B-C"`, and `"".join(parts)` would give `"ABC"`. The same in one line, with
the loop written inside the call: `"-".join(ch.upper() for ch in word)`.

Run this. The first function is the lucky case for the shortcut. The second is the same loop with a second
name for the string, which is enough to lose the shortcut. Then change `100_000` to `200_000`: the middle one
takes about four times as long, the other two about twice.

```python run
import time

def with_plus(n):
    s = ""
    for _ in range(n):
        s += "x"                # CPython can extend s in place here
    return s

def with_plus_and_a_second_name(n):
    s = ""
    for _ in range(n):
        previous = s            # a second name for the same string ...
        s += "x"                # ... so the old one must stay: everything is copied
    return s

def with_join(n):
    parts = []
    for _ in range(n):
        parts.append("x")
    return "".join(parts)

n = 100_000
for f in (with_plus, with_plus_and_a_second_name, with_join):
    start = time.perf_counter()
    f(n)
    print(f"{f.__name__}: {(time.perf_counter() - start) * 1000:.1f} ms")
```

::: quiz
An interviewer points at this function and asks for its worst-case cost on a text of n characters. What do you
answer?

```python
def without_spaces(text):
    result = ""
    for ch in text:
        if ch != " ":
            result += ch
    return result
```

- [ ] O(n): one loop, and `+=` adds one character per round :: That is the cost for a list, which grows in place. A string cannot change, so think about what `result += ch` has to build.
- [x] O(n²) in the worst case, because each `+=` may copy the string :: Right. Each `+=` may copy everything built so far. CPython sometimes avoids the copy, but that is a shortcut of one interpreter, not a promise of the language. A list of pieces and one `join` make it O(n).
- [ ] O(n) always, because Python optimises `+=` on strings :: CPython can sometimes extend a string in place, but only while nothing else refers to it, and other Pythons do not. The question asks for the worst case.
- [ ] O(n log n): a string keeps spare room at its end, as a list does :: A list keeps spare slots because it can change in place. A string has none: a longer string is always a new string.
:::

## The common methods and what they cost

`n` is the length of `s`. Every method that returns text returns a **new** string.

| operation | what you get | cost |
|---|---|---|
| `s[i]`, `len(s)` | one character; the length | O(1) |
| `s[a:b]` | a new string of b - a characters | O(b - a) |
| `s[::-1]` | a reversed copy | O(n) |
| `s + t` | a new string | O(len(s) + len(t)) |
| `s.split(",")` | a list of the pieces between the commas | O(n) |
| `s.split()` | a list of the words: cuts at any run of spaces, tabs or newlines | O(n) |
| `s.strip()` | `s` without the spaces, tabs and newlines at both ends | O(n) |
| `sep.join(parts)` | the pieces with `sep` between them | O(total length) |
| `s.lower()`, `s.upper()`, `s.replace(a, b)` | a changed copy | O(n) |
| `ch in s`, `s.find(ch)`, `s.count(ch)` | a search from the left | O(n) |
| `s == t` | compares character by character | O(n) |

`in` and `find` on a string are scans, exactly like `in` on a list: they have no way to compute where the piece
is. For one character that is up to n comparisons. For a longer piece of length m it is usually close to O(n);
if you are asked for the worst case, say O(n × m). `s.find(t)` returns the position of the first match, or -1.

::: predict
What does this print?

```python
line = "  red, green ,blue  "
parts = [p.strip() for p in line.split(",")]
print(parts)
print("+".join(parts), line.find("green"), "pink" in line)
```

`split(",")` cuts at the two commas and gives `['  red', ' green ', 'blue  ']`; `strip()` removes the spaces at
both ends of each piece. `join` puts `+` between the pieces, not after the last one. `find` counts positions in
`line` itself, which was never changed: two spaces, `red,` and one more space come before `green`, so it starts
at position 7.
:::

## `ord` and `chr`: characters as numbers

Every character has a code number. `ord("a")` is 97 and `chr(97)` is `"a"`. You do not need to remember 97.
Remember that the letters a to z have consecutive codes, and so do A to Z, and so do the digits 0 to 9. That
makes arithmetic on characters possible:

- `ord(ch) - ord("a")` is the position of a lowercase letter in the alphabet: 0 for a, 25 for z. It can serve
  as an index into a list of 26 slots.
- `chr(ord("a") + k)` is the letter at position `k`.

A worked example in three steps: move a lowercase letter `k` places forward in the alphabet, going round from z
to a.

```python run
def shift_letter(ch, k):
    position = ord(ch) - ord("a")        # 1. letter -> number, 0 to 25
    position = (position + k) % 26       # 2. arithmetic; % 26 goes round after z
    return chr(position + ord("a"))      # 3. number -> letter

print(ord("a"), ord("z"), chr(100))
print(shift_letter("c", 2), shift_letter("y", 3))
```

`shift_letter("y", 3)`: y is at position 24; 24 + 3 = 27; 27 % 26 = 1; position 1 is `"b"`. Try
`shift_letter("a", -1)`.

::: predict
What does this print? `ord("a")` is 97, but you can answer without it.

```python
word = "bad"
positions = [ord(ch) - ord("a") for ch in word]
print(positions, chr(ord("a") + sum(positions)), chr(ord("0") + 7))
```

b, a and d are at positions 1, 0 and 3 of the alphabet. Their sum is 4, and the letter at position 4 is `e`.
The digits are consecutive as well, so the character 7 places after `"0"` is `"7"`: a string of one character,
printed without quotes.
:::

## Many changes: a list as the workbench

To change characters in the middle of a text, the tempting line is `s = s[:i] + new + s[i + 1:]`. It works, and
it copies the whole string for a single change: O(n) each time, O(n × m) for m changes. The idiom:

1. **Split into a list**: `chars = list(s)`, O(n). A list of one-character strings can be changed.
2. **Change slots**: `chars[i] = ...`, O(1) each.
3. **Join once**: `"".join(chars)`, O(n).

```python
def capitalise_at(text, positions):
    chars = list(text)                 # 1. split into a list
    for i in positions:
        chars[i] = chars[i].upper()    # 2. change slots
    return "".join(chars)              # 3. join once
```

`capitalise_at("hello world", [0, 6])` returns `"Hello World"`, in O(n + m) for a text of n characters and m
positions.

## Tuples: small fixed records

A **tuple** is an immutable row of values, written with commas and usually round brackets: `point = (3, 4)`.
Reading costs what it costs for a list: `point[0]` and `len(point)` are O(1). Changing is not allowed: no
`append`, no assignment to a slot. A tuple with a single value needs a comma at the end, `(5,)`, because `(5)`
is the number 5 in brackets.

Use a list for many things of one kind, whose number changes. Use a tuple for a fixed number of parts that each
have their own meaning: `(x, y)`, `(name, score)`, `(row, column)`.

**Packing and unpacking.** `point = 3, 4` packs two values into a tuple. `x, y = point` unpacks it into two
names; the count must match. You have used this already: `for i, x in enumerate(nums)` and
`for a, b in zip(xs, ys)` receive one tuple per round and unpack it.

**Swapping.** `a, b = b, a` first evaluates the whole right-hand side, as if packing a tuple, and then unpacks
it. No third variable is needed.

**Returning several values.** `return lowest, highest` returns one tuple, and the caller unpacks it:

```python
def lowest_and_highest(nums):
    lowest = highest = nums[0]
    for x in nums:
        if x < lowest:
            lowest = x
        if x > highest:
            highest = x
    return lowest, highest                     # one tuple

lo, hi = lowest_and_highest([4, 9, 2, 7])      # unpacked into two names: 2 and 9
```

**Tuples as keys.** Dicts and sets, the subject of the next lesson, look things up by a key, and they only
accept keys that cannot change. A tuple qualifies. A list is refused with
`TypeError: unhashable type: 'list'`. So a grid cell written `(row, column)` can be a dict key or a member of
a set, and the same cell written `[row, column]` cannot. The next lesson explains why.

::: quiz
After `point = (3, 4)`, which of these lines raises an error?

- [ ] `x, y = point` :: This unpacks the tuple into two names. It only reads the tuple.
- [ ] `point = (5, 4)` :: This builds a new tuple and makes the name `point` refer to it. The old tuple is not changed, so nothing objects.
- [x] `point[0] = 5` :: Right. This tries to change a slot of the tuple itself, and a tuple is immutable: `TypeError`.
- [ ] `longer = point + (5,)` :: `+` builds a new tuple of three values, as it builds a new string from two strings. `point` itself stays `(3, 4)`.
:::

## Comparing strings and tuples

Strings and tuples are compared by one rule, the rule that orders the words in a printed dictionary. Compare
the first elements; if they are equal, compare the second ones, and so on. **The first difference decides.** If
one runs out before any difference, the shorter one is the smaller. Lists compare in the same way.

Three things follow, and each of them catches people out:

- Characters are compared by code number. Every capital letter comes before every lowercase letter, so
  `"Zebra" < "apple"`.
- Digits inside a string are characters. `"10" < "9"` is True, because `"1"` comes before `"9"`. Compare
  numbers as numbers: `int("10") < int("9")` is False.
- Sorting a list of tuples sorts by the first element and uses the second only where the first ones are equal.
  A list of `(score, name)` tuples sorts by score, then by name.

Comparing costs O(1) when the first elements differ, and O(n) when two long strings are equal until the end.

::: predict
What does this print?

```python
print("apple" < "banana", "apple" < "Banana", "10" < "9", "ab" < "abc")
print((1, 9) < (2, 0), (2, 10) < (2, 9), sorted([(2, "b"), (1, "z"), (2, "a")])[0])
```

First line: `a` comes before `b`; but capital `B` comes before every lowercase letter, so `"apple"` is not
smaller than `"Banana"`; `"1"` comes before `"9"`, and the comparison never looks at the `0`; `"ab"` runs out
first, so it is the smaller. Second line: 1 < 2 decides at once; the first elements are equal, and 10 < 9 is
False, because these are numbers, not text; the smallest tuple is the one with the smallest first element,
whatever comes after it.
:::

::: note Coming from Java or C++
Java's `String` is immutable too, and `StringBuilder` plays the part of the list with `join`. A C++
`std::string` can be changed in place; a Python string cannot. Python has no `char` type: a character is a
string of length 1, and `ord` and `chr` do what a cast does elsewhere. `==` on strings compares the contents,
like `equals` in Java. A tuple is a `std::pair` or `std::tuple`, or a small Java record.
:::

## Your turn

::: arrange
Build a function that turns a full name into its initials, with dots between them.

```python
def initials(full_name):
    parts = []
    for word in full_name.split():
        parts.append(word[0].upper())
    return ".".join(parts)

print(initials("ada king lovelace"))
```
:::

::: exercise lpy03 complete
The workbench and the loop are given. Fill in the arithmetic on one letter, and the line that builds the
answer.
:::

::: exercise lpy04 write
On your own. Decide first what you are going to compare: pieces of text, or numbers.
:::

::: explain
Why can building a string with `result += piece` in a loop cost O(n²) in total, while collecting the pieces in
a list and calling `"".join(parts)` once costs O(n)?
---
A string cannot change, so `result += piece` builds a new string, and that can mean copying everything
collected so far: 1 + 2 + ... + n characters over the whole loop, about n²/2. Appending a piece to a list
copies nothing, and `join` sees all the pieces at once, so it builds one string of the final size and copies
each character once. CPython sometimes avoids the copy for `+=`, but only while nothing else refers to the
string, so you cannot count on it.
:::

## How to recognise it

- "Build a string piece by piece": collect the pieces in a list, join once.
- "Change some characters of a text": split it into a list, change slots, join once.
- "Lowercase letters a to z": `ord(ch) - ord("a")` turns a letter into a number from 0 to 25.
- "Return two things", "a pair", "a position in a grid": a tuple. If it must be a dict key or go into a set,
  it has to be a tuple and not a list.
- Text that contains numbers ("10", "2.5", "1.10"): convert before you compare.

A tuple is the wrong choice for a record whose parts must change later. Use a list or a dict for that, or build
a new tuple.

Next, in the gym: py07 asks for four small string functions, where `split`, `join` and slices do most of the
work.
