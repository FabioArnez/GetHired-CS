# Authoring exercises

Lessons (the Learn mode) have their own guide in [learn/AUTHORING.md](learn/AUTHORING.md); the exercises inside
lessons follow the rules below.

How to add an exercise to the gym. Read this once, then copy the closest gold example:

| Kind | Gold example (solution + test) |
|---|---|
| Algorithm (pure Python) | `solutions/01_algorithms/01_arrays_hashing/alg01_two_sum.py` |
| NumPy | `solutions/02_numpy/np02_stable_softmax.py` |
| PyTorch module | `solutions/04_architectures/ar02_multi_head_attention.py` |
| Debugging (buggy stub) | `solutions/08_debugging/db01_classifier_wont_learn.py` |
| Distributed (2 CPU processes) | `solutions/09_distributed_scale/ds02_collectives_101.py` |

Tests mirror the path under `tests/` with a `test_` prefix.

## 1. Three files per exercise

```
solutions/<track>/[<group>/]<id>_<slug>.py        reference solution = single source of truth
tests/<track>/[<group>/]test_<id>_<slug>.py       pytest file
exercises/<track>/[<group>/]<id>_<slug>.py        GENERATED stub (python gym.py build) — never hand-edit
```

* `<id>` is a lowercase prefix plus two digits (`alg07`, `np12`, `wm03`) and must match the header line.
* `<slug>` is lowercase snake_case, short (`longest_consecutive_sequence`).

## 2. The solution file

```python
"""<id> · <Title>  (<easy|medium|hard> · <N> min)

<Skills/Pattern line>                               Similar: <LeetCode N | paper | "">
Why it matters: <1–3 lines: the skill it trains and why it comes up in the target interviews>

Problem
-------
<Precise statement in your own words. Name every function/class/attribute the tests use,
with argument types, shapes and return type. State conventions (True = may attend, etc.).>

Examples
--------
    f(...)  ->  ...

Constraints            (algorithms)   /   Shapes   (ML)
-----------
...

Aim for
-------
<Target complexity / "no Python loops" / what to say out loud.>
"""

from __future__ import annotations

import ...            # only what the stub also needs; approach-revealing imports go in a HIDE block

# >>> HIDE
HINTS = [
    "Hint 1: a nudge (what to notice).",
    "Hint 2: the key idea.",
    "Hint 3: almost the recipe.",
]
# <<< HIDE


def function(...) -> ...:
    # >>> SOLUTION
    ...reference implementation, commented where an interviewer would ask "why?"...
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity, pitfalls, follow-up questions interviewers ask, and the talking points.
# <<< HIDE
```

**Header line**: exactly `<id> · <Title>  (<difficulty> · <N> min)` (middle dot `·`, two spaces before `(`).
It is parsed by `gymlib/catalog.py`. `<N>` is a realistic interview target for someone fluent.

**Markers** (own line, `# ` + marker, indented like the code they wrap):

* `# >>> SOLUTION` … `# <<< SOLUTION` → replaced in the stub by `# TODO: your code here` + `raise NotImplementedError`.
* Optional `# === STUB` inside a SOLUTION block: everything after it is the stub's code instead of the default,
  written commented out with `# ` so the solution still runs (`# # text` → a comment in the stub). Use it for:
  scaffolding (e.g. `__init__` bodies with the attribute names), and the **buggy code in `08_debugging`**.
* `# >>> HIDE` … `# <<< HIDE` → removed from the stub. Holds `HINTS`, `Notes`, and imports/helpers that give the
  approach away.
* A module-level SOLUTION block needs a `# === STUB` section (a module-level `raise` would break imports).
* Every public function/method the user writes gets its own SOLUTION block. Given helpers stay unmarked.
* Markers cannot nest. Keep `super().__init__()` outside the block.

**HINTS**: 2–4 progressive strings (nudge → key idea → near-recipe). Shown one at a time by `gym.py hint`.

**Notes** (HIDE block at the end): complexity; common bugs; the 2–4 follow-up questions an interviewer asks next and
short answers; links to related exercise ids. This is where most of the learning happens after a pass — write it well.

## 3. The test file

```python
from gymlib.loader import load_for

m = load_for(__file__)        # the user's attempt, or the reference, or a fresh stub


def test_examples():
    assert m.function(...) == ...
```

Rules — `python gym.py selfcheck` enforces the first two:

1. **Every test passes on the solution.**
2. **Every test fails on the fresh stub** (i.e. calls stubbed code). In `08_debugging`, at least one test must fail
   on the buggy stub and, ideally, each bug is caught by some test.
3. **Prefer references over hand-computed constants**: brute force, `itertools`, `torch.nn.functional`, `nn.*`
   modules, `torch.linalg`, `np.linalg`. Plus the docstring examples, verbatim.
4. **Edge cases**: empty / single element / duplicates / negatives / ties / all-masked rows, as relevant.
5. **Randomized checks** with a fixed seed (`random.Random(1)`, `np.random.default_rng(0)`, `torch.Generator().manual_seed(0)`).
6. **Fast and CPU-only**: whole file well under 2 s; never use CUDA or MPS. Keep tensors small.
7. **Beginner-friendly failures**: assertion messages that say what was expected and on which input
   (`assert got == want, f"f({x}) = {got}, expected {want}"`). Use `np.testing.assert_allclose` /
   `torch.testing.assert_close` for floats.
8. **Beware `pytest.raises(RuntimeError)`**: `NotImplementedError` is a subclass, so it passes on the empty stub. Raise and catch a more specific error.
9. **Do not over-constrain**: accept any valid order when the problem allows it (sort before comparing); test
   behavior and the documented interface, not private helpers.
9. **Complexity checks** (optional, algorithms): one large input that a naive O(n²) solution would not finish in
   ~1 s, while the reference finishes in < 0.2 s. Use sparingly.
10. Training-style tests (a loss decreases, accuracy reached): tiny data, ≤ 300 steps, fixed seeds, thresholds with
    comfortable margins so they are not flaky.

## 4. Content and style

* **Pure Python** in `00_python_warmups` and `01_algorithms` (stdlib only). NumPy only in `02_numpy`. PyTorch
  elsewhere (NumPy allowed for data or references).
* Python ≥ 3.11, type hints, `from __future__ import annotations`.
* **Original wording.** Classic problems are fine, but write statements in your own words; reference the
  classic as `Similar: LeetCode 49`. Do not paste problem text from any site.
* **Honest "Why it matters"**: explain the skill and when it comes up (LLM labs, world-model/JEPA labs, robotics,
  AI-safety teams, FAANG-style coding loops). Do not claim that a specific company asks a specific question.
* The user is a strong ML researcher (uncertainty, OoD detection, JEPA theory, UAV robotics) but new to
  LeetCode-style practice: make statements unambiguous, examples concrete, and Notes explanatory.
* American spelling in prose (optimize, vectorized), ASCII in code.
* Group guide pages (e.g. algorithm patterns) go in `exercises/<track>/<group>/README.md`; track overviews in
  `exercises/<track>/README.md`. These are hand-written Markdown and are not generated.

## 5. Checking your work

```bash
.venv/bin/python gym.py selfcheck <group-or-track> [<group-or-track> ...]   # e.g. 03_sliding_window 04_stack
```

It generates fresh stubs in a temp directory, runs your tests on `solutions/` (all must pass) and on the stubs
(all must fail) and prints problems. `exercises/ stub missing` warnings are expected until the maintainer runs
`python gym.py build`. Do not edit `gym.py` or `gymlib/`; report tooling problems instead.

## 6. C++ and Rust versions (data structures and algorithms only)

An algorithm exercise can also be solved in C++ or Rust. Its solution in that language is a file with the same name
next to the Python one: `alg01_two_sum.cpp`, `alg01_two_sum.rs`. It holds only code and notes. The statement and the
hints come from the Python file, the tests are the same files, and no stub is committed: the gym writes it when the
exercise is first opened. Gold examples: `alg01_two_sum` (function), `alg20_min_stack` (class), `alg78_trie` (class
with its own node type), `alg31_reverse_linked_list` (nodes), `alg79_rotate_image` (changes its argument).

```cpp
// alg26 · First and Last Position in a Sorted Array        <- exactly "// <id> · <Title>" of the Python file
//
// Optional: what is different in this language. Shown at the end of the problem statement, and it stays in the stub,
// so it never gives the approach away. Markdown, one to four short lines.
#include "gym.hpp"

vector<int> search_range(const vector<int>& nums, int target) {
    // >>> SOLUTION
    ...
    // === STUB                 <- optional replacement, commented out with "// "; default: TODO + throw NotImplemented();
    // <<< SOLUTION
}

// >>> HIDE
// Notes
// -----
// Complexity: ...
// * What a C++ interviewer would talk about here. Not a translation of the Python notes.
// <<< HIDE
```

**How it runs** (`gymlib/bridge/`). The tests call `m.search_range(...)` as always. `m` is a stand-in that sends the
arguments to a small compiled program and returns its answer. So:

* Functions, classes and methods keep the names and the order of parameters of the Python version. `__init__` is the
  constructor (`pub fn new` in Rust), `__len__` is `size()` / `len()`, `__contains__` is `contains(x)`. Every name
  that has a SOLUTION block in the Python file must exist; helpers may have any name.
* The types are read from the signature you write. Known: the integer types, `bool`, `double`/`f64`, `char`,
  `string` / `String` / `&str`, `vector`/`Vec`/slices, `optional`/`Option`, `pair`/tuples, sets, maps, `[T; n]`
  (Rust), the node types, and functions (`function<int(int)>`, `Box<dyn FnMut() -> f64>`).
* Use `int` / `i32` where the values of the tests fit, and `long long` / `i64` where the statement or a test needs
  more. A value that does not fit is reported as an error, never cut off. Overflow stops the program.
* Read-only arguments: `const vector<int>&`, `const string&`; `&[i32]`, `&str`. A function that returns nothing and
  takes `vector<int>&` / `&mut Vec<i32>` changes its argument, and the test sees that. If a function returns a value
  *and* changes an argument, use `&mut` in Rust and the header line `// gym: changes its arguments` in C++.
* Where Python returns `X | None`, return `optional<X>` / `Option<X>`, a node pointer, or `Option<Box<ListNode>>`.
* `gym.hpp` includes the common headers, `using namespace std`, `ListNode`, `TreeNode` and `GraphNode` (raw pointers
  that own nothing). `use gym::*;` gives `ListNode` (`Option<Box<..>>`), `TreeNode` and `GraphNode` (`Rc<RefCell<..>>`)
  and `SharedNode` (a list that may contain a cycle). Write the struct in the header note when an exercise uses one.
  The page shows both files to the learner (`gymlib/given.py`), and turns `` `gym.hpp` `` and `` `use gym::*;` `` in a text into a link.
* A method whose name is a C++ keyword gets another name: the header line `// gym: union is unite` says that the tests'
  `union` is `unite` in this file. A property that has the name of a field needs it too (`// gym: items is contents`). Say it
  in the header note as well.
* An attribute that a test reads is a method: put `# gym: property SparseVector.nz` in a HIDE block of the Python
  solution and write `nz()` in the class.

**Wording.** A hint or a sentence of the statement that names something of Python gives the other words too:
`{{a dict :: an unordered_map :: a HashMap}}`, or `{{heapq :: a priority queue}}` when C++ and Rust say the same. The learner sees the
words of the language in use. Leave a sentence alone when it is right in every language.

**Pattern guides and templates.** A new Python block in `exercises/01_algorithms/<group>/README.md` or
`cheatsheets/algorithms.md` needs its counterpart in the same place of `README.cpp.md` and `README.rust.md`, or
`algorithms.cpp.md` and `algorithms.rust.md`. `pytest tooling_tests/test_templates.py` counts, compiles and runs them.

**Given functions.** A function without a SOLUTION block is not taken from the C++ or Rust file: the tests use the Python one, and
what it calls is the learner's compiled function. Show it in the compiled file all the same, so that the learner can read it.

**Errors.** Where a test expects `IndexError` or `KeyError`, C++ throws `out_of_range`; where it expects `ValueError`, it
throws `invalid_argument`. In Rust the method returns an `Option` instead: `None` counts as `IndexError` and `KeyError`, unless the
Python type hint allows `None` or is `Any` (then the test sees `None`), and a `ValueError` cannot be expressed (mark such a test `not_for("rust")`). Say in the header
note what the learner must throw or return.

**Style.** C++20 and Rust edition 2024, standard library only, lines up to 120 characters, ASCII. Write what a good
candidate would write in 20 minutes in that language: idiomatic (range for, `auto [k, v]`, iterators and `Option`
methods where they help), no clever one-liners, comments that say why. Rust: no `unsafe`, `unwrap` only where it cannot
fail. C++: no owning raw pointers in your own classes. In a stub, imports that reveal the approach go in a HIDE block
(Rust: `use std::collections::HashMap;`), and a class keeps its fields in a SOLUTION block with
`// // TODO: the state you need` after `// === STUB`.

**Tests.** Do not weaken a test for Python. When a test cannot work in a language, mark it:
`@pytest.mark.not_for("cpp", "rust", reason="answers have more than 64 bits")`; if only one assertion is the problem,
move it into a test of its own, and make sure that the other languages still get a test of the same idea.

**Slow answers.** A compiled brute force is often fast enough for limits made for Python. Every test that takes more
than 50 ms in the learner's code is therefore repeated with the reference solution, and it fails when the learner's
code needs more than 15 times as long. For this to work the input must be large enough: at least one test should cost
a typical slow answer 100 ms or more. Prove it with a slow but correct answer in
`tests/slow/<track>/<group>/<same name>.cpp` (C++ only: it is the faster of the two). If it slips through, make the
input larger for compiled answers only: `n = 200_000 if langs.compiled() else 20_000` (`from gymlib import langs`),
and keep the Python side of the test fast.

**Checking.**

```bash
.venv/bin/python gym.py selfcheck --lang cpp alg26 alg27      # or a group: 05_binary_search; --lang rust
.venv/bin/python gym.py test alg26 --lang rust --solution -v  # one exercise, with details (records nothing)
```

`selfcheck` requires that the solution passes every test, that the stub compiles and fails every test, and that each
slow answer is refused for being slow, not for being wrong.
