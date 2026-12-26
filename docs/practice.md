# How practice works

[← Back to the README](../README.md)

![The practice loop](images/practice-loop.svg)

* `start ID` prints the problem, the file to edit and the target time, and starts the clock.
* `test ID` runs pytest on your file. A pass is logged with its time, the hints used and whether you peeked at the solution.
* A clean pass comes back for a redo after 3, then 7, 21 and 60 days. A pass that needed hints, the solution, or more
  than 1.5× the target time comes back after 2 days. `review` lists what is due and `start ID --fresh` gives you a
  clean stub, with your old attempt backed up in `.gym/attempts/`.
* `mock` picks random problems, resets them and gives you a deadline, so you can rehearse under interview conditions.

## How an exercise file reads

Each exercise file starts with the problem statement: the skills it trains, why it comes up in interviews, the exact
interface (names, types, shapes), examples, and the target complexity. Below it are the signatures, with
`# TODO: your code here` / `raise NotImplementedError` where your code goes. Some ML stubs include scaffolding (for
example `__init__` attribute names the tests rely on). Debugging stubs contain working-looking code with planted bugs.

Tests live in `tests/` and mirror the exercise path. They compare your code with brute force or PyTorch references
and print what was expected on which input. Run them through `gym.py test` (which records progress) or directly with
`pytest tests/02_numpy/test_np02_stable_softmax.py`.
