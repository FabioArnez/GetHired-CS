+++
id = "dp5"
title = "Harder tables: three choices, ranges, and reading the answer back"
minutes = 50
tier = "deep"
requires = ["dp4"]
leads_to = ["alg74", "alg90"]
summary = "Fill a table for two words when every cell has a choice, fill a table over the stretches of one word, and walk back through a table to read off which choices were made."
+++

**After this lesson you can** fill a table for two words in which every cell chooses between its neighbours,
fill a table whose cells stand for the stretches of one word, and walk back from the answer cell to say which
choices produced the answer.

## Start with a guess

Try the question below before you read on. A wrong guess is fine: it shows what you expect, and having tried
first makes the explanation stick.

::: quiz
You may delete letters from the word `stone` and from the word `tones`, as many as you like from each. What is
the smallest number of deletions, counted over both words together, after which the two words are equal?

- [ ] 1 :: Deleting the `s` of `stone` leaves `tone`, but the other word is still `tones`. After one deletion the two words do not even have the same length.
- [x] 2 :: Yes. Delete the `s` at the front of `stone` and the `s` at the end of `tones`: both words are now `tone`.
- [ ] 5 :: You compared the words position by position, and all five positions differ. But a deletion moves every later letter one place to the left, so letters that stood at different positions can end up facing each other.
:::

## Two words, and a choice in every cell

The lesson on tables with rows and columns gave two words one table. The cell in row `i` and column `j` is
about the first `i` letters of one word and the first `j` letters of the other, two **prefixes**, and row 0 and
column 0 stand for "no letters yet". This lesson puts a choice into such a cell.

The problem. *You may delete letters from the word `a` and from the word `b`. Return the fewest deletions,
counted over both words, after which the two words are equal.*

Start at the end of the words, as a recursion would, and look at the last letter of each.

- **The two last letters are equal.** Both can stay. That costs nothing, and what remains is the same question
  for both words without their last letter.
- **The two last letters differ.** If both stayed, each would be the last letter of what is left of its word,
  and the two results could not be equal. So one of them has to go. Delete the last letter of `a` and go on with
  the rest of `a` and the whole of `b`, or delete the last letter of `b` and go on with the whole of `a` and the
  rest of `b`. Nothing tells you in advance which is better, so work out both and take the smaller.

Written as a function that calls itself, the second case makes two calls on inputs that are one letter
shorter. The lesson on recursion that branches showed where that leads: a tree of calls that asks the same
questions again and again. For two words of 15 letters with no letter in common, the plain recursion makes
310 235 039 calls. Yet a question is only a pair "the first `i` letters of `a`, the first `j` letters of
`b`", and there are 16 × 16 = 256 such pairs. So give every question one cell and work each out once. The five
questions of the lesson "From recursion to a table" turn the two cases into a table:

1. **What does a cell mean?** `dp[i][j]` is the fewest deletions that make the first `i` letters of `a` and the
   first `j` letters of `b` equal.
2. **Which earlier cells does it need?** The last letters of the two prefixes are `a[i - 1]` and `b[j - 1]`.
   Equal: the value of `dp[i - 1][j - 1]`. Different: 1 plus the smaller of `dp[i - 1][j]` and `dp[i][j - 1]`.
3. **Where does it start?** In row 0 and column 0, where one of the prefixes is empty. Only the empty word is
   equal to the empty word, so every letter of the other prefix has to go: `dp[0][j] = j` and `dp[i][0] = i`.
4. **In which order is it filled?** Row by row from the top, each row from left to right. Every cell that a
   cell reads is above it or to its left, so it is filled already.
5. **Where is the answer?** In the bottom-right corner, `dp[len(a)][len(b)]`: both whole words.

Question 2 is where this table differs from the ones before. A cell has three ways to go on, and **each way
lands in a neighbouring cell**:

| way to go on | allowed | costs | lands in |
|---|---|---|---|
| keep both last letters | only when they are equal | 0 | `dp[i - 1][j - 1]`, diagonally up and left |
| delete the last letter of the prefix of `a` | always | 1 | `dp[i - 1][j]`, the cell above |
| delete the last letter of the prefix of `b` | always | 1 | `dp[i][j - 1]`, the cell to the left |

The cell above has one letter of `a` fewer and the same letters of `b`: that is why going up means "a letter
of `a` was deleted". When the two letters are equal, keeping both is never worse than a deletion, so the code
does not look at the other two ways.

```python
def fewest_deletions(a, b):
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i                                # base case: nothing of b, so i letters of a go
    for j in range(m + 1):
        dp[0][j] = j                                # base case: nothing of a, so j letters of b go
    for i in range(1, n + 1):                       # the order: row by row
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]                     # keep both letters
            else:
                dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1])  # delete one of them
    return dp[n][m]                                 # the answer: both whole words
```

Here is the finished table for `a = "cart"`, whose letters stand beside the rows, and `b = "chat"`, whose
letters stand above the columns:

```text
             c   h   a   t
         0   1   2   3   4
     c   1   0   1   2   3
     a   2   1   2   1   2
     r   3   2   3   2   3
     t   4   3   4   3   2
```

Read two cells. Row `c`, column `h`: the letters differ, the cell above holds 2 and the cell to the left holds
0, so the cell is 1 + 0 = 1, which stands for "delete the `h`". The bottom-right cell: `t` and `t` are equal,
so it takes the 2 that is diagonally above it. Two deletions make `cart` and `chat` equal.

Now step through the fill for two other words. The first row and the first column, the base cases, are written
into the table already, so that every step goes to a cell with a choice.

::: trace table=dp labels=dp[a,b] hide=a,b
The letters of `a` stand beside the rows and the letters of `b` above the columns. Before a cell is written,
look at which cells are ringed: one diagonal neighbour when the letter of the row and the letter of the column
are equal, the cell above and the cell to the left when they differ.

```python
a = "tea"
b = "seat"
dp = [[0, 1, 2, 3, 4],
      [1, 0, 0, 0, 0],
      [2, 0, 0, 0, 0],
      [3, 0, 0, 0, 0]]
for i in range(1, len(a) + 1):
    for j in range(1, len(b) + 1):
        if a[i - 1] == b[j - 1]:
            dp[i][j] = dp[i - 1][j - 1]  #? dp[i][j]
        else:
            dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1])  #? dp[i][j]
print(dp[len(a)][len(b)])
```

Three deletions: the `t` of `tea`, and the `s` and the `t` of `seat`, which leaves `ea` twice. Every cell was
written once, from cells that were filled before it.
:::

::: predict
`dp[i][j]` holds the fewest deletions that make the first `i` letters of `a` and the first `j` letters of `b`
equal. Work out the two numbers this program prints.

```python
def fewest_deletions(a, b):
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i
    for j in range(m + 1):
        dp[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1])
    return dp[n][m]

print(fewest_deletions("", "moon"), fewest_deletions("on", "no"))
```

With an empty `a` the table has one row, row 0, and the answer is its last cell: all four letters of `moon`
have to go. A common wrong answer is 0, "there is nothing to compare", but the words must become equal, and
only the empty word is equal to the empty word. `on` and `no` are different words of the same length, so one
deletion cannot make them equal. Two can: delete the `n` of both words, or the `o` of both.
:::

::: quiz
This loop fills a table in which `dp[i][j]` is the fewest deletions that make the first `i` letters of `a` and
the first `j` letters of `b` equal. When the last line takes its value from `dp[i - 1][j]`, the cell above,
which way of going on does that stand for?

```python
for i in range(1, len(a) + 1):
    for j in range(1, len(b) + 1):
        if a[i - 1] == b[j - 1]:
            dp[i][j] = dp[i - 1][j - 1]
        else:
            dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1])
```

- [x] Deleting the letter `a[i - 1]` :: Right. The cell above is the same question with one letter of `a` fewer and the same letters of `b`, so the letter that is gone is a letter of `a`.
- [ ] Deleting the letter `b[j - 1]` :: Look at which index is one smaller in `dp[i - 1][j]`: the row index, and the rows count letters of `a`. The prefix of `b` still has all its `j` letters there.
- [ ] Keeping both letters :: Keeping both makes both prefixes one letter shorter, which is the diagonal cell `dp[i - 1][j - 1]`. In the cell above only one index is smaller.
- [ ] Deleting both letters :: That would cost 2 and make both indexes smaller. The loop never does it in one step: it deletes one letter and lets the next cell decide about the other.
:::

**What it costs.** The table has (n + 1) × (m + 1) cells for words of n and m letters, and a cell is worked
out from at most three neighbours. In an interview you would say: "one cell for each pair of prefixes, so
**O(n × m) time and space**; a row reads only itself and the row above, so two rows are enough if only the
number is wanted". The next section needs the whole table.

## Reading the answer back: which letters?

The answer cell says *how many*. Often the next question is *which ones*. Nothing more has to be stored for
that: the numbers in the table still show every choice. Walk from the answer cell back to the corner where the
table started, and at each cell ask which neighbour its value came from. That is the recurrence run backwards.

1. **Start at the answer cell**, the bottom-right corner.
2. **Find where the value came from.** Equal letters: from the diagonal cell, and both letters were kept.
   Otherwise, if the cell above holds exactly one less: from above, and the letter of the row was deleted.
   Otherwise: from the left, and the letter of the column was deleted.
3. **Note the choice and move to that cell.**
4. **Stop at the top-left corner**, the base case "two empty words".

On the table for `cart` and `chat`, with the cells of the walk in brackets:

```text
             c   h   a   t
        [0]  1   2   3   4
     c   1  [0] [1]  2   3
     a   2   1   2  [1]  2
     r   3   2   3  [2]  3
     t   4   3   4   3  [2]
```

| the walk is at | letters | the value came from | so |
|---|---|---|---|
| row `t`, column `t`: 2 | equal | the diagonal cell | both `t` stay |
| row `r`, column `a`: 2 | differ | above: it holds 1, one less | the `r` of `cart` goes |
| row `a`, column `a`: 1 | equal | the diagonal cell | both `a` stay |
| row `c`, column `h`: 1 | differ | the left: the cell above holds 2, not 0 | the `h` of `chat` goes |
| row `c`, column `c`: 0 | equal | the diagonal cell | both `c` stay |
| the corner | | | stop |

Two details. In row 0 the walk can only go left and in column 0 only up: these are the base cases, where
every letter that is left goes. And when the cell above and the cell to the left both hold one less, each
leads to a best answer, and a fixed rule ("above first") picks one.

Run it. The walk meets the letters from the back, so it collects them in reverse and turns them round at the
end. Then try `stone` and `tones`, and two words of your own.

```python run
def fill(a, b):
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i
    for j in range(m + 1):
        dp[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1])
    return dp

def deleted_letters(a, b, dp):
    i, j = len(a), len(b)                        # 1. start at the answer cell
    from_a, from_b = [], []
    while i > 0 or j > 0:                        # 4. stop at the top-left corner
        if i > 0 and j > 0 and a[i - 1] == b[j - 1]:
            i, j = i - 1, j - 1                  # 2. from the diagonal: both letters stay
        elif i > 0 and dp[i][j] == dp[i - 1][j] + 1:
            from_a.append(a[i - 1])              # 2. from above: a letter of a goes
            i -= 1                               # 3. move there
        else:
            from_b.append(b[j - 1])              # 2. from the left: a letter of b goes
            j -= 1
    return "".join(reversed(from_a)), "".join(reversed(from_b))

a, b = "cart", "chat"
dp = fill(a, b)
for row in dp:
    print(row)
print(deleted_letters(a, b, dp))
```

The walk makes at most n + m moves, so reading back costs O(n + m) on top of the table. It is the reason to
keep the whole table and not two rows.

Now walk back yourself.

::: hand show=dp,out_a,out_b table=dp labels=dp[a,b]
The table is filled. The cell in row i and column j holds the fewest deletions that make the first i letters of
`ore` (beside the rows) and the first j letters of `rope` (above the columns) equal. Walk back from the answer
to the top-left corner and click every cell of the walk: first the answer cell in the bottom-right corner, last
the top-left corner. The rule at each cell: if the cell has a row letter and a column letter and the two are
equal, both letters stay, and the walk goes diagonally up and to the left. Otherwise, if there is a cell above
and it holds exactly one less than the cell you are on, the walk goes up, and the row letter is deleted.
Otherwise it goes left, and the column letter is deleted. `out_a` and `out_b` collect the deleted letters of
the two words. Press Done when you have clicked the top-left corner.

```python
a = "ore"
b = "rope"
dp = [[0, 1, 2, 3, 4],
      [1, 2, 1, 2, 3],
      [2, 1, 2, 3, 4],
      [3, 2, 3, 4, 3]]
out_a = ""
out_b = ""
i, j = len(a), len(b)
path = [(i, j)]  #! pick dp[i][j]
while i > 0 or j > 0:
    gone_a = ""
    gone_b = ""
    if i > 0 and j > 0 and a[i - 1] == b[j - 1]:
        i, j = i - 1, j - 1
    elif i > 0 and dp[i][j] == dp[i - 1][j] + 1:
        i -= 1
        gone_a = a[i]
    else:
        j -= 1
        gone_b = b[j]
    path.append((i, j))  #! pick dp[i][j]
    out_a = gone_a + out_a
    out_b = gone_b + out_b
```

Six cells, and three letters deleted: the `r` of `ore`, and the `r` and the `p` of `rope`. Both words become
`oe`. At the cell in row `r`, column `p` the cell above and the cell to the left both held one less: a tie,
and the rule chose the cell above.
:::

## A table over the stretches of one word

A new problem. *From a word, delete letters so that what is left reads the same in both directions. Such a word
is called a **palindrome**. How long is the longest palindrome you can get?* From `seeds` you get `sees` by
deleting the `d`, so the answer for `seeds` is 4.

Prefixes do not help here. A palindrome is decided at both of its ends, and a prefix has only one end that
moves. The smaller questions are about **stretches** of the word: a first position `i` and a last position `j`.
So the two indexes of the table are no longer two words. They are the two ends of a stretch of one word.

1. **What does a cell mean?** `dp[i][j]` is the length of the longest palindrome that can be made from the
   letters `s[i]` to `s[j]`, both included.
2. **Which earlier cells does it need?** Look at the two ends of the stretch. If `s[i]` and `s[j]` are equal,
   they become the two ends of the palindrome, around the best palindrome of the inside:
   `dp[i + 1][j - 1] + 2`. If they differ, they cannot both be its ends, so one of them is left out: the cell
   takes the larger of `dp[i + 1][j]`, the stretch without its first letter, and `dp[i][j - 1]`, the stretch
   without its last letter.
3. **Where does it start?** With the stretches of one letter: `dp[i][i] = 1`, the diagonal of the table. One
   more base case comes for free. The inside of a stretch of two letters is empty, and the code reads it as a
   cell below the diagonal, with `i + 1` larger than `j - 1`. Those cells keep the 0 they were created with,
   and 0 is the right answer for an empty stretch.
4. **In which order is it filled?** Every cell that a cell needs is a **shorter stretch**. But look where they
   are: `dp[i + 1][j]` is in the row *below*. Filling row by row from the top would read cells that are not
   filled yet. So fill **by length**: all stretches of length 2, then all of length 3, and so on. When a
   stretch is worked out, every shorter one is done.
5. **Where is the answer?** In the top-right corner, `dp[0][n - 1]`: the stretch from the first letter to the
   last.

Only the half of the table with `i <= j` is used, because a stretch cannot end before it starts.

```python
def longest_palindrome_by_deleting(s):
    n = len(s)
    if n == 0:
        return 0
    dp = [[0] * n for _ in range(n)]
    for i in range(n):
        dp[i][i] = 1                                # base case: one letter
    for length in range(2, n + 1):                  # the order: shorter stretches first
        for i in range(n - length + 1):
            j = i + length - 1                      # the stretch s[i] .. s[j]
            if s[i] == s[j]:
                dp[i][j] = dp[i + 1][j - 1] + 2                 # both ends, around the inside
            else:
                dp[i][j] = max(dp[i + 1][j], dp[i][j - 1])      # leave one end out
    return dp[0][n - 1]                             # the answer: the whole word
```

The finished table for `seeds`. The row is the first letter of a stretch and the column is its last letter. A
dot is a cell of the unused half:

```text
            s   e   e   d   s
     s      1   1   2   2   4
     e      .   1   2   2   2
     e      .   .   1   1   1
     d      .   .   .   1   1
     s      .   .   .   .   1
```

The table fills in diagonals, from the main diagonal towards the top-right corner. Row `e`, column `e` is the
stretch `ee`: equal ends around an empty inside, 0 + 2 = 2. The top-right cell is the whole word: `s` and `s`
are equal, and the inside `eed` holds 2, so the answer is 2 + 2 = 4.

**The other order.** A cell reads the row below it and the cell to its left. So the rows can also be filled
from the *last* row up to row 0, each row from the diagonal to the right. That is two plain loops, `i` running
downwards and `j` running upwards from `i + 1`, and you will build it in the arrange exercise below.

::: trace table=dp labels=dp[s,s]
The diagonal, the stretches of one letter, is filled in already. Watch the ringed cells before each write:
they lie in the row below the cell or directly to its left, never above it.

```python
s = "mamma"
n = len(s)
dp = [[1, 0, 0, 0, 0],
      [0, 1, 0, 0, 0],
      [0, 0, 1, 0, 0],
      [0, 0, 0, 1, 0],
      [0, 0, 0, 0, 1]]
for length in range(2, n + 1):
    for i in range(n - length + 1):
        j = i + length - 1
        if s[i] == s[j]:
            dp[i][j] = dp[i + 1][j - 1] + 2  #? dp[i][j]
        else:
            dp[i][j] = max(dp[i + 1][j], dp[i][j - 1])
print(dp[0][n - 1])
```

The answer is 4, for `amma`. The stretch `mm` in row 2, column 3 read a cell below the diagonal, its empty
inside, and got 0 + 2. The last cell, the whole word, has two different ends and took the larger of its two
neighbours: 4, from the stretch without the first letter.
:::

::: quiz
A table `dp` is built for a word `s` of `n` letters. The cell `dp[i][j]` holds the answer to a question about
the stretch of letters from `s[i]` to `s[j]`, both included. Which cell holds the answer for the whole word?

- [ ] `dp[n - 1][n - 1]` :: The bottom-right corner is the right place in a table for two words. Here it is the stretch that starts and ends at the last letter: one letter only.
- [x] `dp[0][n - 1]` :: Right: the stretch that starts at the first letter and ends at the last one. It is the top-right corner, and with a fill by length it is the last cell to be written.
- [ ] `dp[n][n]` :: There is no such cell. The indexes of this table are positions in the word, 0 to n - 1, and no extra row or column stands for "no letters yet".
- [ ] `dp[n - 1][0]` :: That stretch would start at the last letter and end at the first. It lies in the unused half of the table, where `i` is larger than `j`.
:::

::: predict
`dp[i][j]` is meant to hold the length of the longest palindrome that can be made by deleting letters from the
stretch `s[i]` to `s[j]`. This version fills the table row by row from the top. Work out what it prints: keep
the table on paper.

```python
def longest(s):
    n = len(s)
    dp = [[0] * n for _ in range(n)]
    for i in range(n):
        dp[i][i] = 1
    for i in range(n):
        for j in range(i + 1, n):
            if s[i] == s[j]:
                dp[i][j] = dp[i + 1][j - 1] + 2
            else:
                dp[i][j] = max(dp[i + 1][j], dp[i][j - 1])
    return dp[0][n - 1]

print(longest("noon"))
```

It prints 2, and the right answer is 4, because `noon` is a palindrome already. Row 0 is filled first. Its last
cell finds the two `n` equal and reads `dp[1][2]`, the stretch `oo`, but row 1 has not been filled yet: that
cell still holds its starting 0, so the result is 0 + 2. No error appears. The recurrence is right and only
the order is wrong, which is why the order is one of the five questions.
:::

**What it costs.** About n² / 2 cells for a word of n letters, each worked out from at most three others:
**O(n²) time and O(n²) space**.

**Reading back** works here as well. Start at the top-right corner. Equal ends both belong to the palindrome,
and the walk moves to the inside. Otherwise it moves to whichever of the two shorter stretches holds the same
value. It stops at a stretch of one letter, the middle of the palindrome, or at an empty one.

::: note Names you will hear
What is left of a word after deleting letters is called a **subsequence**: the letters keep their order but
need not be neighbours. A **substring** is a stretch of neighbours, with nothing deleted inside. Problem
statements use the two words precisely. A table over stretches is called **interval DP** or **range DP**, and
reading the answer back is called **reconstruction**.
:::

## Your turn

::: arrange
Build the palindrome table in the other order: `i` runs from the last row up to row 0, and in each row `j` runs
from `i + 1` to the right. The program prints the length of the longest palindrome that can be made from
`robot` by deleting letters.

```python
s, n = "robot", 5
dp = [[0] * n for _ in range(n)]
for i in range(n - 1, -1, -1):
    dp[i][i] = 1
    for j in range(i + 1, n):
        if s[i] == s[j]:
            dp[i][j] = dp[i + 1][j - 1] + 2
        else:
            dp[i][j] = max(dp[i + 1][j], dp[i][j - 1])
print(dp[0][n - 1])
```
:::

::: exercise ldp09 complete
The table for two words again, but a deletion now has a price that depends on the word it is made in. Fill in
the base cases and the choice. You will need to know which neighbour stands for which word.
:::

::: exercise ldp10 write
A table over stretches, on your own, for a problem that has nothing to do with palindromes. Answer the five
questions on paper before you write a line.
:::

::: explain
A table `dp` holds, for every pair of prefixes of two words, the fewest deletions that make the two prefixes
equal. To report *which* letters are deleted, one programmer stores in every cell the list of deleted letters
next to the number. Another keeps only the numbers and walks back from the answer cell to the top-left corner
when the table is full. Why is the second way better, and how does the walk know where to go?
---
A list in every cell has to be copied and extended for each of the n × m cells, and a list can hold up to
n + m letters, so time and memory both grow by that factor, for lists that are thrown away in all cells but
one. The numbers already hold the choices: at each cell the recurrence, read backwards, tells which neighbour
the value came from (the diagonal one when the two letters are equal, otherwise the one that holds one less).
One walk of at most n + m moves collects one best answer.
:::

## How to recognise it

- **Two sequences, and a question about what they share or how to turn one into the other.** The cell is a pair
  of prefixes. For every way to go on from the last two items, ask which prefix gets shorter: that names the
  neighbouring cell it lands in. Row 0 and column 0 are the answers when one sequence is empty.
- **One sequence, and a question that is decided at the two ends of a stretch**: palindromes, or taking items
  from either end. The cell is a stretch from `i` to `j`, it needs shorter stretches, the fill goes by length,
  and the answer is in the top-right corner.
- **"Which one?" after "how many?"** Keep the whole table and walk back from the answer cell.

It does not apply when one pass is enough: whether a word is a palindrome as it stands needs two pointers that
close in from both ends, not a table. And look at the limits. A table for two words of 100 000 letters would
have 10¹⁰ cells, so limits like that ask for another idea.

Next, in the gym: alg74 is a table for two sequences in which a cell chooses between three operations: for
each one, work out which neighbouring cell it lands in. alg90 asks about the stretches of a word that are
palindromes as they stand, with nothing deleted: a table over stretches fits, and its statement names a second
way that needs no table.
