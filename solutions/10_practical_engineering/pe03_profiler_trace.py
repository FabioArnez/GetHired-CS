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

# >>> HIDE
from collections import Counter

HINTS = [
    "Level 1: only the previous stack matters. Which frames of the previous stack are still "
    "the same calls in the current one? Think about what 'same depth and same ancestors' means "
    "for two lists.",
    "The surviving calls are exactly the longest common PREFIX of the two stacks. Everything "
    "after the prefix in the old stack ends; everything after it in the new stack starts. "
    "A set difference fails on recursion ([f, f] -> [f]) and on [a, b, c] -> [a, x, c].",
    "Level 1 recipe: k = common-prefix length; emit ('end', ts, f) for f in reversed(prev[k:]), "
    "then ('start', ts, f) for f in cur[k:]; finally close reversed(prev) at the last ts. "
    "Level 2: replay events on a stack; before each event, give (ts - prev_ts) of self time to "
    "the top frame; for total, count open calls per name and only start/stop the clock on the "
    "0 -> 1 and 1 -> 0 transitions.",
]
# <<< HIDE

Sample = tuple[float, list[str]]
Event = tuple[str, float, str]


# Level 1
def samples_to_events(samples: list[Sample]) -> list[Event]:
    # >>> SOLUTION
    events: list[Event] = []
    prev: list[str] = []
    prev_ts = None
    for ts, stack in samples:
        if prev_ts is not None and ts < prev_ts:
            raise ValueError(f"timestamps go backwards: {ts} after {prev_ts}")
        # A frame survives iff it and all its ancestors match: the longest common prefix.
        k = 0
        while k < len(prev) and k < len(stack) and prev[k] == stack[k]:
            k += 1
        # Calls that are gone end now, innermost first (they return in LIFO order)...
        for name in reversed(prev[k:]):
            events.append(("end", ts, name))
        # ...then the new calls start, outermost first (a caller exists before its callee).
        for name in stack[k:]:
            events.append(("start", ts, name))
        prev, prev_ts = list(stack), ts  # copy: never keep a reference to the caller's list
    # Close whatever is still running at the last timestamp we observed.
    for name in reversed(prev):
        events.append(("end", prev_ts, name))
    return events
    # <<< SOLUTION


# Level 2
def function_times(events: list[Event]) -> dict[str, tuple[float, float]]:
    # >>> SOLUTION
    total: dict[str, float] = {}
    self_t: dict[str, float] = {}
    open_count: dict[str, int] = {}  # how many calls of each name are on the stack
    outer_start: dict[str, float] = {}  # start of the OUTERMOST open call of each name
    stack: list[str] = []
    prev_ts = None
    for kind, ts, name in events:
        total.setdefault(name, 0)
        self_t.setdefault(name, 0)
        # The time since the previous event belongs to whoever was running (top of stack).
        if stack:
            self_t[stack[-1]] += ts - prev_ts
        prev_ts = ts
        if kind == "start":
            stack.append(name)
            open_count[name] = open_count.get(name, 0) + 1
            if open_count[name] == 1:  # recursion: only the outermost call starts the clock
                outer_start[name] = ts
        elif kind == "end":
            if not stack or stack[-1] != name:
                top = stack[-1] if stack else None
                raise ValueError(f"end of {name!r} at {ts}, but the innermost open call is {top!r}")
            stack.pop()
            open_count[name] -= 1
            if open_count[name] == 0:
                total[name] += ts - outer_start[name]
        else:
            raise ValueError(f"unknown event kind {kind!r}")
    if stack:
        raise ValueError(f"calls still open after the last event: {stack}")
    return {name: (total[name], self_t[name]) for name in total}
    # <<< SOLUTION


# Level 3
def folded_stacks(samples: list[Sample]) -> list[str]:
    # >>> SOLUTION
    counts = Counter(";".join(stack) for _, stack in samples if stack)
    return sorted(f"{key} {n}" for key, n in counts.items())
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: Level 1 is O(total frames): each prefix comparison costs at most min(len) steps
#   and every emitted event is paid for by a frame. Memory O(depth) beyond the output, so it
#   also works as a streaming generator (yield events as samples arrive).
#   Level 2 is O(#events) time, O(depth + #names) space. Level 3 is O(total frames) + sort.
#
# The one idea: "same call" == "same position in the longest common prefix". Two stacks share
#   a call at depth d iff stack_a[:d+1] == stack_b[:d+1]. Everything else follows.
#
# Common bugs (each is caught by a test):
#   * Set / multiset difference of names: [f, f] -> [f] ends nothing; [a, b, c] -> [a, x, c]
#     keeps c although its parent changed. Recursion and "same name, different caller" break it.
#   * Comparing only the top frame, or matching names anywhere in the stack.
#   * Ends emitted outermost-first (a caller would end while its callee is still running), or
#     starts emitted innermost-first.
#   * Ending a call at the LAST sample where it was seen instead of the FIRST sample where it
#     is gone. Both are defensible estimates, but the spec fixes one: with sample-and-hold, the
#     stack is assumed constant between samples, so the call ends at the next sample.
#   * Forgetting to close open calls after the last sample, or an empty-input crash
#     (prev_ts is None).
#   * Keeping a reference to the caller's list (prev = stack) and later mutating it.
#   * Level 2: adding every recursive call's duration to total ("f" would get 4 + 3 = 7 in the
#     example although only 4 time units passed). Profilers report "inclusive" time as the
#     union of intervals; that is what the 0 -> 1 / 1 -> 0 counter gives you.
#   * Level 2: giving self time to the frame that is about to start/end instead of the frame
#     that was on top BEFORE the event.
#
# Sanity checks you can say out loud: sum of self times == last ts - first ts minus idle time
#   (every instant is owned by exactly one running frame); total >= self for every function;
#   total of the outermost frame == its lifetime.
#
# Follow-ups interviewers ask:
#   * "Noise filtering: only report calls that appear in at least N consecutive samples."
#     Buffer tentative starts per depth; emit the start (with its ORIGINAL timestamp) once the
#     call has survived N samples, and drop its end if it never did. Children of a dropped
#     call must be dropped too; think about whether you need to delay output.
#   * "Several threads?"  Samples carry a thread id; keep one prev-stack per thread and run
#     the same diff per thread (a dict of states). Chrome/Perfetto trace JSON uses exactly
#     this: {"ph": "B"/"E", "ts": ..., "name": ..., "tid": ...} events.
#   * "How accurate is this?"  Boundaries are only known to within one sampling interval, and
#     calls shorter than the interval can be missed entirely or appear as one sample. The
#     fraction of samples in f estimates f's share of time; with n samples its standard error
#     is about sqrt(p (1 - p) / n), so hot functions are accurate, rare ones are noisy.
#     Sampling in lockstep with a periodic workload biases the estimate (aliasing); real
#     profilers jitter the interval.
#   * "Time-weighted flame graph?"  Weight each sample by the gap to the next one instead of 1.
#   * "Go the other way?"  events -> folded stacks by replaying the events and charging the
#     time between consecutive events to ";".join(current_stack).
#
# Related: alg19 valid parentheses and alg20 min stack (stack discipline, matching start/end),
#   py12 deques and streaming (processing a stream with O(1) state per step).
# <<< HIDE
