+++
id = "gen1"
title = "What a model is fed: tokens and patches"
minutes = 50
tier = "core"
requires = ["ten1", "vec2"]
leads_to = ["ar12", "ar18"]
summary = "Turn a text into pieces and a picture into patches, and say what a finer or a coarser cut costs."
+++

**After this lesson you can** build a table of word pieces by merging frequent pairs, say what a larger table buys and
costs, and cut a picture into a sequence of patches without scrambling it.

## Start with a guess

The most direct way to feed text to a model: a table with one row of trainable numbers for each word of the training text.
Every word is replaced by its row. Guess first; a wrong answer is fine.

::: quiz
A model has a table with one row of numbers for each word that occurred in its training text. In use, somebody writes the
word "unfoldable", which did not occur. What can the model be given for it?

- [ ] The row of the word that is most similar :: To compare spellings, something would have to look inside the word. This table knows whole words only.
- [ ] The rows of "un", "fold" and "able", one after the other :: That would be useful, and it needs a table with rows for such parts. This one has rows for the words of the text.
- [x] One row that stands for every unknown word :: The model learns that something unknown is here, and nothing else. All unseen words look the same to it.
- [ ] A new row with random numbers :: Random numbers say nothing about the word, and the rest of the model has never been trained on them.
:::

## Everything becomes a sequence of vectors

Most of today's models read a sequence of vectors, shape (length, width), whatever the data are. So for every kind of
input there are two questions. Into which units is it cut? And how does a unit become a vector?

For text, every different unit gets a number, its **id**, and a table of shape (vocabulary, width) holds one trainable row
per id. A unit is called a **token**, and the set of all different units is the **vocabulary**. The choice of the unit is a
compromise:

| unit | length of the sequence | size of the table | weakness |
|---|---|---|---|
| characters | very long | very small | a single letter says little |
| words | short | as large as the language | a word that is not in the table is lost |
| pieces of words | in between | you choose it | needs a good set of pieces |

With pieces, frequent words stay whole and a rare word falls apart into known parts: un, fold, able.

## Merging the most frequent pair

A widely used procedure, **byte-pair encoding** (BPE), finds the pieces by counting:

1. **Cut** the text into single characters.
2. **Count** every pair of neighbours. Every position counts, even where two occurrences overlap.
3. **Join** the most frequent pair everywhere, from left to right. The result is a new piece and enters the table.
4. **Repeat** steps 2 and 3 until the table is large enough, or until no pair occurs twice.

Two details have to be fixed. **Ties**: here, the pair whose first occurrence lies furthest to the left wins. **Overlaps**: in
`a a a` the pair (a, a) is counted twice, but it can be joined only once, because the middle `a` is then used up. The result
is `aa a`.

A text of 8 characters, with `_` for the space:

```text
pieces                       most frequent pair                              new piece
t  h  e  _  t  h  e  n       (t, h) and (h, e) twice each; (t, h) is first   th
th  e  _  th  e  n           (th, e) twice                                   the
the  _  the  n               every pair occurs once: stop
```

::: hand show=pieces,table
Build a table of pieces by merging. **Count** all pairs of neighbours in `pieces`: every position counts, also where two
occurrences overlap. Take the most frequent pair; if there is a tie, the one whose first occurrence is furthest to the left.
**Join** it everywhere, from left to right: click the **left part** of each occurrence, and the two parts become one piece at
once. When all occurrences are joined, the new piece is written into `table`; then count again. You are finished when no
pair occurs twice.

```python
pieces = list("banananaban")
table = []
while True:
    count = {}
    for pair in zip(pieces, pieces[1:]):
        count[pair] = count.get(pair, 0) + 1
    best = max(count, key=count.get)
    if count[best] < 2:
        break
    joined = "".join(best)
    i = 0
    while i < len(pieces) - 1:
        if (pieces[i], pieces[i + 1]) == best:
            pieces[i:i + 2] = [joined]  #! pick pieces[i]
        i += 1
    table.append(joined)
```

First (a, n) with 4 occurrences, against 3 for (n, a). Then a tie: (b, an) twice, and (an, an) twice, because three
neighbouring `an` form two overlapping pairs. (b, an) comes first. Eleven characters have become five pieces.
:::

## Cutting a new text

What this leaves behind is a **list of merges in the order in which they were found**. A new text is cut with that list:
start from single characters and carry out the merges, the oldest first. The order matters, because later merges are made of
the results of earlier ones.

::: predict
Pieces are separated by spaces. `join` joins one pair wherever it stands. The same two merges are applied in two orders.
What are the two lines?

```python
def join(text, a, b):
    return text.replace(a + " " + b, a + b)

word = "s h o p"
print(join(join(word, "s", "h"), "sh", "o"))
print(join(join(word, "sh", "o"), "s", "h"))
```

In the first line `s h` becomes `sh`, and then `sh o` becomes `sho`: the result is `sho p`. In the second line, the merge of
`sh` and `o` comes too early. There is no `sh` yet, so nothing happens, and afterwards only `s h` is joined: `sh o p`.
:::

Another rule goes from left to right and always takes the **longest piece** that fits. It needs no order, but it may cut
differently: with the merges (b, c) and then (a, b), the text `a b c` becomes `a bc` by the merges and `ab c` by the longest
piece. Use a model with the rule it was trained with.

A character that never occurred would still be unknown. Many tokenisers therefore start from the 256 possible **bytes**, in
which every text of every script can be written.

## What a larger table buys, and what it costs

Look at the two ends of the scale first:

```python run
text = """a tailor in a small town made coats for sailors every coat had eleven buttons
and a deep pocket for letters one winter the harbour froze and no ship came in so
the tailor cut the unsold coats into blankets for the horses of the town"""

for name, units in (("characters", list(text)), ("words", text.split())):
    table = sorted(set(units))
    once = [u for u in table if units.count(u) == 1]
    print(f"{name:10}  length {len(units):3}  table {len(table):2}  seen only once: {len(once)}")
```

The words make a sequence five times shorter, but 25 of the 33 rows in their table were met only once. In a longer text the
table of characters hardly grows, and that of words keeps growing: try it with a text of your own. Now move from characters
towards words, merge by merge:

- **Shorter sequences.** That is the gain. In attention every token is compared with every other one, so half the length
  means a quarter of the comparisons. But the most frequent pairs are merged first, and each later merge saves less.
- **Larger tables.** The table at the input has vocabulary * width numbers: 38 million for 50 000 pieces and a width of 768.
  A model that writes text also gives one score per piece at its output, which takes a second table of that size unless
  the two are shared.
- **Rarer entries.** A row whose piece hardly occurs is hardly trained.

Whatever the size, the model sees ids and not letters. Asked how often a letter occurs in a word, it cannot look: it has to
have learned how its pieces are spelled.

::: quiz
The table of pieces for a language model is enlarged from 8 000 to 64 000 entries by further merges on the same text. The
width of the model stays the same. What is to be expected?

- [ ] Texts become 8 times shorter :: That would need every merge to save as much as the first ones did. Which pairs are merged first?
- [x] Texts get shorter, and many of the new rows are seldom trained :: The late merges join rare pairs: each saves little and gives a row that seldom occurs. The table grows by a factor of 8.
- [ ] Texts get longer, because the pieces are more specialised :: Each merge replaces two pieces by one, so a text can only get shorter.
- [ ] The model itself does not change, only the preparation of the text :: How many rows does the table at the input need, and how many scores does the model give at its output?
:::

## A picture as a sequence of patches

Pixel by pixel, a picture of 224 by 224 is a sequence of 50 176, and an attention layer would compare 2.5 billion pairs. So
the picture is cut into **patches**: squares of P by P pixels that do not overlap. The numbers of one patch, written in one
line, are one token:

```text
number of patches     (height / P) * (width / P)
length of each        P * P * channels
```

| P, for 224 x 224 with 3 channels | patches | numbers in each | pairs |
|---|---|---|---|
| 32 | 49 | 3 072 | 2 401 |
| 16 | 196 | 768 | 38 416 |
| 8 | 784 | 192 | 614 656 |

Halve P, and there are 4 times as many tokens and 16 times as many pairs. Small patches show finer detail and cost more.

Hardly any patch occurs twice, so a table with one row per patch would be useless. The vector is **computed**: one trainable
matrix, the same for every patch, turns the P * P * channels numbers into `width` numbers. These are the weighted windows of
the lesson "Windows without a loop", with a step as large as the window, so the step is often written as a convolution.

::: quiz
A picture with 3 channels is 48 pixels high and 32 wide. It is cut into patches of 8 by 8, and each patch becomes one token
before any matrix is applied. What does the sequence look like?

- [ ] 24 vectors of 64 numbers :: 6 * 4 patches is right, and 8 * 8 are the places in a patch. How many numbers stand at each place?
- [x] 24 vectors of 192 numbers :: 48 / 8 = 6 rows of 32 / 8 = 4 patches, and 8 * 8 * 3 numbers in each. As a check, 24 * 192 = 48 * 32 * 3.
- [ ] 72 vectors of 64 numbers :: That cuts every channel by itself. Here a patch is one token, with all its channels.
- [ ] 1 536 vectors of 3 numbers :: Those are the pixels, one by one. The patches are there to make the sequence shorter than that.
:::

## Cutting without scrambling

The pixels of a patch are not neighbours in memory. In a picture that is 6 wide, the upper left patch of 2 by 2 lies at the
places 0, 1, 6 and 7. A plain `reshape` reads on in order and returns strips. You need the three steps of the lesson "From
arrays to tensors". For a grey picture of shape (4, 6):

1. **Split** both axes into "which patch" and "where in the patch": (2, 2, 3, 2), that is row of patches, row inside the
   patch, column of patches, column inside the patch.
2. **Move** the two "which" axes together at the front: (2, 3, 2, 2).
3. **Merge** the first two into the number of the patch and the last two into the place in it: (6, 4).

::: trace
Every number says where it belongs: 52 is patch 5, pixel 2. Patches are counted from 1 in reading order, the pixels of a patch
from 0. `wrong` skips the move.

```python
import torch

x = torch.tensor([[10, 11, 20, 21, 30, 31],
                  [12, 13, 22, 23, 32, 33],
                  [40, 41, 50, 51, 60, 61],
                  [42, 43, 52, 53, 62, 63]])
split = x.view(2, 2, 3, 2)
moved = split.transpose(1, 2)  #? moved.shape
patches = moved.reshape(6, 4)  #? patches[1]
wrong = x.reshape(6, 4)  #? wrong[0]
spread = patches.amax(1) - patches.amin(1)
wrong_spread = wrong.amax(1) - wrong.amin(1)
```

`patches` and `wrong` have the same shape and the same 24 numbers, and neither raises an error. The first row of `wrong` is a
strip that runs through patches 1 and 2. Inside a real patch the numbers differ by 3 at most.
:::

::: predict
A picture of 4 by 6 pixels, in patches that are 2 high and 3 wide. Which numbers are printed?

```python
import torch

x = torch.arange(24).view(4, 6)
split = x.view(2, 2, 2, 3)
print(split[1, :, 0].tolist())
```

The axes are: row of patches, row inside, column of patches, column inside. So this is the whole patch in the second row of
patches, first column: rows 2 and 3 of the picture, columns 0 to 2. Row 2 starts with 12, row 3 with 18:
`[[12, 13, 14], [18, 19, 20]]`. After the split, one patch can be picked without a move.
:::

## One vector for the whole picture

The model returns one vector per token. To say what the picture shows, you need a single one. There are two usual ways:

- **Average** the vectors of all patches. No extra parameters are needed, and every patch counts the same.
- **Put one more vector at the front**, often called the class token or CLS. It is a parameter, the same for every picture.
  Attention layers let it take in information from the patches, with weights that depend on the picture, and what stands at
  its place in the end is the answer. The sequence is longer by 1.

This is a choice and not a law. Both work well, and a model is used in the way in which it was trained.

## Where did the patch lie?

Attention by itself treats its input as a set: shuffle the patches, and the class token collects the same information (see the
lesson "Telling positions apart"). So before the first layer, a vector that belongs to its **place** is added to every
token. The simplest choice is a table of trainable rows, one for each patch and one for the class token. That patch 14 lies
right below patch 0, with 14 patches per row, the model has to learn from the data.

The table fits one picture size only. A larger picture has more patches than there are rows, and patch 14 may now lie in the
first row. The usual repair: see the rows as a grid of 14 by 14 and interpolate that grid to the new size.

## Your turn

::: arrange
Print the brightest pixel of every patch, as a small table that is arranged like the picture.

```python
import torch
picture = torch.arange(24).view(4, 6)
split = picture.view(2, 2, 3, 2)
brightest = split.amax(dim=(1, 3))
print(brightest.tolist())
```
:::

::: exercise lgen01 complete
The table of pieces is finished. Cut new texts with the rule "longest piece first", and decide what happens when no piece
fits.
:::

::: exercise lgen02 write
Two pictures from the same camera: return the numbers and the pixels of the tiles that differ. Name the four axes of the
split before you write any code.
:::

::: explain
An image model was trained on pictures of 224 by 224 with patches of 16 by 16 and a learned table of positions. Now it gets
pictures of 320 by 320. Which of its parts still work as they are, and which one does not? What do you do about it?
---
The patches are as large as before, so the matrix that turns a patch into a vector still fits, and attention accepts any
number of tokens. The table of positions has rows for a grid of 14 by 14, and now there are 20 by 20 patches. Treat the rows
as a grid and interpolate it to 20 by 20; the row of a class token stays as it is. Attention gets more expensive too: about 4
times as many pairs.
:::

## How to recognise it

For any new kind of data (sound, a table, a video), ask what one token is, how many there are, and how each becomes a
vector. Interviewers tend to ask:

- Why neither characters nor whole words?
- What happens if the patches are half as wide?
- How does the model know where a patch was, and how do you get one answer for the whole picture?

In the gym, "Byte-Pair Encoding Tokeniser" (ar18) asks for the merging procedure as a program that works on bytes, and "Vision
Transformer" (ar12) for a whole image model, from the patches to the class scores.
