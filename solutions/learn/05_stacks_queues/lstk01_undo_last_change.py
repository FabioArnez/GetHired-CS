"""lstk01 · Undo the Last Change  (easy · 8 min)

Lesson: A stack for what is still open (learn/05_stacks_queues)
Kind: complete the missing lines. The loop is given.

Problem
-------
`settings` maps the name of each setting to its value. `commands` is a list of commands, applied in order:

  * `("set", key, value)` gives the setting `key` a new value. `key` is always one of the keys of `settings`.
  * `("undo",)` takes back the most recent "set" that has not been taken back yet: that setting gets the value
    it had before the change. An "undo" with nothing left to take back does nothing.

Return the settings after all the commands, as a new dict. Do not change `settings` itself.

A change that can still be taken back is "open": it waits on a stack. Decide what the stack entry must hold so
that an "undo" can do its work with one pop.

Examples
--------
    apply_commands({"size": 10, "width": 80}, [("set", "size", 12), ("set", "width", 60), ("undo",)])
        ->  {"size": 12, "width": 80}     (the change of width is taken back)
    apply_commands({"size": 10}, [("set", "size", 12), ("set", "size", 14), ("undo",), ("undo",)])
        ->  {"size": 10}                  (14 goes back to 12, then 12 goes back to 10)
    apply_commands({"size": 10}, [("undo",), ("set", "size", 12)])
        ->  {"size": 12}                  (the undo came first and had nothing to take back)
    apply_commands({"size": 10}, [("set", "size", 12), ("undo",), ("undo",), ("set", "size", 7)])
        ->  {"size": 7}

Aim for
-------
O(1) per command, so O(n) time for n commands, and O(n) extra space for the changes that are still open.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Step 2: when an undo arrives later, what will it need to know? Which setting was changed, and the value "
    "that setting had before the change. The new value is of no use to it.",
    "Push the pair before you overwrite the value: `history.append((key, current[key]))`.",
    "Step 3: check first, because an undo may find the stack empty: `if history:`. Then "
    "`key, old = history.pop()` and `current[key] = old`.",
]
# <<< HIDE


def apply_commands(settings: dict[str, int], commands: list[tuple]) -> dict[str, int]:
    current = dict(settings)  # a copy, so that the caller's dict stays as it was
    history: list[tuple[str, int]] = []  # the changes that can still be taken back, the most recent on top
    for command in commands:  # 1. walk the input once
        if command[0] == "set":
            _, key, value = command
            # 2. Push what opens. A change is open until it is taken back. Push what an undo will need:
            #    the key, and the value that the setting has now, before the change.
            # >>> SOLUTION
            history.append((key, current[key]))
            # <<< SOLUTION
            current[key] = value
        else:
            # 3. A closer pops what it needs. Take the most recent open change off the stack and put the old
            #    value back. Check first: an undo with nothing to take back does nothing.
            # >>> SOLUTION
            if history:
                key, old = history.pop()
                current[key] = old
            # <<< SOLUTION
    # 4. At the end, the stack holds the changes that were never taken back. Nothing asks for them here.
    return current


# >>> HIDE
# Notes
# -----
# Complexity: O(1) per command, O(n) time in all. O(n) space: at worst every command is a "set".
# The twist: the stack does not hold the thing that arrived (the new value). It holds what the closer will
#   need: where to go back to. Deciding what to push is most of the work in every problem of this kind.
# The pair must be pushed BEFORE `current[key] = value`. One line later the old value is gone.
# Why a stack: an undo takes back the most recent change that is still open. Most recent first is last in,
#   first out.
# A slower way that gives the same answers: keep a full copy of the dict after every change and go back one
#   copy at each undo. That costs O(number of settings) per command in time and in memory.
# Follow-up an interviewer may ask: add "redo". Keep a second stack. An undo moves the change it reverses
#   onto the redo stack (with the value it has replaced), a redo moves it back, and any new "set" empties
#   the redo stack.
# <<< HIDE
