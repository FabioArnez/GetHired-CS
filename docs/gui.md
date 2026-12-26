# The web page

[← Back to the README](../README.md)

![An exercise: the list, the editor with the test results, and the problem](images/exercise.webp)

`python gym.py gui` opens a local page in your browser with:

- the list of exercises or lessons, a code editor and the problem statement; drag the borders between them to resize the side
  columns (double-click a border to reset it), and the widths are remembered;
- **Run tests**: failures show the input, the expected value, what you returned and the call itself, which a button puts
  into Try it. Compile errors are marked on their line in the editor;
- **Try it**: call your function on your own inputs and see what it returns and prints. In C++ and Rust you can write the
  call as in that language or as in Python;
- **Steps**: an interview checklist (clarify → examples → brute force → optimize → code → test → complexity) with
  notes saved in `.gym/notes/<id>.md`;
- **Pattern guide**: the template for this kind of problem, next to the problem;
- **My code**: your answers to this problem in every language, and your earlier attempts. While you redo a problem, an
  earlier answer that passed is hidden: opening it counts as a look at the solution;
- hints paced to the target time, a timer, and after passing a side-by-side **compare** with the reference and its
  Notes, the same problem in the next language, and a line for the trick in your own words, which you see again after the next
  pass;
- **Learn**: lessons on algorithms, NumPy, PyTorch and model architectures with questions you answer as you read,
  programs you step through line by line while the variables are drawn, small editors to run code, and exercises that
  open in the same editor (see [Learn first, then drill](lessons.md));
- **Today**: your daily session from PLAN.md as a checklist (redos due and why, algorithm and ML suggestions,
  5 flashcards) that is checked off as you go;
- **Progress**: per-track bars, patterns by language (hints, peeks, time against the target), the patterns you are least sure
  of with their lessons, streak, activity, and whether your redos get faster;
- **Mock interview**: random problems from fresh stubs with one countdown; hints, solutions and pattern guides are
  **locked** until you finish the round (the CLI respects the lock too);
- **Flashcards**: the theory banks with rendered math, self-grading, and missed cards first. Those who use C++ or Rust also get "does this
  compile, and what does it print?" for that language.
- **Cheat sheets**: Python, algorithm templates, C++, Rust, NumPy and PyTorch on one searchable page each. The **Cheat sheet**
  tab next to the problem opens the sheet for the exercise's track; <kbd>⌘/Ctrl</kbd>+<kbd>K</kbd> jumps to its search
  box, which keeps only the matching table rows and snippets. Locked during mock rounds, like the pattern guides.

It edits the same files in `exercises/` and shares progress with the CLI, so you can switch between the two at any time.
It works offline: the editor, Markdown and math libraries are bundled in `gymlib/web/vendor/` (MIT licensed; see its
README for versions and checksums).
