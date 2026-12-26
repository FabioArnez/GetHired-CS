# GetHired-CS

A gym for technical interviews in computer science: data structures and algorithms, and the machine-learning side of
research-scientist and research-engineer roles. It runs on your computer and keeps your progress there. It covers:

- **lessons** that teach the data structures and patterns first, for when a topic is new to you;
- LeetCode-style algorithms, organised by pattern, in Python, C++ or Rust;
- NumPy and PyTorch implementation drills, from softmax to SIGReg, KV caches and CEM planners;
- ML debugging;
- `torch.distributed` mechanics that run on a laptop;
- theory flashcards.

Every exercise has four parts:

- a **stub** you fill in;
- **tests** that check it;
- **progressive hints**;
- a **reference solution** whose notes cover complexity, pitfalls and the follow-up questions interviewers ask next.

**244 exercises in 11 tracks (the 93 algorithm ones also in C++ and Rust) · 95 lessons (7 more on how C++ and Rust run) · 475 theory questions · a CLI that times you, schedules
redos and runs mock rounds.**

## Quick start

```bash
git clone https://github.com/FabioArnez/GetHired-CS.git
cd GetHired-CS
uv sync                          # Python 3.12 venv with numpy, torch, pytest
source .venv/bin/activate        # or prefix commands with `uv run`

python gym.py                    # progress + what to do next
python gym.py start alg01        # read the problem, start the clock
#   ...edit exercises/01_algorithms/01_arrays_hashing/alg01_two_sum.py...
python gym.py test alg01         # run the tests; a pass is recorded with your time
```

Prefer a graphical interface while you learn? Run `python gym.py gui`. It opens a local page in your browser with:

- the list of exercises or lessons, a code editor and the problem statement; drag the borders between them to resize the side
  columns (double-click a border to reset it), and the widths are remembered;
- **Run tests**: failures show the input, the expected value, what you returned and the call itself, which a button puts
  into Try it. Compile errors are marked on their line in the editor;
- **Try it**: call your function on your own inputs and see what it returns and prints. In C++ and Rust you can write the
  call as in that language or as in Python;
- **Steps**: an interview checklist (clarify → examples → brute force → optimise → code → test → complexity) with
  notes saved in `.gym/notes/<id>.md`;
- **Pattern guide**: the template for this kind of problem, next to the problem;
- **My code**: your answers to this problem in every language, and your earlier attempts. While you redo a problem, an
  earlier answer that passed is hidden: opening it counts as a look at the solution;
- hints paced to the target time, a timer, and after passing a side-by-side **compare** with the reference and its
  Notes, the same problem in the next language, and a line for the trick in your own words, which you see again after the next
  pass;
- **Learn**: lessons on algorithms, NumPy, PyTorch and model architectures with questions you answer as you read,
  programs you step through line by line while the variables are drawn, small editors to run code, and exercises that
  open in the same editor (see [Learn first, then drill](#learn-first-then-drill));
- **Today**: your daily session from PLAN.md as a checklist (redos due and why, algorithm and ML suggestions,
  5 flashcards) that ticks off as you go;
- **Progress**: per-track bars, patterns by language (hints, peeks, time against the target), the patterns you are least sure
  of with their lessons, streak, activity, and whether your redos get faster;
- **Mock interview**: random problems from fresh stubs with one countdown; hints, solutions and pattern guides are
  **locked** until you finish the round (the CLI respects the lock too);
- **Flashcards**: the theory banks with rendered maths, self-grading, and missed cards first. Those who use C++ or Rust also get "does this
  compile, and what does it print?" for that language.
- **Cheat sheets**: Python, algorithm templates, C++, Rust, NumPy and PyTorch on one searchable page each. The **Cheat sheet**
  tab next to the problem opens the sheet for the exercise's track; <kbd>⌘/Ctrl</kbd>+<kbd>K</kbd> jumps to its search
  box, which keeps only the matching table rows and snippets. Locked during mock rounds, like the pattern guides.

It edits the same files in `exercises/` and shares progress with the CLI, so you can switch between the two at any time.
It works offline: the editor, Markdown and maths libraries are bundled in `gymlib/web/vendor/` (MIT licensed; see its
README for versions and checksums).

Then follow [PLAN.md](PLAN.md): a daily 90-minute session, a ten-week programme, and 7-day sprints by kind of interview.

## The workout loop

```
start ──► think out loud ──► code ──► test ──► pass ──► read solution + Notes ──► redo in 3 / 7 / 21 / 60 days
                               ▲          │
                               └── hint ◄─┘ (after the target time)
```

* `start ID` prints the problem, the file to edit and the target time, and starts the clock.
* `test ID` runs pytest on your file. A pass is logged with its time, the hints used and whether you peeked at the solution.
* A clean pass comes back for a redo after 3, then 7, 21 and 60 days. A pass that needed hints, the solution, or more
  than 1.5× the target time comes back after 2 days. `review` lists what is due and `start ID --fresh` gives you a
  clean stub, with your old attempt backed up in `.gym/attempts/`.
* `mock` picks random problems, resets them and gives you a deadline, so you can rehearse under interview conditions.

## C++ and Rust

Everything on data structures and algorithms can also be done in C++ or Rust: the 93 algorithm exercises, mock rounds
on them, and the first part of the lessons. NumPy, PyTorch and the other tracks stay in Python.

```bash
python gym.py lang cpp           # or rust, or python; the GUI has the same switch in its top bar
python gym.py start alg01        # now creates and shows alg01_two_sum.cpp, next to the Python file
python gym.py test alg01         # compiles it and runs the same tests
python gym.py start alg01 --lang rust   # one command in another language
```

You need a compiler: `clang++` with C++20 (on a Mac: `xcode-select --install`), or `rustc` 1.88 or newer from
[rustup.rs](https://rustup.rs). Nothing else is installed or downloaded. If a compiler is missing, the gym says so and the
rest goes on working.

* **One problem, one set of tests.** The Python tests call your compiled function, so a failure looks the same as in
  Python: the input, the expected value and what you returned. A panic, an index out of range, an overflow or a null
  pointer is reported with its line.
* **Types.** Each statement ends with a short note on the types in that language. Lists and trees use the node types that
  interview sites use (`ListNode*`, `Option<Box<ListNode>>`, `Option<Rc<RefCell<TreeNode>>>`). A link above each statement,
  and beside the programs of the lessons, shows what `gym.hpp` (or `use gym::*;` in Rust) gives you and what you would write
  yourself without the gym.
* **Slow answers are refused.** A compiled brute force can beat a time limit made for Python. So a test that takes your
  code more than 50 ms is compared with the reference solution in the same language, and fails if yours needs more than 15
  times as long.
* **Progress is kept per language.** alg01 in Rust has its own clock, passes and redos. A lesson counts as done
  once you have written its exercise in any language.
* **Help in your language.** Hints, pattern guides, algorithm templates and cheat sheets are there in all three languages; where
  a block of code exists in several, tabs switch between them. The GUI asks how well you know the language, and gives a first
  attempt more time if it is new to you.
* **Lessons.** Each lesson adds a part for your language: its main program, which you can run and change (also from the place
  where the lesson teaches it), and what works differently from Python. Two short modules, [How C++ runs your code](learn/00c_how_cpp_runs/) and
  [How Rust runs your code](learn/00r_how_rust_runs/), take the place of the modules on Python itself. Step-throughs, by-hand
  exercises and most questions are shared and stay in simple Python.

## Learn first, then drill

The gym assumes you already know what a hash map, broadcasting or attention is. When you do not, start in **Learn**
(the GUI tab, or `python gym.py learn`). A lesson takes 30 to 50 minutes and teaches one idea; the gym then drills it.
A lab, in which you build a structure yourself, takes about an hour. The course has two parts that you can take in
either order, each with its own next lesson and its own placement check: together 95 lessons, about 73 hours, of which
the 84 that the course counts as core take about 64.

**Data structures and algorithms** (62 lessons, about 45 hours)

| Module | Lessons | What you can do afterwards |
|---|---|---|
| [How Python runs your code](learn/00_how_python_runs/) | run1–run3 | Predict what code does: names and objects, changing versus copying, calls and loops traced by hand |
| [Cost: counting steps](learn/01_cost/) | cost1–cost2 | Read code for its time and space cost, and tell from the size of n which cost is fast enough |
| [Python's built-in structures](learn/02_python_structures/) | pyds1–pyds7, lab1 | Choose between list, str, tuple, dict, set, deque and heap by what each operation costs; sort and binary-search; pack lists into one line and get them back; build a dynamic array |
| [Hashing: pay memory, save time](learn/03_hashing/) | hash1–hash4, lab2 | Replace a nested loop with a set or dict: seen-before checks, counting and grouping, running totals, chains walked only from their starts; build a hash map |
| [Two pointers and sliding windows](learn/04_two_pointers_windows/) | two1–two2, win1–win2 | Walk a sorted list from both ends, decide which pointer moves, and keep a window's summary up to date instead of recomputing it |
| [Stacks and queues](learn/05_stacks_queues/) | stk1–stk3 | Match and undo with a stack, find the next greater value with a stack that stays sorted, and keep a window's best value in a deque |
| [Binary search](learn/06_binary_search/) | bs1–bs3 | Find the first position where a condition turns true, decide which half to keep, and search over the answer instead of over the list |
| [Linked lists](learn/07_linked_lists/) | link1–link3, lab3 | Walk a chain of nodes, rewire it without losing the rest, use a dummy node and two pointers at different speeds; build a doubly linked deque |
| [Recursion](learn/08_recursion/) | rec1–rec2 | Read a recursive function as a stack of waiting calls, write a base case and a smaller call, and count the calls of a recursion that branches |
| [Trees](learn/09_trees/) | tree1–tree4 | Solve a tree problem as "this node plus two smaller trees", walk a tree depth first and level by level, use the order of a search tree, and return one thing while recording another |
| [Heaps](learn/10_heaps/) | heap1–heap3, lab4 | Push and pop on the tree inside the list, keep the best k of a stream, take the next item of several sorted sources, keep a stream split in two; build a binary heap |
| [Sorting and intervals](learn/11_sorting_intervals/) | sort1, intv1–intv2 | Explain merge sort and quicksort and what they cost; sort intervals and sweep them once; turn intervals into events, or walk two sorted lists together |
| [Graphs](learn/12_graphs/) | graph1–graph5, lab5 | Store a graph and walk it without going round in circles; treat a grid as a graph; find the fewest steps with a queue, an order that respects dependencies, and the cheapest route with a heap; build union-find |
| [Backtracking](learn/13_backtracking/) | back1–back2 | List every sequence or selection with one path that grows and shrinks; cut hopeless branches before going down them; search a grid for a path |
| [Dynamic programming](learn/14_dynamic_programming/) | dp1–dp5 | Turn a recursion that repeats its calls into a table: say what a cell means, which cells it needs, where it starts, the order, and where the answer is |
| [Greedy passes, matrices, bits and a trie](learn/15_greedy_matrices_bits/) | greedy1, mat1, bits1, lab6 | Solve a problem in one pass that carries one number, and argue why that is safe; mirror and walk a matrix by index arithmetic; work with single bits; build a trie that counts |

If you work in C++ or Rust, you also see one of these, and the two modules on Python itself become optional:

| Module | Lessons | What you can do afterwards |
|---|---|---|
| [How C++ runs your code](learn/00c_how_cpp_runs/) | cpp1–cpp3 | Say when something is copied, follow pointers safely, avoid overflow and undefined behaviour, and choose a container by its cost |
| [How Rust runs your code](learn/00r_how_rust_runs/) | rust1–rust4 | Move, borrow and clone on purpose, work with `Option`, choose a container by its cost, and build lists and trees with `Box` and `Rc<RefCell>` |

**NumPy, PyTorch and model architectures** (33 lessons, about 28 hours)

| Module | Lessons | What you can do afterwards |
|---|---|---|
| [Arrays: shapes, axes, broadcasting](learn/16_arrays/) | arr1–arr5 | Say what every operation does to a shape, which results share memory, how shapes stretch, and select, rank and sum by group without a loop |
| [From loops to array expressions](learn/17_vectorising/) | vec1–vec6 | Name axes with einsum, lay windows over a sequence, compute with logs, derive and check a gradient, turn uniform numbers into any distribution, solve and project |
| [Tensors and autograd](learn/18_tensors/) | ten1–ten4, lab7 | Move from arrays to tensors, gather and scatter, say what autograd records and when a gradient stops; build a tiny autograd |
| [Modules and training](learn/19_training/) | mod1–mod6 | Write a module, a training loop, a padded batch, an optimiser step and a loss from the formula, and know what breaks when a line is missing |
| [Transformers](learn/20_transformers/) | att1–att6 | Explain attention as a soft lookup, mask it, stack it into a model, tell positions apart, and generate quickly and well |
| [Model families](learn/21_model_families/) | gen1–gen5 | Explain what a model is fed, gates and experts, small changes to a big model, latent variables and learning to remove noise |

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

## Tracks

| # | Track | Exercises | What it trains |
|---|---|---|---|
| 00 | [Python warm-ups](exercises/00_python_warmups/) | py01–py14 | The Python idioms and standard library that LeetCode-style answers rely on |
| 01 | [Algorithms](exercises/01_algorithms/) | alg01–alg93 | 13 patterns, from hashing to DP; each folder has a pattern guide |
| 02 | [NumPy](exercises/02_numpy/) | np01–np24 | Broadcasting, vectorisation, classic ML from scratch, matrix inversion, numerical KL, the Epps–Pulley statistic |
| 03 | [PyTorch basics](exercises/03_pytorch_basics/) | pt01–pt18 | Tensors, autograd, modules, training loops, optimisers, losses, normalisation, Tensor Puzzles |
| 04 | [Architectures](exercises/04_architectures/) | ar01–ar20 | Attention, transformers, RoPE, GQA, KV cache, decoding, beam search and speculative decoding, MoE, ViT, LoRA, VAE, DDPM, BPE |
| 05 | [SSL & world models](exercises/05_ssl_world_models/) | wm01–wm14 | InfoNCE, VICReg, SIGReg, EMA-JEPA and LeWM steps, CEM/MPPI, constrained and epistemic planning |
| 06 | [Uncertainty & reliability](exercises/06_uncertainty_reliability/) | un01–un15 | Calibration (classification and regression), recalibration, OoD scores, conformal prediction, bootstrap, quantisation noise |
| 07 | [RL, control & robotics](exercises/07_rl_control/) | rl01–rl16 | GAE, PPO, DQN, SAC, PID, Kalman/EKF, LQR, rotations, arm kinematics/IK, camera geometry, action chunking, a flow-matching policy |
| 08 | [Debugging](exercises/08_debugging/) | db01–db12 | Find the planted bugs in scripts that look plausible |
| 09 | [Distributed & scale](exercises/09_distributed_scale/) | ds01–ds07 | Collectives, data parallelism, distributed InfoNCE, DDP-correct SIGReg, ring all-reduce, memory arithmetic |
| 10 | [Practical engineering](exercises/10_practical_engineering/) | pe01–pe11 | Class-design rounds in CodeSignal-style levels: KV store with TTL and transactions, in-memory file system, profiler traces, syncing to a flaky DB, a thread-safe queue, duplicate files, a concurrent crawler, rate limiters, a task scheduler, streaming statistics, a JSON parser |

Plus [theory/](theory/): eleven question banks with collapsible answers (ML fundamentals, probability & statistics,
linear algebra & calculus, deep learning & LLMs, SSL & world models, uncertainty & safety, RL & robotics, distributed
training, ML system design, and small programs in C++ and in Rust). Drill them with `python gym.py quiz`.

## Commands

| Command | What it does |
|---|---|
| `python gym.py` | Overview: progress per track, next exercises, reviews due |
| `python gym.py list [TRACK]` | All exercises with status (· new, … in progress, ✓ solved, ↻ due) |
| `python gym.py start ID [--fresh]` | Show the problem and start the clock (`--fresh`: clean stub, old attempt backed up) |
| `python gym.py test ID [-v]` | Run the tests on your attempt; records a pass |
| `python gym.py hint ID` | Reveal the next hint (2–4 per exercise) |
| `python gym.py solution ID` | Show the reference solution and Notes |
| `python gym.py takeaway ID ["one line"]` | Keep the trick of a problem in your own words, or show it; you see it again after the next pass |
| `python gym.py reset ID` | Fresh stub for a redo (attempt backed up) |
| `python gym.py next [TRACK]` | Suggest the next algorithm and ML exercise |
| `python gym.py review [--days N]` | Exercises due for spaced repetition |
| `python gym.py mock [--track T] [--n 2] [--minutes 45] [--difficulty medium]` | Timed mock round from fresh stubs; hints/solutions locked until `mock --end` (or `--abandon`) |
| `python gym.py lang [python\|cpp\|rust]` | The language for data structures and algorithms; `--lang` on `start`, `test`, `hint`, `solution`, `reset` and `mock` changes it for one command |
| `python gym.py progress` | Progress bars, streak, weekly passes |
| `python gym.py quiz [TOPIC] [--n 5] [--core] [--list]` | Theory flashcards; missed cards come back first |
| `python gym.py learn [LESSON] [--review] [--placement] [--patterns] [--plan [off] [--hours H --weeks W] [--deep]] [--part algorithms\|tensors] [--level new\|standard\|refresh] [--knows new\|used] [--full]` | Lessons: the course map, one lesson in the terminal, the questions that are due for review, the placement check, a round of "which technique fits?", or your plan by weeks and hours |
| `python gym.py cheat [SHEET] [WORDS...]` | Cheat sheets in the terminal: `cheat` lists them, `cheat numpy` prints one, `cheat np einsum` or `cheat gather` searches |
| `python gym.py gui [--port 8765] [--no-browser]` | Local web GUI: editor, tests, paced hints, timer, solution |

Track filters are loose: `alg`, `numpy`, `05`, `wm`, `trees`, `graphs`, `dynamic` all work.

## How an exercise file reads

Each exercise file starts with the problem statement: the skills it trains, why it comes up in interviews, the exact
interface (names, types, shapes), examples, and the target complexity. Below it are the signatures, with
`# TODO: your code here` / `raise NotImplementedError` where your code goes. Some ML stubs include scaffolding (for
example `__init__` attribute names the tests rely on). Debugging stubs contain working-looking code with planted bugs.

Tests live in `tests/` and mirror the exercise path. They compare your code with brute force or PyTorch references
and print what was expected on which input. Run them through `gym.py test` (which records progress) or directly with
`pytest tests/02_numpy/test_np02_stable_softmax.py`.

## Layout

```
GetHired-CS/
├── gym.py                  the CLI
├── PLAN.md                 daily session, ten-week programme, sprints, readiness checks
├── exercises/              ← you work here (generated stubs + track/pattern guides)
├── solutions/              reference solutions (source of truth for stubs, hints and Notes)
├── tests/                  pytest files, one per exercise
├── learn/                  lessons (Markdown with questions); their exercises are in solutions/learn/
├── theory/                 question banks for `gym.py quiz`
├── cheatsheets/            quick-reference sheets: python, algorithms, cpp, rust, numpy, pytorch (GUI tab + `gym.py cheat`)
├── gymlib/                 internals (service layer, loader, stubs, progress, lessons, distributed harness, quiz, web GUI)
├── tooling_tests/          tests of the GUI and CLI themselves (run: pytest tooling_tests)
├── AUTHORING.md            how to add exercises
└── .gym/                   your progress and backed-up attempts (git-ignored by default)
```

## Adding or fixing exercises

See [AUTHORING.md](AUTHORING.md). In short: write `solutions/<track>/<id>_<slug>.py` with `# >>> SOLUTION` markers and
`HINTS`, and `tests/<track>/test_<id>_<slug>.py`. Then run:

```bash
python gym.py selfcheck <track>   # solutions pass, fresh stubs fail, headers parse
python gym.py build               # create the new stub in exercises/
```

`selfcheck` with no argument validates the whole gym. `selfcheck --lang cpp` and `--lang rust` do the same for the C++ and Rust
versions, which are files next to the Python solution (`alg01_two_sum.cpp`, `alg01_two_sum.rs`).

Lessons have their own guide, [learn/AUTHORING.md](learn/AUTHORING.md): the file format, the kinds of question, and
how to build a lesson that works for a beginner and still lets an experienced reader test out. `selfcheck learn`
validates them (every question has feedback, every snippet runs, predicted output is stable, every step-through
program runs the same way twice and reaches each of its questions). `python gym.py learn LESSON --steps` prints a
lesson's step-through blocks as text, with the answers, without touching your progress.

## Licence

[MIT](LICENSE). Work by others that is included here is listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
