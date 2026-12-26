# Commands

[← Back to the README](../README.md)

## A first exercise in the terminal

```bash
source .venv/bin/activate        # or prefix commands with `uv run`

python gym.py                    # progress + what to do next
python gym.py start alg01        # read the problem, start the clock
#   ...edit exercises/01_algorithms/01_arrays_hashing/alg01_two_sum.py...
python gym.py test alg01         # run the tests; a pass is recorded with your time
```

## All commands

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
