# Layout, and adding exercises

[← Back to the README](../README.md)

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
├── docs/                   the pages behind the README, and its pictures
├── AUTHORING.md            how to add exercises
└── .gym/                   your progress and backed-up attempts (git-ignored by default)
```

## Adding or fixing exercises

See [AUTHORING.md](../AUTHORING.md). In short: write `solutions/<track>/<id>_<slug>.py` with `# >>> SOLUTION` markers and
`HINTS`, and `tests/<track>/test_<id>_<slug>.py`. Then run:

```bash
python gym.py selfcheck <track>   # solutions pass, fresh stubs fail, headers parse
python gym.py build               # create the new stub in exercises/
```

`selfcheck` with no argument validates the whole gym. `selfcheck --lang cpp` and `--lang rust` do the same for the C++ and Rust
versions, which are files next to the Python solution (`alg01_two_sum.cpp`, `alg01_two_sum.rs`).

Lessons have their own guide, [learn/AUTHORING.md](../learn/AUTHORING.md): the file format, the kinds of question, and
how to build a lesson that works for a beginner and still lets an experienced reader test out. `selfcheck learn`
validates them (every question has feedback, every snippet runs, predicted output is stable, every step-through
program runs the same way twice and reaches each of its questions). `python gym.py learn LESSON --steps` prints a
lesson's step-through blocks as text, with the answers, without touching your progress.

## The pictures of the README

`python docs/images/make_screenshots.py` takes them again after the page has changed. It runs the gym in a throwaway copy with
made-up progress, so your own progress is neither shown nor touched.
