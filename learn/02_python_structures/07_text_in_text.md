+++
id = "pyds7"
title = "Packing lists into one line, and getting them back"
minutes = 35
tier = "deep"
requires = ["pyds1", "pyds2"]
leads_to = ["alg84"]
summary = "Pack many pieces into one flat line so that a reader can always rebuild them: escape the separator, or write the count in front."
+++

**After this lesson you can** pack many pieces into one flat line and rebuild exactly the same pieces from it, find
the inputs on which a packing format fails, and say why a count written in front of a piece never does.

## Start with a guess

Programs often have to put many pieces into one line: to save them in a file, or to send them to another
program. `join` packs and `split` unpacks, as in the lesson on strings and tuples. How far does that carry? Try
the question first. A wrong guess costs nothing, and having tried first makes the explanation stick.

::: predict
Two comparisons and one split. What does this print?

```python
a = ["red", "green,blue"]
b = ["red", "green", "blue"]
print(",".join(a) == ",".join(b))
print(",".join([]) == ",".join([""]))
print("".split(","))
```

Both lists on the first line become `red,green,blue`, so the comparison gives `True`. The second line compares a
list with no pieces and a list with one empty piece. Both become the empty string: `True` again. And
`"".split(",")` returns a list with one empty string, not an empty list, so a list with no pieces does not come
back.
:::

## The test: there and back again

Call the two directions **pack** (pieces to one line) and **unpack** (one line to pieces). There is one
condition, and it is called the **round trip**:

```text
unpack(pack(x)) == x        for every x that may occur
```

"For every x" is the hard part. If two different inputs are packed into the same line, the format is broken, and
no clever `unpack` can save it: whatever it returns for that line is wrong for one of the two. The opening
question showed two such pairs. So this is how to attack a format, your own or somebody else's: **look for two
different inputs with the same line.** The inputs that break formats are nearly always these:

- no pieces at all, against one empty piece;
- an empty piece at the start, in the middle or at the end;
- a piece that contains the separator, or whatever other sign the format uses.

Run this. Two of the five round trips fail. Then change both commas to another separator, `";"` or `" / "`, and
put a list into the loop that breaks the new one.

```python run
def pack(pieces):
    return ",".join(pieces)

def unpack(line):
    return line.split(",")

for pieces in (["red", "blue"], ["red", "green,blue"], ["a", "", "b"], [""], []):
    back = unpack(pack(pieces))
    print("ok    " if back == pieces else "BROKEN", pieces, "->", repr(pack(pieces)), "->", back)
```

A rarer separator does not repair the format. It only makes the failure rarer, and so harder to notice. If a
piece may contain anything, it may contain the separator.

## Cure one: escape the separator

Keep the separator, and mark every comma that belongs to a piece. Put a `!` in front of it. The mark is called an
**escape character**: it takes away the special meaning of the character that follows. The reader goes through
the line from the left. A comma after a `!` is an ordinary character, and a bare comma ends the piece.

Is that enough?

::: quiz
A program packs a list of strings. In every piece it writes `!` in front of each comma, and it changes nothing
else. Then it joins the pieces with commas. Which two lists are packed into the same line?

- [ ] `["a", "b"]` and `["a,b"]` :: Write both lines down. The comma inside the piece gets a mark, the one between two pieces does not.
- [ ] `["a", "", "b"]` and `["a", "b"]` :: An empty piece leaves a trace: count the commas in each of the two lines.
- [x] `["a!", "b"]` and `["a,b"]` :: Yes, both become `a!,b`. In the first list the `!` is part of a piece, in the second it is the mark, and the reader cannot tell which. So a `!` inside a piece needs a mark too.
- [ ] `["!a", "b"]` and `["a", "b"]` :: A `!` in a piece is copied into the line as it is, so one of the two lines has a `!` and the other has none.
:::

So the full rule marks **two** characters: write `!` in front of every comma **and** in front of every `!` that
belongs to a piece. By hand, for the pieces `a,b` and `wow!`:

| piece | what is written |
|---|---|
| `a,b` | `a!,b` |
| `wow!` | `wow!!` |

The line is `a!,b,wow!!`. Now read it back:

| the reader sees | what it does |
|---|---|
| `a` | an ordinary character: a |
| `!,` | a mark: takes the next character as it is, a comma |
| `b` | an ordinary character: the piece so far is `a,b` |
| `,` | a bare comma: the piece `a,b` is finished |
| `w`, `o`, `w` | ordinary characters |
| `!!` | a mark: takes the next character as it is, a `!` |
| end of the line | the piece `wow!` is finished |

Escaping keeps the line readable for people, which is why text formats use it. It has a price. The reader must
inspect every single character. And one pair from the opening question is still there: no pieces and one empty
piece both give the empty line, so that case needs a rule of its own.

## Cure two: write the count in front

The trouble with a separator is that the reader has to **search** for the end of a piece, and the piece can
contain something that looks like the end. So tell the reader beforehand how long the piece is. Then it never
searches.

Here is the idea with numbers. *Pack a list of groups of integers into one flat list of integers. Any integer may
occur in a group, and a group may be empty.* No integer is free to serve as a separator. So write a **count** in
front of each group, the number of values in it:

```text
[[7, 7], [], [1, 2, 3]]

      2  7  7     0     3  1  2  3
      ^           ^     ^
      a count, then that many values

[2, 7, 7, 0, 3, 1, 2, 3]
```

Packing takes two steps per group. Reading takes three, and all of them depend on one variable: the position
`i`, which stands **on a count** at the start of every round.

```python
def pack(groups):
    flat = []
    for group in groups:
        flat.append(len(group))               # 1. write the count
        flat.extend(group)                    # 2. write the values as they are
    return flat

def unpack(flat):
    groups = []
    i = 0                                     # the first count stands at position 0
    while i < len(flat):
        count = flat[i]                       # 1. read the count
        start = i + 1
        end = start + count
        groups.append(flat[start:end])        # 2. take that many values, whatever they are
        i = end                               # 3. jump to the next count
    return groups
```

The reader on `[2, 7, 7, 0, 3, 1, 2, 3]`, one row per round:

| `i` | `count` | values taken | next `i` |
|---|---|---|---|
| 0 | 2 | positions 1 and 2: 7, 7 | 3 |
| 3 | 0 | none | 4 |
| 4 | 3 | positions 5, 6 and 7: 1, 2, 3 | 8, the end |

The nasty inputs are no longer special. An empty group is a 0. No groups at all is an empty list, which is not
the same as `[0]`, one empty group. And a value that looks like a count does no harm, because the reader never
asks what a value looks like.

Step through the reader on another line, one with values that look like counts.

::: trace span=flat[start:end]
The marker `i` jumps from count to count, and the shaded cells are the values of the current group. The view
asks for each group and for each jump.

```python
flat = [2, 0, 3, 0, 3, 2, 2, 1]
groups = []
i = 0
while i < len(flat):
    count = flat[i]
    start = i + 1
    end = start + count
    groups.append(flat[start:end])  #? groups[-1]
    i = end  #? i
print(groups)
```

The first group holds a 0 and a 3, and the 0 at position 3 is a count. They are the same kind of number in the
same line. Only the position of the reader decides which is which.
:::

::: hand show=flat,groups
This line was packed group by group: first the number of values in a group, then the values themselves, then the
next group in the same way. Click the cells that hold a **count**, from left to right, starting with the first
cell. Each click takes the group behind that count and adds it to `groups`. Press Done when the line has been
read to its end.

```python
flat = [3, 1, 4, 1, 0, 2, 0, 5, 1, 2]
groups = []
i = 0
while i < len(flat):
    count = flat[i]  #! pick flat[i]
    groups.append(flat[i + 1:i + 1 + count])
    i = i + 1 + count
```

You passed over several values that look like counts, a 1 and a 0 among them, and never had to ask what they are.
You landed on a count every time because you counted your way there.
:::

::: quiz
A program packs groups of integers, for example `[[4, 4], [9], []]`, into one flat list. Any integer may occur in
a group, and a group may be empty. Which rule lets a reader rebuild the groups in every case? The line for the
example is shown with each rule.

- [ ] The number of groups, then all the values: `[3, 4, 4, 9]` :: The reader learns that there are three groups, and not where each one ends. `[[4], [4, 9], []]` gives the same line.
- [ ] A `-1` after each group: `[4, 4, -1, 9, -1, -1]` :: That is a separator, and any integer may occur. The single group `[-1]` and two empty groups are both packed as `[-1, -1]`.
- [ ] The number of the group in front of each value: `[0, 4, 0, 4, 1, 9]` :: A group without values writes nothing at all. `[[4, 4], [9]]` gives the same line.
- [x] In front of each group, how many values it has: `[2, 4, 4, 1, 9, 0]` :: Yes. The reader always knows how many values to take, takes them without looking at them, and then stands on the next count. An empty group still writes its 0.
:::

### What it costs

`pack` writes every value once. `unpack` copies every value once and moves `i` forwards only: **O(n)** time for a
line of n numbers, in both directions. Keep the position in a variable. A reader that cuts off what it has read,
with `flat = flat[end:]`, copies the whole rest of the line in every round, and with many small groups that is
O(n²).

## When the line is damaged

The count has a weakness too. The reader trusts it completely.

::: predict
The groups `[[7, 7], [], [1, 2, 3]]` were packed: in front of each group stands a count, the number of values in
it. Then one number of the line was damaged: the first count, a 2, became a 1. What does the reader make of it?

```python
def unpack(flat):
    groups = []
    i = 0
    while i < len(flat):
        count = flat[i]
        groups.append(flat[i + 1:i + 1 + count])
        i = i + 1 + count
    return groups

print(unpack([1, 7, 7, 0, 3, 1, 2, 3]))
```

The reader takes one value, 7, and then stands on the second 7 and reads it as a count. It asks for seven values.
Only five are left, and a slice never complains about that: it returns what is there. One wrong count spoils
everything after it, and no error is raised.
:::

A careful reader therefore checks every count before it trusts it: a count must not be negative, and it must not
be larger than the number of values that are left. This does not find every damaged line, but it finds the ones
that would run past the end. With a separator, damage stays local: a lost comma glues two pieces together, and
the pieces after them are still right.

::: note How real formats do it
Python's `csv` module writes tables as lines of text with commas. A cell that contains a comma is put in
quotation marks, and a quotation mark inside such a cell is written twice: that is a form of escaping. Files and
network messages made of raw bytes often write a count in front, because any byte may occur in them.
:::

## Your turn

::: arrange
Build a function that counts the groups in a packed line. Every group is written as the number of its values, and
then the values. The function hops from one such number to the next and never looks at a value.

```python
def count_groups(flat):
    groups = 0
    i = 0
    while i < len(flat):
        groups += 1
        i += 1 + flat[i]
    return groups

print(count_groups([2, 7, 7, 0, 3, 1, 2, 3]))
```
:::

::: exercise lpy13 complete
A stream of drawing commands without any counts in it. The loop and its position are given. Work out where each
command ends, and move on.
:::

::: exercise lpy14 write
Both directions on your own, and you choose the format. Before you write code, look for two different inputs that
your format would pack into the same line.
:::

::: explain
A reader that looks for a separator goes wrong when a piece contains the separator. A reader that finds a count in
front of each piece can take pieces with any content, even values that look like counts. Why?
---
The first reader decides where a piece ends by looking at its content, so content that looks like an end misleads
it. The second reader knows how many values to take before it sees the first of them. It copies them without
asking what they are. Whether a number is a count or a value depends only on where the reader stands, and it
always knows where that is.
:::

## How to recognise it

Think of this lesson when many pieces must go into **one** string, list or file and come back unchanged: "save",
"send", "store as one line", "pack and unpack". Ask one question first: **can a piece contain my separator?**

- No, for example with numbers written as digits and joined by commas: `join` and `split` are right and easy to
  read. Decide only what happens when there are no pieces.
- Yes, and people must be able to read the line: escape the separator, and the escape character too.
- Yes, and only programs read it: write a count in front of each piece.

Whatever you choose, test the round trip on no pieces, on empty pieces, and on pieces made of your own signs.

Next, in the gym: alg84, Encode and Decode a List of Strings, asks for both directions, for texts that may contain
any character. One thing is different there. In a list of numbers a count fills exactly one cell. In a text it is
written with characters, and not always the same number of them. Decide how your reader knows where a count ends.
