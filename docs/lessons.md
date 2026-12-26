# Learn first, then drill

[← Back to the README](../README.md)

The gym assumes you already know what a hash map, broadcasting or attention is. When you do not, start in **Learn**
(the GUI tab, or `python gym.py learn`). A lesson takes 30 to 50 minutes and teaches one idea; the gym then drills it.
A lab, in which you build a structure yourself, takes about an hour. The course has two parts that you can take in
either order, each with its own next lesson and its own placement check: together 95 lessons, about 73 hours, of which
the 84 that the course counts as core take about 64.

**Data structures and algorithms** (62 lessons, about 45 hours)

| Module | Lessons | What you can do afterwards |
|---|---|---|
| [How Python runs your code](../learn/00_how_python_runs/) | run1–run3 | Predict what code does: names and objects, changing versus copying, calls and loops traced by hand |
| [Cost: counting steps](../learn/01_cost/) | cost1–cost2 | Read code for its time and space cost, and tell from the size of n which cost is fast enough |
| [Python's built-in structures](../learn/02_python_structures/) | pyds1–pyds7, lab1 | Choose between list, str, tuple, dict, set, deque and heap by what each operation costs; sort and binary-search; pack lists into one line and get them back; build a dynamic array |
| [Hashing: pay memory, save time](../learn/03_hashing/) | hash1–hash4, lab2 | Replace a nested loop with a set or dict: seen-before checks, counting and grouping, running totals, chains walked only from their starts; build a hash map |
| [Two pointers and sliding windows](../learn/04_two_pointers_windows/) | two1–two2, win1–win2 | Walk a sorted list from both ends, decide which pointer moves, and keep a window's summary up to date instead of recomputing it |
| [Stacks and queues](../learn/05_stacks_queues/) | stk1–stk3 | Match and undo with a stack, find the next greater value with a stack that stays sorted, and keep a window's best value in a deque |
| [Binary search](../learn/06_binary_search/) | bs1–bs3 | Find the first position where a condition turns true, decide which half to keep, and search over the answer instead of over the list |
| [Linked lists](../learn/07_linked_lists/) | link1–link3, lab3 | Walk a chain of nodes, rewire it without losing the rest, use a dummy node and two pointers at different speeds; build a doubly linked deque |
| [Recursion](../learn/08_recursion/) | rec1–rec2 | Read a recursive function as a stack of waiting calls, write a base case and a smaller call, and count the calls of a recursion that branches |
| [Trees](../learn/09_trees/) | tree1–tree4 | Solve a tree problem as "this node plus two smaller trees", walk a tree depth first and level by level, use the order of a search tree, and return one thing while recording another |
| [Heaps](../learn/10_heaps/) | heap1–heap3, lab4 | Push and pop on the tree inside the list, keep the best k of a stream, take the next item of several sorted sources, keep a stream split in two; build a binary heap |
| [Sorting and intervals](../learn/11_sorting_intervals/) | sort1, intv1–intv2 | Explain merge sort and quicksort and what they cost; sort intervals and sweep them once; turn intervals into events, or walk two sorted lists together |
| [Graphs](../learn/12_graphs/) | graph1–graph5, lab5 | Store a graph and walk it without going round in circles; treat a grid as a graph; find the fewest steps with a queue, an order that respects dependencies, and the cheapest route with a heap; build union-find |
| [Backtracking](../learn/13_backtracking/) | back1–back2 | List every sequence or selection with one path that grows and shrinks; cut hopeless branches before going down them; search a grid for a path |
| [Dynamic programming](../learn/14_dynamic_programming/) | dp1–dp5 | Turn a recursion that repeats its calls into a table: say what a cell means, which cells it needs, where it starts, the order, and where the answer is |
| [Greedy passes, matrices, bits and a trie](../learn/15_greedy_matrices_bits/) | greedy1, mat1, bits1, lab6 | Solve a problem in one pass that carries one number, and argue why that is safe; mirror and walk a matrix by index arithmetic; work with single bits; build a trie that counts |

If you work in C++ or Rust, you also see one of these, and the two modules on Python itself become optional:

| Module | Lessons | What you can do afterwards |
|---|---|---|
| [How C++ runs your code](../learn/00c_how_cpp_runs/) | cpp1–cpp3 | Say when something is copied, follow pointers safely, avoid overflow and undefined behaviour, and choose a container by its cost |
| [How Rust runs your code](../learn/00r_how_rust_runs/) | rust1–rust4 | Move, borrow and clone on purpose, work with `Option`, choose a container by its cost, and build lists and trees with `Box` and `Rc<RefCell>` |

**NumPy, PyTorch and model architectures** (33 lessons, about 28 hours)

| Module | Lessons | What you can do afterwards |
|---|---|---|
| [Arrays: shapes, axes, broadcasting](../learn/16_arrays/) | arr1–arr5 | Say what every operation does to a shape, which results share memory, how shapes stretch, and select, rank and sum by group without a loop |
| [From loops to array expressions](../learn/17_vectorising/) | vec1–vec6 | Name axes with einsum, lay windows over a sequence, compute with logs, derive and check a gradient, turn uniform numbers into any distribution, solve and project |
| [Tensors and autograd](../learn/18_tensors/) | ten1–ten4, lab7 | Move from arrays to tensors, gather and scatter, say what autograd records and when a gradient stops; build a tiny autograd |
| [Modules and training](../learn/19_training/) | mod1–mod6 | Write a module, a training loop, a padded batch, an optimiser step and a loss from the formula, and know what breaks when a line is missing |
| [Transformers](../learn/20_transformers/) | att1–att6 | Explain attention as a soft lookup, mask it, stack it into a model, tell positions apart, and generate quickly and well |
| [Model families](../learn/21_model_families/) | gen1–gen5 | Explain what a model is fed, gates and experts, small changes to a big model, latent variables and learning to remove noise |

How a lesson works:

* **You answer as you read.** *Predict* what a program prints, pick an option in a *check* (each wrong option
  tells you which belief to revisit), put shuffled lines *in order*, and *explain* one thing in your own words.
  Answers and explanations appear only after you have tried.
* **Step through.** Where a program is worth watching, press *Start stepping*: the page runs it one line at a
  time and draws every variable, with pointers under the list they index, the part of a list still in play
  shaded, the top of a stack and both ends of a queue labelled, and names that share one object grouped. Each
  step says in a sentence what just happened. At chosen lines it stops and asks what a value will be *before*
  showing it. Arrow keys step back and forth; nothing here is graded. Linked nodes are drawn as boxes that stay
  put while their arrows move, trees as trees, a heap as the list and the tree it stands for, and a recursive
  function as its stack of waiting calls next to the tree of all calls made so far. A grid is drawn as a grid
  with the current cell ringed, a table of a dynamic programme with the cells that the next line reads and
  writes marked, a graph as nodes and edges with each node's distance or count written on it, intervals as bars
  on a time line, and a trie as a tree of letters. An array or a tensor is drawn as its cells with its shape and
  number type, says which other name it shares memory with, shades the cells that a mask or an index picks, and
  shows the gradient under a tensor that has one.
* **By hand.** Where the idea is a procedure (the order of a tree walk, rewiring a linked list, sifting a value
  through a heap, a breadth-first search, reading a path back from a finished table), you do it yourself on the
  drawing: click the node, grid cell or interval that comes next, the two cells that swap, the arrow that must
  change. Every move is checked, and you must also say when nothing is left to do. There is
  no code to read while you do it, so it shows whether you can run the algorithm in your head, which is what
  writing it requires.
* **Build it.** Seven modules have a lab in which you implement a structure from nothing, step by step, in one
  file: a dynamic array, a hash map, a linked deque, a binary heap, union-find, a trie that counts, and a tiny
  autograd. The lab shows the design and the rules the structure must keep, never the code. The tests are grouped by
  step, so step 1 turns green while the later steps are still red.
* **Fading help.** Each idea goes from a worked example, to an exercise where you fill in the missing lines, to
  one you write from an empty function. These exercises open in the normal editor with tests and hints, but
  without a clock and outside the redo schedule.
* **Done means shown, not read.** A lesson is done when every question is answered, every by-hand exercise is
  finished and the exercise you write yourself passes.
* **It comes back.** Three questions from each finished lesson return after 3, 7, 21 and 60 days (2 days after a
  miss), mixed across lessons. Passing a gym exercise the lesson leads to counts as practice and postpones them.
* **Three starting levels**, asked once and changeable: new to programming (starts with how Python runs code),
  comfortable in Python (starts with cost), or refreshing (each lesson opens with its questions and exercise
  only; get them right first time and it counts as *tested out*). Every lesson stays open to everyone, and
  prerequisites are advice, never locks.
* **Not sure where you stand? Take the placement check** (about 15 minutes, `python gym.py learn --placement`):
  two or three questions per module, one try each, and "I do not know yet" is a good answer. Each part of the
  course has its own check (`--part tensors` for the second one). It stops early once
  the questions get ahead of you, then proposes a level and, module by module, whether to skip it, open it as a
  quick check, or study it in full. You can change every line of the proposal. Three questions cannot prove
  that you know a module: it is a shortcut for routing, not a test.
* **A plan by weeks and hours.** Say how many hours a week you have and in how many weeks you want to be done
  (`python gym.py learn --plan --hours 5 --weeks 8`, or *plan your weeks* on the Learn page). The planner lays the lessons
  you have left over the weeks in course order, leaves a tenth of every week free for the reviews that come
  back, and tells you plainly when the rest does not fit and how many hours a week it would take. Each lesson
  is marked *core* or *deeper*: the eleven deeper ones (for example how sorting works, weighted graphs, bits, writing a
  backward pass yourself) are left out of the plan unless you add `--deep`. A plan covers both parts of the
  course, or one of them (`--part algorithms`). Today shows which week you are in and
  whether you are on track. Nothing is locked by the plan, and `--plan off` removes it.
* **Which technique fits?** From the hashing module on, finished lessons unlock short problem descriptions. A
  round mixes them across lessons and asks only for the plan (a set? two pointers? a stack?), with feedback on
  every option. Recognising the pattern in an unfamiliar problem is the hard part of an interview, and a lesson
  on its own cannot train it, because inside a lesson you already know which pattern is coming
  (`python gym.py learn --patterns`).
* **A gentler first pass in the gym.** If you said that the material is new to you, the first pass of a gym
  exercise gets a longer target: twice the printed time for "new to programming", one and a half times for
  "comfortable in Python". Hints are paced by the longer target too. Redos and mock rounds always use the
  printed time.
* Each lesson ends by naming the gym exercises it prepares, and those exercises link back to the lesson.

Lessons are locked during a mock round, like hints and pattern guides.
