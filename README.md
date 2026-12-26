# GetHired-CS

**Practice for computer-science and machine-learning interviews on your own computer.** Learn a pattern, solve problems against
the clock, and see each one again before you forget it.

![An exercise: the list on the left, the editor with the test results in the middle, the problem on the right](docs/images/exercise.webp)

| 244 exercises | 95 lessons | 475 flashcards | 3 languages |
|:---:|:---:|:---:|:---:|
| algorithms, NumPy, PyTorch, ML debugging, practical engineering | with programs you step through line by line | from probability to ML system design | Python, and C++ or Rust for the algorithms |

## Quick start

You need [uv](https://docs.astral.sh/uv/), which installs Python 3.12 and the libraries for you.

```bash
git clone https://github.com/FabioArnez/GetHired-CS.git
cd GetHired-CS
uv sync
uv run python gym.py gui
```

The gym opens in your browser. It works offline and keeps your progress on your computer. Prefer the terminal? `uv run python gym.py`
shows what to do next, and [these commands](docs/commands.md) do the rest.

**Optional: C++ and Rust.** To solve the algorithms in these languages too, install the compiler of the one you want. Everything else works
without them.

| Language | You need | How to get it |
|---|---|---|
| C++ | `clang++` with C++20 | Mac: `xcode-select --install` · Linux: the package `clang` |
| Rust | `rustc` 1.88 or newer | [rustup.rs](https://rustup.rs) |

The gym has been tested on macOS so far. Linux should work too; Windows is untested.

## How it works

![Learn, start, code, test, compare with the solution; the exercise comes back after 3, 7, 21 and 60 days](docs/images/practice-loop.svg)

Every exercise has a **stub** to fill in, **tests**, **hints** that come one at a time, and a **reference solution** with the complexity, the
pitfalls and the follow-up questions interviewers ask.

## A look inside

| Step through a program, and predict what comes next | Open a session that is planned for you |
|---|---|
| ![A breadth-first search, with its graph, queue and distances drawn](docs/images/step-through.webp) | ![The Today page with lessons, redos and new exercises](docs/images/today.webp) |
| **Solve the same problem in C++ or Rust** | **See what is solid and what is due** |
| ![A C++ answer that reads past the end of a vector, and the message that says so](docs/images/cpp.webp) | ![The Progress page, with a bar for each track](docs/images/progress.webp) |

There are also [mock interviews](docs/gui.md) with a countdown and locked hints, theory flashcards, and searchable cheat sheets.

## What you can practice

| Track | Exercises | For example |
|---|:---:|---|
| [Python warm-ups](exercises/00_python_warmups/) | 14 | idioms and the standard library |
| [Algorithms](exercises/01_algorithms/) | 93 | 13 patterns, from hashing to dynamic programming |
| [NumPy](exercises/02_numpy/) | 24 | broadcasting, classic ML from scratch |
| [PyTorch basics](exercises/03_pytorch_basics/) | 18 | autograd, training loops, losses |
| [Architectures](exercises/04_architectures/) | 20 | attention, KV cache, LoRA, diffusion |
| [Self-supervised learning and world models](exercises/05_ssl_world_models/) | 14 | InfoNCE, JEPA, planning |
| [Uncertainty and reliability](exercises/06_uncertainty_reliability/) | 15 | calibration, conformal prediction |
| [RL, control and robotics](exercises/07_rl_control/) | 16 | PPO, Kalman filters, kinematics |
| [Debugging](exercises/08_debugging/) | 12 | find the bugs planted in ML code |
| [Distributed and scale](exercises/09_distributed_scale/) | 7 | data parallelism, ring all-reduce |
| [Practical engineering](exercises/10_practical_engineering/) | 11 | key-value store, rate limiter, crawler |

## Where to go next

| I want to… | Read |
|---|---|
| follow a plan: daily session, ten weeks, or a 7-day sprint | [PLAN.md](PLAN.md) |
| learn a topic from the start | [Lessons](docs/lessons.md) |
| know how redos, hints and times work | [How practice works](docs/practice.md) |
| see everything the web page can do | [The web page](docs/gui.md) |
| practice in C++ or Rust | [C++ and Rust](docs/languages.md) |
| look up a command | [Commands](docs/commands.md) |
| see each track and the theory in detail | [Tracks and theory](docs/tracks.md) |
| add or fix an exercise | [Layout, and adding exercises](docs/contributing.md) |

## License

[MIT](LICENSE). Work by others that is included here is listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
