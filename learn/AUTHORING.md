# Writing lessons

A lesson teaches one idea well enough that the learner can then meet it in the gym. The gold example is
`learn/03_hashing/01_seen_before.md` with its two exercises (`solutions/learn/03_hashing/lhash01_*.py`,
`lhash02_*.py`) and their tests. Copy its shape.

Exercises that belong to lessons follow the rules in the top-level `AUTHORING.md` (header line, `HINTS`,
`# >>> SOLUTION` markers, tests). This file covers what is different for lessons.

## Who reads a lesson

Three kinds of learner, chosen on first use (`level` in `.gym/state.json`):

| level | who | how a lesson opens |
|---|---|---|
| `new` | can read basic Python (variables, `if`, loops, `def`) and little more | full lesson, all steps |
| `standard` | writes Python comfortably, never studied data structures and algorithms | full lesson |
| `refresh` | studied this once, wants to check and fill gaps | questions and the `write` exercise first ("check first"); the full lesson on request; warm-up steps folded away |

So every lesson must work for a careful beginner **and** let an experienced reader prove they know it without
reading. That is why the questions and the `write` exercise must test the idea on their own: someone who sees
only those (the check-first view) must be able to answer them without having read your prose, and someone who
cannot answer them must find the answer in the prose.

The same questions come back in lesson reviews, days later and one at a time, without the lesson around them.
So a question never says "the function above" or "part 3": if it is about code, it shows the code.

Never assume the reader remembers a term from another lesson without a few words of reminder. Never write for
an expert: no "obviously", no "simply", no "just".

## Files

```text
learn/<nn>_<module>/README.md             module title, summary, part and a short introduction
learn/<nn>_<module>/<nn>_<slug>.md        one lesson
learn/<nn>_<module>/placement.md          two or three questions for the placement check
learn/<nn>_<module>/patterns.md           items for the mixed "which pattern?" practice
learn/<nn>_<module>/<nn>_<slug>.cpp.md    what the lesson adds for a learner who uses C++ (and .rust.md)
solutions/learn/<nn>_<module>/<id>_<slug>.py    the lesson's exercises (same folder name as the module)
solutions/learn/<nn>_<module>/<id>_<slug>.cpp   the same exercise in C++ (and .rs)
tests/learn/<nn>_<module>/test_<id>_<slug>.py
```

Lessons appear in file-name order. Lesson ids are short (`hash1`); exercise ids start with `l` and have two
digits (`lhash01`). The two kinds of id must not collide.

A module README:

```text
+++
title = "Hashing: pay memory, save time"
summary = "One line for the course map."
optional_for = ["standard", "refresh"]     # optional: levels that may pass over this module
part = "tensors"                           # optional: the part of the course; without it "algorithms"
optional_in = ["cpp", "rust"]              # optional: languages whose learners may pass over this module
lang = "cpp"                               # optional: a module only for learners who use this language
+++

Two or three sentences: what the module is for and what it assumes.
```

**Parts.** The course has two: `algorithms` (data structures and algorithms) and `tensors` (NumPy, PyTorch and model
architectures; `PARTS` in `gymlib/lessons.py`). A learner may work on either without finishing the other: each has its
own next lesson and its own placement check, and a plan may cover one of them. So a lesson of `tensors` lists in
`requires` lessons of its own part, and from `algorithms` at most the first ones on Python itself. The modules of a
part stand together in the course.

Libraries: the standard library only in `algorithms`; NumPy only in the NumPy modules (`16_arrays`,
`17_vectorising`); PyTorch from `18_tensors` on, where NumPy may appear for comparison. A complete example of a lesson
on arrays, with its two exercises: `learn/16_arrays/01_block_and_shape.md`.

## The lesson file

```text
+++
id = "hash1"
title = "Have I seen this before?"
minutes = 40                     # honest time for a first reading with all steps
tier = "core"                    # "core", or "deep" for optional extra depth
requires = ["cost1", "pyds3"]    # lesson ids, earlier in the course; a recommendation, never a lock
leads_to = ["alg02", "alg01"]    # gym exercises this lesson prepares (never lesson exercises)
summary = "One line for the course map: what the learner will be able to do."
+++
```

**`tier` and `minutes` feed the planner** (`python gym.py learn --plan`, the "Your plan" page). The learner says
how many hours a week they have and for how many weeks, and the gym lays the lessons that are left over those
weeks. It plans the `core` lessons, and the `deep` ones only when the learner asks for them. So:

- `core`: what most interviews draw on. Most lessons are core.
- `deep`: asked less often, or a second, harder look at an idea a core lesson already gave (how sorting works
  inside, cheapest paths with weights, union-find, the harder tables of dynamic programming, bit operations). A
  learner short of time leaves it for later; the gym exercises in its `leads_to` wait until then. No core
  lesson may list a deep lesson in `requires` (`selfcheck` refuses it).
- `minutes` is what the planner adds up (stretched for the level `new`, shortened for `refresh`), so an
  optimistic number makes every plan wrong. Count the steps: reading, every question, both exercises.

After the header comes Markdown, with these blocks. A block opens with `::: kind` on its own line and closes with
`:::` on its own line. Blocks cannot be nested.

| block | what the learner does | counts towards finishing |
|---|---|---|
| ```` ```python run ```` | edits and runs a snippet | no |
| `::: predict` | types what a program prints | yes |
| `::: quiz` | picks one option, gets feedback for that option | yes |
| `::: explain` | answers in their own words, compares with a model answer, grades themselves | yes |
| `::: trace` | steps through a program, with its variables drawn, and predicts at the stops | no |
| `::: hand` | performs an algorithm by hand: clicks the nodes or cells of a drawing, move by move | yes |
| `::: arrange` | puts shuffled lines in order | no (warm-up) |
| `::: exercise <id> complete` | fills in a few missing lines | no (warm-up) |
| `::: exercise <id> write` | writes the whole function | yes |
| `::: exercise <id> build` | builds a data structure in steps (only in a lab, see "Labs") | yes |
| `::: note <title>` | reads a side note | no |

A lesson is **done** when every predict, quiz, explain and hand block is answered and every `write` (or `build`)
exercise passes.

### predict

````text
::: predict
The prompt. Say what to do ("trace it on paper").

```python
print(sorted([3, 1, 2])[0])
```

The explanation, shown after the learner answers.
:::
````

The answer is whatever the code prints; the gym runs it. Rules:

- The output must be identical on every run: no sets or dicts of strings printed whole (hash order changes
  between runs), no time, no unseeded randomness, no object addresses. `selfcheck` runs each block twice with
  different hash seeds and fails the lesson if the output differs.
- At most 8 lines of output, and code of about 15 lines or fewer. The learner types the answer, so keep it
  short: prefer one line. Spacing and quote style are ignored when comparing (`[1,2]` matches `[1, 2]`).
  Everything else counts: `30` and `30.0` are different answers, so convert (`int(...)`, `round(...)`) or say in
  the prompt which form is meant.
- No warnings: what NumPy or Python writes to the error stream is part of the answer, so `selfcheck` refuses a
  predict that prints one. Silence it (`np.seterr(all="ignore")`) or choose other numbers.
- The code must not raise. To ask "which error?", catch it and print its name.
- The explanation says **why**, and addresses the most likely wrong answer.

### quiz

```text
::: quiz
The question, on one or more lines.

- [ ] a wrong option :: feedback for exactly this option
- [x] the right option :: why it is right
- [ ] another wrong option :: feedback
---
Optional: more explanation, shown once the question is answered.
:::
```

- Three or four options, exactly one `[x]`. Every option needs feedback after ` :: `.
- Each wrong option is a belief a real learner holds ("one loop means O(n)", "a tuple can be changed in
  place", "`in` is always fast"). Do not write filler options that nobody would choose.
- Feedback for a wrong option points at the faulty step so the learner can try again; it does not reveal which
  option is right. Never write only "Wrong" or "Not quite".
- Do not make the right option the longest, and vary its position.
- Keep each option on one line of the file (a continuation line must be indented).

### explain

```text
::: explain
One question that needs a sentence or two: why, when, or what would go wrong.
---
A model answer in two to four sentences.
:::
```

One per lesson, near the end. Ask for a reason or a comparison, not for a definition.

### arrange

````text
::: arrange
What the finished program does.

```python
def total(nums):
    result = 0
    for x in nums:
        result += x
    return result

print(total([1, 2, 3]))
```
:::
````

Write the correct program; the gym shuffles its lines (blank lines are dropped, indentation is kept). Any order
that prints the same output is accepted. Use 4 to 10 lines, each at most 84 characters, no two lines identical,
and end with a `print` so there is output to compare.

### trace

````text
::: trace span=nums[lo..hi]
One or two sentences: what to watch.

```python
nums = [2, 3, 5, 8, 9, 12]
target = 8
lo, hi = 0, len(nums) - 1
while lo <= hi:
    mid = (lo + hi) // 2
    if nums[mid] < target:
        lo = mid + 1  #? lo
    elif nums[mid] > target:
        hi = mid - 1  #? hi
    else:
        break
print(mid)
```

What to notice, shown when the learner reaches the last step.
:::
````

The gym runs the program and records every step: the line about to run, every variable of every function that
is running, and what has been printed. The learner moves forwards and backwards through the steps. Lists, tuples,
strings and deques are drawn as rows of cells, dicts as key and value pairs, sets as a bag of values; two names
for one list are drawn as one object; every running function gets its own frame. Each step also has a sentence
("Line 6 ran: `lo` changed from 0 to 3."), which is what the terminal version and a screen reader use.

**It asks before it shows.** End a line with the comment `#? <expression>`. The first three times that line is
about to run, the view stops and asks what the expression will be once the line has run; the learner types the
value and then sees the step. Put `#?` on the line that carries the idea (the move of a pointer, the update of
the memory), never on bookkeeping. The comment is not shown to the learner.

Options, after `::: trace` on the same line (all optional, several allowed):

| option | effect |
|---|---|
| `span=nums[lo..hi]` | shades the cells from `lo` to `hi`, both included, and dims the rest; with `:` in place of `..` the cell at `hi` is excluded, as in a slice |
| `mark=nums[lo,hi]` | draws `lo` and `hi` as markers under `nums` |
| `stack=st` | labels the last cell of `st` "top" |
| `queue=q` | labels the first cell of `q` "front" and the last "back" |
| `hide=tmp,n` | leaves these variables out of the drawing |
| `heap=h` | draws the list `h` a second time as the binary tree it stands for (children of cell i at 2i+1 and 2i+2) |
| `calls=fib` | draws every call of the function `fib` as a tree of calls: who called whom, which call is running, what each finished call returned (several functions: `calls=walk,helper`) |
| `grid=g`, `table=dp`, `graph=adj`, `forest=parent`, `intervals=xs` | draw a whole variable as a grid, a table, a graph, a forest or bars: see "Grids, tables, graphs, forests and intervals" below |

A variable that the code uses as an index (`nums[i]`, `nums[i + 1]`, `nums[i:j]`, `for i, x in enumerate(nums)`,
`for i in range(len(nums))`) is drawn as a marker under `nums` without any option. The ends of a `span` are
marked too. Use `mark=` for a position that never appears inside the brackets.

Rules:

- Small: an input of 4 to 8 items, about 15 lines of code, each at most 64 characters wide, 20 to 50 steps
  (`selfcheck` refuses more than 90). A statement that is too wide may be written over two lines: it is still
  one step, shown on its first line, and a `#?` on any of its lines belongs to it.
- One to three `#?` lines, and at most 8 stops in all. The answer must be short to type: a number, `True`, an
  index, a small list or set. Spacing, quote style and the order of a set are ignored.
- Deterministic and free of errors, as for `predict`.
- An exception that the program catches is shown: the line is marked, and the sentence under the code names it.
- Variables of an enclosing function (`nonlocal`) are drawn in each call that uses them, and are left out of the
  labels in the drawing of the calls.
- Write the program so that its state shows: plain loops and named variables. A comprehension, a `lambda` or a
  call into a library runs as a single step.
- A trace does not count towards finishing the lesson and is left out of the check-first view and of reviews.
  So it may use the lesson's own worked example. Use one or two per lesson, where a structure changes step by
  step; keep a short trace table in the prose as well when it helps to see all rounds at once.

`python gym.py learn <lesson> --steps` prints the steps of every trace block of a lesson as text, with the
answers to its questions. It reads only and records nothing: use it to check what the learner will see.

#### Linked nodes, trees and recursion in a trace

An object of a class that the program itself defines is drawn as an object, and a variable that holds it is drawn
as a name under it. **The names of the fields decide the drawing**, so use these names:

| the class has | drawn as |
|---|---|
| `next` (and optionally `prev`) | a box in a chain, with an arrow to the node its `next` points to (a dashed arrow back for `prev`) |
| `left` and `right` | a node of a binary tree, parent above its children |
| anything else | a card that lists its fields; a field that points to a node also labels that node (the `head` of a list class, the `root` of a tree class) |

The value shown in a node is its `val` (or `value`, `key`, `data`, `name`, `item`, `label`: the first one it
has); a node with a `key` and a `val` shows both, as `a:1`. The sentences use the same names: "the `next` of
ListNode(2) changed from ListNode(3) to ListNode(9)", "nothing refers to ListNode(1) any more".

- **A linked node keeps its place for the whole run.** Rewiring shows as arrows that move while the boxes stand
  still; an inserted node appears a row lower, under the gap it goes into. So a trace may reverse, splice and
  cut freely. A node that nothing refers to any more disappears: if it must stay in sight, keep a variable on it.
- Define the class in the block, as the first thing, with a plain `__init__` (or as a `@dataclass`). The inside
  of the class is never stepped through: the whole `class` statement is one step, and so is building a structure
  with nested constructor calls (`TreeNode(8, TreeNode(3), TreeNode(10))`). Other methods (`put`, `push`) are
  stepped through like functions.
- Give every node a different value, at most three characters wide. Use at most 6 linked nodes in a chain (5 fit
  without scrolling next to 64-character code) and at most 7 tree nodes, three levels deep.
- **Recursion**: every running call has its own frame; the calls that wait are shown as one line each ("waiting
  at line 4") under the running one. Add `calls=<function>` to see the tree of calls grow and the return values
  come back; keep it to about 15 calls (`selfcheck` refuses more than 40). A call is labelled with its
  arguments, a list or dict by the name of its parameter (`largest(nums, 0, 3)`). In a tree, the node of the
  running call is ringed and the nodes of the waiting calls are dashed.
- A `#?` question works as before. Good ones here: the value a call returns (`return left + right + 1  #? left +
  right + 1`), where a pointer lands (`slow = slow.next  #? slow.val`), a node's value after a link changed.

#### Grids, tables, graphs, forests and intervals in a trace

Five options name a variable and say how to draw it. Each takes one name or several (`table=prev,cur`). The
variable keeps its ordinary Python form in the code: these options change the drawing, never the program.

| option | the variable is | drawn as |
|---|---|---|
| `grid=g` | a list of rows: lists, tuples or strings (one cell per character) | a grid with row and column numbers; a changed cell is highlighted |
| `table=dp` | a list of values, or a list of rows | the list (or grid) of a dynamic programme: before a line runs, the cells it **reads** are ringed and the cell it **writes** has a marked corner; after it ran, the cells the new value **came from** are underlined |
| `graph=adj` | a dict from a node to its neighbours, or a list of lists in which the index is the node | nodes and edges; the nodes keep their places for the whole run |
| `forest=parent` | a list in which cell i holds the parent of i (a root holds itself) | the list, and under it the trees it stands for, every node with an arrow to its parent |
| `intervals=xs` | a list of `[start, end]` pairs of numbers | one bar per pair over a shared scale, with the pair's index and its ends as numbers |

More about a drawn variable (the name before the bracket is the drawn variable):

| option | effect |
|---|---|
| `cell=g[r][c]` | rings the cell at row `r`, column `c` of a grid or table of rows (a second `cell=` gets a dashed ring). Pairs that the code itself writes as `g[r][c]` or `g[r + 1][c]` are ringed without any option; use `cell=` for a position the code never uses as an index of `g` |
| `shade=g[seen]` | fills the cells whose `(row, column)` pairs the collection `seen` holds (a set, list, deque, or the keys of a dict). A second name (`shade=g[seen,queue]`) gets an outline instead: use the first for "visited", the second for "waiting". With a graph, the collection holds nodes |
| `mark=adj[node,nb]` | with a graph: writes these names under the nodes they hold; when two are named, the edge from the first to the second is highlighted. A variable that the code uses as `adj[node]` is marked without the option |
| `values=adj[dist]` | writes a small number at every node: `dist[node]`, from a dict or a list (distances, in-degrees). With a forest, `values=parent[size]` shows `size[i]` at node i |
| `labels=dp[a,b]` | writes the letters of `a` beside the rows and of `b` above the columns of a table (one name for a flat table). When the table has one row or column more than there are letters, the first one stays empty: the row for "nothing yet" |

How each is laid out, and what to write so that it reads well:

- **Grid**: at most 8 rows and 10 columns (`selfcheck` refuses more). Cells show up to 4 characters; `True` and
  `False` are shown as T and F, `float("inf")` as ∞, `None` as a dash. Write walls and open cells as `"#"` and
  `"."`. A grid of strings cannot be changed in place, so use a list of lists when the program marks cells.
- **Table**: `table=` implies the grid drawing for a list of rows. Reads and writes are worked out from the
  indexes as written (`dp[i - 1][j]`, `dp[i][j - w]`, `ways[-1]`): names, whole numbers and `+ - * // %`. An
  index that is a call or sits inside a comprehension is not shown, so write the recurrence as a plain
  statement in a plain loop. An index that comes out negative without being written as a negative number is
  left out (the line most likely guards against it with `and`). A whole row (`dp[i]`) is not a cell.
  `python gym.py learn <lesson> --steps` prints, for every step, the cells that will be marked: check them.
- **Graph**: at most 10 nodes, each a short string or a whole number; in a dict, every node needs its own
  entry (an empty list if nothing leaves it). A neighbour may carry a weight: `("B", 4)` in a list, or a dict
  of neighbours `{"B": 4}`; the weight is written on the edge. If every edge is listed in both directions the
  graph is drawn without arrowheads. The layout is automatic. A directed graph without a cycle is drawn in
  columns, every arrow pointing right. Any other graph is drawn in rows by distance from **the first node**
  of each connected part, so write the start node first and its neighbours in the order you want them side by
  side. Name nodes with letters when a collection holds pairs such as `(distance, node)`: `shade=` takes the
  first part of a pair that is a node, and whole numbers would be ambiguous.
- **Forest**: at most 10 cells for a readable drawing. A root is a cell that holds its own index (or a
  negative number or `None`).
- **Intervals**: at most 8 pairs (`selfcheck` refuses more), ends within a range of about 20 so that the bars
  have width. All lists that `intervals=` names in the same function share one scale, so a result (`merged`)
  lines up with its input (`intervals=xs,merged`). A position that the code uses as `xs[i]` is written beside
  its row.
- **Trie and other trees with many children**: no option. An object whose class has a field `children` (a dict
  from a key to a node, or a list of nodes) is drawn as a tree with the key of each child on its edge. A node is
  ringed when it carries something: a flag that is true (`end = True`), a number that is not zero (`count`).
  A node shows its label field if it has one (`self.label = prefix`), otherwise what it carries.

#### Arrays and tensors in a trace

A NumPy array or a PyTorch tensor is drawn without any option: one axis as a row of cells, two axes as a grid with
row and column numbers, three or four axes as one grid per block, each with its name (`x[0]`, `x[1]`). Beside the
name stand the shape and the dtype; a float keeps its point (`3.`), so it can be told from an integer; fractions show
three significant digits. Cells that a step changed are highlighted. Besides that:

- **Views.** An array that uses the memory of another variable says so ("shares its memory with x"), and when a write
  changes several names at once, the sentence says why.
- **Gradients.** A tensor that requires grad says so, one that autograd made names its function ("from
  MulBackward0"), and once a leaf has a `.grad` it is drawn under the tensor.
- **Modules.** An instance of an `nn.Module` that the program defines is a card with its parameters, buffers and
  submodules. `forward` is stepped through like any function; `__init__` is not.

Options that say more, with an array `x`:

| option | effect |
|---|---|
| `table=x` | before a line runs, rings the cells of `x` it reads and marks those it writes, for **any** index: slices, index arrays, masks, `None`; afterwards the cells the new value came from are underlined. Use it when the lesson is about indexing, on one or two arrays |
| `shade=x[mask]` | fills the cells where `mask`, an array of booleans of the same shape, is true |
| `labels=x[rows,cols]` | names beside the rows and above the columns, from two lists of short strings: the way to say what each axis means |
| `cell=x[r][c]`, `mark=x[i]`, `span=x[lo:hi]` | as for lists; positions that the code writes as `x[r, c]` or `x[i]` are marked without an option |

Rules:

- Small: `selfcheck` refuses a drawn array with more than 8 columns, more than 16 rows in all its grids together, or
  14 cells on a single axis. Shapes with **different lengths on every axis** ((2, 3, 4), not (3, 3, 3)) make a swapped
  axis visible. An array of more than 160 cells shows its shape only, which is fine for "what is the shape now?".
- Whole-array operations are one step each, so a trace of 8 to 20 steps is normal here (fewer than the 20 to 50 of a
  loop). Put each operation on a line of its own with a named result: the named intermediate results are what the
  learner looks at.
- Good questions: a shape (`#? y.shape`; the learner types `(2, 3)`), one value (`#? int(y[0])`), a short row. An
  array is typed as a list, `[1, 2]`; a fraction may be rounded to two places or more; a dtype is typed as `float32`.
  Choose numbers that a person can work out in their head: halves, small integers.
- In a `hand` block a move may name one cell of a drawn array: `#! pick x[i]` with one axis, `#! pick x[r, c]` with two.
- Import NumPy or PyTorch on the first line. A program that imports PyTorch takes about a second to start, so keep
  such blocks to what needs it, and never start threads, download anything or use a GPU.
- In `predict` blocks print shapes (`print(x.shape)`), `.tolist()` of small results, or `round(float(v), 2)`: how an
  array or a tensor itself is printed (brackets, padding, `tensor(...)`) is not what the learner should be guessing.

### hand

````text
::: hand show=root,order
Walk this tree in order (left subtree, node, right subtree): click the nodes in the order they are visited.

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

root = TreeNode(8, TreeNode(3, TreeNode(1), TreeNode(6)), TreeNode(10, None, TreeNode(14)))
order = []

def walk(node):
    if node is None:
        return
    walk(node.left)
    order.append(node.val)  #! pick node
    walk(node.right)

walk(root)
```

What to notice, shown when the learner has finished.
:::
````

The learner does the algorithm by hand. They **never see the program**: they see the task (the first paragraph),
a drawing of the variables named in `show=`, and nothing else. The program is the answer key. A line that ends in
`#! <move>` is a move the learner must make; when the learner makes it, the gym runs the program up to the next
move and draws the result. After the last move the learner must press **Done** (pressing it early is a mistake),
so they also have to know when the algorithm stops. A wrong move is refused with a neutral message; after two
wrong tries the learner may ask to be shown the move.

One kind of move per block:

| move | the learner | use it for |
|---|---|---|
| `#! pick <node or cell>` | clicks one node, one cell `h[i]`, one cell of a grid `g[r][c]`, one node of a graph `adj[u]`, one bar `xs[i]` | the order of a traversal, the path of a search, "which one comes off the queue next" |
| `#! swap <a>, <b>` | clicks two cells (or two nodes), in either order | sift up, sift down, partition steps, two cells of a grid |
| `#! link <node> -> <node or None>` | clicks the node whose `next` changes, then the node it must point to (or the None button) | inserting, deleting, reversing in a singly linked list (not for `prev` links) |

The things of a move are evaluated **just before the line runs**. Write a cell as `name[index]` with a list named
in `show=`, and a node as any expression (`node`, `cur.next`, `slow`). A cell that holds a node means that node
(`nodes[i]` with `nodes = [a, b, c]`), and the two ends of a `link` are always nodes.

What can be clicked besides nodes and the cells of a flat list, each with the option that draws it:

| written as | needs | the learner clicks |
|---|---|---|
| `g[r][c]` | `grid=g` (or `table=g`) | the cell at row `r`, column `c` |
| `adj[u]` | `graph=adj` | the node `u` of the graph |
| `xs[i]` | `intervals=xs` | the bar of pair `i` |
| `parent[x]` | `forest=parent` | cell `x` of the list, or node `x` of the trees under it |

Without such an option a list of lists is drawn as plain rows, and its cells cannot be clicked (`selfcheck`
refuses such a move). A node object of a trie (`node`, where the class has `children`) is clicked like any
other node; give such nodes a label field (`self.label = prefix`) so that a move can be named.

Options: `show=a,b` (required: the variables that are drawn, in this order), `keep=c` (not drawn itself, but the
nodes it reaches stay in the drawing), and from `trace`: `heap=h`, `mark=h[i]`, `span=`, `stack=`, `queue=`,
`grid=`, `table=` (drawn as a grid; reads and writes are not shown, the learner works them out), `graph=`,
`forest=`, `intervals=`, `cell=`, `shade=`, `values=`, `labels=`. A collection that `shade=` or `values=` reads
need not be in `show=`: it colours the drawing without being drawn itself.

Rules:

- **The task must say everything**, because there is no code to read: the algorithm in a few words, the rule for
  ties, where to start, and what "finished" means. Name the kind of click ("click the two cells that swap").
- 3 to 8 moves (`selfcheck` refuses more than 12). Every node shows a different value.
- Everything a move needs must be in the drawing. A node that a rewiring cuts off from the `show=` variables is
  not drawn any more and cannot be clicked: hold on to it with `keep=` (for example `nodes = [a, b, c]` before the
  loop and `keep=nodes`). `selfcheck` reports a move whose node is not drawn.
- Show the result as it grows where it helps: `show=root,order` draws the list `order` under the tree.
- Marker options show the learner where the algorithm is (`mark=h[i]`). Leave them out when finding that
  position is the point of the exercise.
- A by-hand exercise counts towards finishing the lesson and appears in the check-first view, but not in
  reviews. It may be repeated; only the first run decides "right first time".
- It may perform a technique that a gym exercise asks the learner to **code** (walking a tree in order, reversing
  a list): doing it by hand is not the solution. Never show the code of such a technique in the lesson.
- Deterministic and free of errors, as for `predict`. No `#?` in a hand block, no `#!` in a trace block.

`python gym.py learn <lesson> --steps` prints every by-hand block too: each move with its answer and the drawing
in words after it. Check there that each move is the one you mean and that the last state is right.

### run

A fenced block tagged `python run` becomes a small editor with a Run button. Use it where seeing is believing:
timings, a surprising result, a structure changing step by step. It must finish within a second or two and must
not raise. Tell the learner what to change and what to look for.

### exercise

```text
::: exercise lhash01 complete
One or two sentences that introduce it.
:::
```

Every lesson has one `complete` and one `write` exercise, in that order, after the teaching. (A lab has one
`build` exercise instead: see "Labs".)

- **complete**: most of the function is given, with numbered comments that match the lesson's steps. Put
  `# >>> SOLUTION` / `# <<< SOLUTION` around only the one to three places that carry the idea. The stub then shows
  `# TODO: your code here` and `raise NotImplementedError` in each place.
- **write**: the whole body is the solution, as in the gym.
- Both are **different problems** from the lesson's worked examples and from every gym exercise. They use the same
  idea with a twist that needs thought (a different question for the memory, a different thing to remember).
  A lesson must never contain a solution to a gym exercise.
- Header line: `lhash01 · Title  (easy · 8 min)`. `complete` exercises are 5 to 10 minutes, `write` 10 to 20.
  The gym does not time lesson exercises; the minutes are an estimate.
- Start the docstring body with `Lesson: <lesson title> (learn/<module>)` and `Kind: complete the missing lines.`
  or `Kind: write it yourself.`
- Give three or four `HINTS`, from a nudge to nearly the answer, and Notes that say what the twist was.

Tests, in addition to the rules in the top-level guide:

- **Every test function must fail on the stub.** In a `complete` exercise the given code still runs, so a test
  that only uses inputs which never reach a missing line (an empty list, for example) passes on the stub and
  `selfcheck` rejects it. Put such inputs in a test together with one that does reach the missing lines.
- Compare with a brute-force reference written in the test file, on a few hundred small random inputs with a
  fixed seed.
- Where the lesson is about cost, add one test with a large input that an inefficient solution would not finish
  in reasonable time, and that the reference solution finishes in well under a second.
- Assertion messages show the input, the expected value and the returned value.

### note

```text
::: note Coming from Java or C++
What transfers and what does not.
:::
```

At most two notes per lesson. The usual one is for readers who know another language: say where their habits
mislead them in Python.

## C++ and Rust

A learner can take the first part of the course in C++ or Rust (`gym.py lang cpp`). Step-throughs, by-hand blocks and
questions stay in Python and are shared. What changes is this:

- **Exercises** have a `.cpp` and an `.rs` solution next to the Python one. All rules are in the top-level `AUTHORING.md`,
  section 6. The numbered comments of a `complete` exercise stay the same, and the same places are missing.
- **Companion files** say how the lesson's idea looks in the language: `01_seen_before.cpp.md` and
  `01_seen_before.rust.md` belong to `01_seen_before.md`. The page shows them before the lesson's first exercise.
- **Two modules of their own**, `00c_how_cpp_runs` and `00r_how_rust_runs`, take the place of the modules on Python
  itself. Only learners who use that language see them (`lang` in the module's README). Their questions and programs
  may be in that language: ` ```cpp ` or ` ```rust ` in a `predict`, `arrange` or `run` block.

A companion has no header. It holds Markdown, `run` programs and at most one note, no questions. Its shape (gold
example: `learn/03_hashing/01_seen_before.cpp.md`):

1. The heading `## In C++` or `## In Rust`, and one or two sentences: what stays the same, and which type or function
   takes the place of the Python one.
2. The lesson's main program as a ` ```cpp run ` or ` ```rust run ` block, with the same names and the same numbered
   comments. Say which of the lesson's programs it repeats: ` ```cpp run like=trace1 ` is the first `trace` of the lesson, `run2`
   its second `run` block, `predict1` its first `predict`. It must print the same as that one; `selfcheck` compares them. The page
   then also offers the program at that place, as "The same program in C++".
   `True` and `true`, or `None` and `nullopt`, count as the same.
3. If it helps, one or two short snippets for the lesson's second idea.
4. `Three things to know:` and two to four points: where a Python habit, or a careless line, goes wrong in this language. Each
   must be true, specific and about this lesson.

In a lab, the companion shows no code of what is built: it says how such a class is declared in the language, who owns the
memory and what the standard library calls it. A `run` block is optional there.

It must not contain the solution of the lesson's exercises or of a gym exercise, like the lesson itself. Keep it to one
screen: 25 to 60 lines.

Words after the language of a fence:

| fence | meaning |
|---|---|
| ` ```cpp ` | must compile: as a program, as definitions, or as the inside of a function |
| ` ```cpp run ` | a whole program with `main` that the learner can edit and run |
| ` ```cpp part ` | a piece that does not compile alone; nobody checks it, so keep it short |
| ` ```cpp fails ` | must **not** compile; for Rust also with the error: ` ```rust fails E0382 ` |

In C++ the standard headers, `using namespace std;`, the node types and `show(x)` are there without an `#include`.
`show(x)` turns a value into text: `[1, 2]`, `{1: 2}`, `true`, `nullopt`, `1 -> 2 -> nullptr` for a list. In Rust, print
with `{:?}`, and write `use gym::*;` for the node types.

## Labs

A lab is a lesson in which the learner builds one data structure from nothing, in steps: a dynamic array, a hash
map, a linked list, a heap. It comes at the end of the module that taught the structure. Building it once is what
makes its costs believable.

```text
+++
id = "lab3"
title = "Lab: build a linked deque"
minutes = 50
kind = "lab"
requires = ["ll2"]
leads_to = ["alg35"]
summary = "Build a double-ended queue from linked nodes, step by step."
+++
```

The lesson is short: what will be built and why it matters, the design as a ```` ```text ```` drawing, the
invariants in plain words (what must be true before and after every method), and for the one or two operations
that are easy to get wrong a `hand` block in which the learner performs the operation on a drawing before coding
it. **Never show the code of the structure**: no `trace` or `run` block of the finished class, because the code
is the exercise (the program of a `hand` block is safe: the learner never sees it). Then

```text
::: exercise llab03 build
Open the file and work through the steps in order. Run the tests after each step.
:::
```

and two to four questions about cost and design (`quiz`, `predict`, one `explain`). No `complete` or `write`
exercise, no `arrange`. A lab is done when its questions are answered and the `build` exercise passes.

The exercise (`solutions/learn/<module>/llab03_<slug>.py`):

- One class with the methods as stubs. Declare the steps at module level, outside the markers, so that the
  learner sees them in the file:

  ```python
  STEPS = [
      "`push_back` and `__len__`: nodes are linked in at the tail",
      "`push_front`: the same at the head",
      "`pop_front` and `pop_back`: unlink a node and return its value",
      "`to_list`: walk from head to tail",
  ]
  ```

  Three to six steps, each one or two methods, each building on the ones before. A step title names the methods
  in backticks and says what must hold, in one line of about 100 characters at most. Use only Python that the
  lessons before the lab have taught (no `yield`, so `to_list` and not `__iter__`); the first lab, lab1, is
  where classes and `raise` are introduced, and later labs point back to it.
- **Every test is named `test_step<N>_<what>`** and uses only the methods of steps 1 to N, so the learner can
  finish step 1, run the tests and see step 1 turn green while the later steps are still red. The page and
  `gym.py test` show a tick or a cross per step.
- Put `# >>> SOLUTION` / `# <<< SOLUTION` around each method body. Give `__init__` to the learner only when the
  choice of fields is not the point; otherwise leave it as part of step 1 and describe the fields in the
  docstring.
- The docstring states the interface exactly (names, arguments, return values, what happens on an empty
  structure, e.g. `IndexError`) and the cost each method must have. Start its body with
  `Lesson: <lab title> (learn/<module>)` and `Kind: build it, step by step.`
- Header line: `llab03 · Title  (medium · 40 min)`. Three or four `HINTS`, one per hard step. Notes say what
  Python's own version of the structure does differently (`list`, `dict`, `collections.deque`, `heapq`).
- Tests compare with Python's own structure on a few hundred random operations with a fixed seed, check the
  required cost with one large input, and never look at private fields (the learner may name them differently)
  unless the docstring fixes a field's name.
- The structure must not be built on the thing it imitates: no `list.append` inside a dynamic array (use a
  fixed-size `[None] * capacity`), no `dict` inside a hash map, no `collections.deque`, no `heapq`.

## Questions that belong to a module

### placement.md

Two or three questions that tell whether someone already knows the module, for the placement check a learner can
take on first use. The file holds `::: quiz` and `::: predict` blocks, written as in a lesson, and nothing else
(plain text between the blocks is a remark for authors and is never shown).

- Aim for one question of each kind: trace a short program (`predict`), name a cost, pick the structure or
  technique for a small task (`quiz`).
- Each must take under a minute for someone who knows the module, and must be self-contained.
- Do not copy lesson questions: use other code and other numbers, so the lesson stays fresh.
- The learner has one try and may answer "I do not know yet". Wrong-option feedback is shown afterwards.

### patterns.md

Recognising which technique a problem needs is a skill of its own, and it only grows when the problems are mixed.
`patterns.md` holds the items for that practice. An item is a `quiz` with a lesson id:

```text
::: pattern hash1
A turnstile logs the card number of everyone who enters, in order of arrival. Report the first card number that
enters for a second time.

- [x] One pass with a set of the numbers seen so far :: Each arrival asks "seen before?" ...
- [ ] Sort the log, then compare neighbours :: Sorting destroys the order of arrival, so ...
- [ ] Count every number in a dict, then take the largest count :: A count says how often, not which ...
- [ ] Keep the numbers in a heap :: A heap hands you the smallest item. Nothing here asks for ...
:::
```

- The prompt is only the problem, in two or three sentences of everyday wording. The page adds the question
  "Which technique fits?". Do not name the technique or use its signal words where plain words will do.
- Three or four options, each a technique from this module or an earlier one, phrased as a short plan. The
  feedback of a wrong option says why that technique does not fit **this** problem; the feedback of the right one
  names the signal in the problem that points to it.
- Write two items for every lesson that teaches a technique one can recognise (not for lessons on mechanics such
  as names and objects). An item unlocks when its lesson is finished, and is then mixed with all the others.
- An item is never a gym exercise in disguise, and never the lesson's own worked example.

## How to build a lesson

Use this order. It is the gold lesson's order.

1. **One sentence of outcome**: "**After this lesson you can** ...", something the learner can do, not a topic.
2. **A question before the teaching.** Open with a `predict` or `quiz` on the very thing the lesson teaches, which
   the learner can attempt with what they already know. Trying first, even wrongly, improves what they take from
   the explanation. Say that a wrong guess is fine.
3. **The problem with the obvious approach**, shown concretely (a table of step counts, a `run` block with
   timings, a trace). Concrete first, the general statement second.
4. **The idea as named steps.** Give the steps short names in bold, and use the same names as comments in the
   code. Named steps are what the learner carries to the next problem.
5. **A worked example** with a trace table showing the state after each round, then a `trace` block that lets the
   learner step through it on another small input and predict the key step. Where the idea is a procedure on a
   drawn structure (a traversal order, a rewiring, a sift), follow it with a `hand` block: watching it once and
   then doing it is worth more than watching it twice.
6. **A question after every new idea**, at most a screen of prose apart. Mix `predict` (can they trace it?) and
   `quiz` (do they hold the common wrong belief?).
7. **Cost**: time and space, said the way you would say it in an interview.
8. **A second, harder variation** of the idea with its own worked example and question.
9. **Your turn**: `arrange`, then the `complete` exercise, then the `write` exercise.
10. **`explain`**: one why-question.
11. **How to recognise it**: the signals in a problem statement, one case where the idea does not apply, and a
    closing line that names the gym exercises in `leads_to`.

Sizes: 30 to 45 minutes; 5 to 7 questions (at least two `predict`, at least two `quiz`, one `explain`); one or two
`run` blocks; one or two `trace` blocks; in lessons on linked nodes, trees, heaps, grids, graphs and tables one or
two `hand` blocks; one `arrange`; one or two `note`s.

Choose the drawing that shows the idea, and only that one. A table that fills (`table=`) is the whole point of a
lesson on dynamic programming; a graph with the visited nodes shaded is the point of a lesson on a search. A
trace that draws three structures at once shows none of them.

## Writing

- British spelling. Second person. Short sentences. Plain words: "use", not "leverage"; "costs", not "incurs".
- Define each term in the sentence where it first appears.
- One idea per section, with a heading that says what the section shows.
- Show state, do not describe it: trace tables, before and after, the dict after each round.
- Prefer small, plain examples (short lists of small integers) to realistic ones. The reader should be able to
  hold the whole example in their head.
- Say what things cost every time you introduce an operation.
- Every ```` ```python ```` block in the prose must be valid Python, because `selfcheck` compiles it. Tag fragments,
  output and pseudo-code as ```` ```text ````.
- Code is ASCII. Prose may use `→`, `²`, `≤`.
- Keep code and diagram lines within 100 characters. Wider lines scroll sideways in the page (`selfcheck` warns).
- Put an empty line before every list, and never let a wrapped line of a paragraph start with `1. `, `- ` or
  `* `: Markdown would start a list there (`selfcheck` warns).
- Put "guess first, a wrong answer is fine" in the paragraph before an opening question, not in its prompt: the
  prompt comes back alone in reviews.
- Use a `trace` block where a structure changes step by step, and tables or ```` ```text ```` diagrams for the rest.
  Linked nodes, trees, heaps, grids, graphs, arrays and the calls of a recursion are drawn (see "trace").
- Refer to gym exercises by id (`alg02`); the GUI turns ids into links.

## Checking

```bash
.venv/bin/python gym.py selfcheck 03_hashing
```

checks the lessons in that module (header, blocks, every question has feedback, every code block compiles and
runs, predict output is stable, every trace can be stepped through and its questions answered, every move of a
by-hand block can be made on what is drawn, a lab's tests are grouped by step), the module's
`placement.md` and `patterns.md`, and the exercises (the solution passes, the fresh stub fails every test).
`selfcheck learn` checks all lessons. Then read the lesson in the GUI (`python gym.py gui`, Learn) at least once
in the check-first view (`#learn/<id>/check`): if a question cannot be answered there without the prose, that is
fine; if it cannot be answered **with** the prose, fix it.

Run `python gym.py build` once the exercises are final, so the stubs exist in `exercises/learn/`.
