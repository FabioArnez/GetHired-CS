# C++ and Rust

[← Back to the README](../README.md)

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
  where the lesson teaches it), and what works differently from Python. Two short modules, [How C++ runs your code](../learn/00c_how_cpp_runs/) and
  [How Rust runs your code](../learn/00r_how_rust_runs/), take the place of the modules on Python itself. Step-throughs, by-hand
  exercises and most questions are shared and stay in simple Python.
