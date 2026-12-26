"""pe03 · From Stack Samples to a Trace  (medium · 30 min)

Skills: stack diffing (longest common prefix), event ordering, interval accounting    Similar: ""
Why it matters: processing profiler / stack-trace data is reported as a practical live-coding
task in Anthropic-style engineering rounds (candidate reports on prep sites), and it is the
kind of progressive, spec-heavy problem CodeSignal-style assessments use. The algorithm is
short; what is graded is reading the spec precisely (recursion, repeated calls, ordering) and
testing your own edge cases out loud.

Problem
-------
A sampling profiler wakes up every so often and records the call stack of the program:

    samples: list[tuple[float, list[str]]]      # [(timestamp, [frame0, frame1, ...]), ...]

frame0 is the OUTERMOST function (e.g. "main"), the last frame is the one currently running.
Timestamps are non-decreasing. A stack may be empty (the program was idle).

Level 1 - samples_to_events(samples) -> list[tuple[str, float, str]]
    Convert the samples into start/end events ("start" | "end", timestamp, name).
    * A frame is the SAME call in two consecutive samples iff it sits at the same depth AND
      every frame above it (its ancestors) is the same too. Otherwise it is a new call.
      (So compare stacks as prefixes, not as sets: recursion puts the same name at several
      depths, and a function that returns and is called again is two separate calls.)
    * A call starts at the timestamp of the first sample that contains it, and ends at the
      timestamp of the first sample where it is gone.
    * At each sample, emit the "end" events first, innermost call first, then the "start"
      events, outermost call first.
    * After the last sample, end every call still open at the LAST timestamp (innermost first).
    * Raise ValueError if a timestamp is smaller than the previous one. Empty input -> [].

Level 2 - function_times(events) -> dict[str, tuple[float, float]]
    From a well-formed event list (e.g. Level 1's output), return {name: (total, self)}:
    * total = wall time during which the function is on the stack at least once. Recursive
      calls nested inside an outer call of the same function are NOT counted twice.
    * self  = wall time during which the function is the innermost (running) frame.
    Every name that appears in the events is a key, even with (0, 0).
    Raise ValueError if an "end" does not close the innermost open call, or if some call is
    still open after the last event.

Level 3 - folded_stacks(samples) -> list[str]
    The "folded stacks" text format used by flame-graph tools: one line per distinct
    non-empty stack, frames joined by ";" (outermost first), a space, then the number of
    samples with exactly that stack. Return the lines sorted as plain strings (sorted()).
    Empty stacks are skipped.

Examples
--------
    samples = [(0, ["main"]),
               (1, ["main", "load"]),
               (2, ["main", "load"]),
               (3, ["main", "train"]),
               (4, ["main"]),
               (5, ["main", "load"])]          # load returned at 3, called again at 5

    samples_to_events(samples)  ->  [("start", 0, "main"), ("start", 1, "load"),
                                     ("end", 3, "load"), ("start", 3, "train"),
                                     ("end", 4, "train"), ("start", 5, "load"),
                                     ("end", 5, "load"), ("end", 5, "main")]
    function_times(samples_to_events(samples))
                                ->  {"main": (5, 2), "load": (2, 2), "train": (1, 1)}
    folded_stacks(samples)      ->  ["main 2", "main;load 3", "main;train 1"]

    recursion:  [(0, ["f"]), (1, ["f", "f"]), (2, ["f", "f", "g"]), (4, ["f"])]
    events      ->  [("start", 0, "f"), ("start", 1, "f"), ("start", 2, "g"),
                     ("end", 4, "g"), ("end", 4, "f"), ("end", 4, "f")]
    times       ->  {"f": (4, 2), "g": (2, 2)}
    folded      ->  ["f 2", "f;f 1", "f;f;g 1"]

Constraints
-----------
Up to 10^5 samples, stack depth up to a few hundred. Pure Python (stdlib only).
Timestamps may be ints or floats; return them unchanged (no rounding).

Aim for
-------
Level 1: O(total frames) with one longest-common-prefix comparison per pair of samples.
Level 2: one pass over the events with an explicit stack. Level 3: a Counter.
Say the "same call" rule out loud and test recursion + "returns and is called again" first.
"""

from __future__ import annotations


Sample = tuple[float, list[str]]
Event = tuple[str, float, str]


# Level 1
def samples_to_events(samples: list[Sample]) -> list[Event]:
    # TODO: your code here
    raise NotImplementedError


# Level 2
def function_times(events: list[Event]) -> dict[str, tuple[float, float]]:
    # TODO: your code here
    raise NotImplementedError


# Level 3
def folded_stacks(samples: list[Sample]) -> list[str]:
    # TODO: your code here
    raise NotImplementedError
