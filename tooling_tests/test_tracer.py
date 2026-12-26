"""Tests for gymlib/tracer.py: the recorder behind the step-through view of a lesson's '::: trace' block.

Run:  .venv/bin/python -m pytest tooling_tests/test_tracer.py -q
"""

from __future__ import annotations

from textwrap import dedent

import pytest

from gymlib import tracer

SEARCH = '''nums = [2, 3, 5, 8, 9]
target = 8
lo, hi = 0, len(nums) - 1
while lo <= hi:
    mid = (lo + hi) // 2
    if nums[mid] < target:
        lo = mid + 1  #? lo
    elif nums[mid] > target:
        hi = mid - 1  #? hi
    else:
        break
print(mid)
'''

CALLS = '''def bump(items, k):
    items.append(k)
    return len(items)

a = [1, 2]
b = a
size = bump(a, 3)
print(size, b)
'''


def run(source: str) -> dict:
    t = tracer.trace_snippet(source)
    assert t["ok"] and not t["timed_out"] and not t["truncated"], t["error"]
    return t


def var(step: dict, name: str, frame: int = -1) -> dict:
    return dict(step["frames"][frame]["vars"])[name]


def test_every_line_is_one_step_and_the_last_step_ends_the_run():
    t = run(SEARCH)
    steps = t["steps"]
    assert [s["line"] for s in steps[:6]] == [1, 2, 3, 4, 5, 6], "a step is the line that is about to run"
    assert steps[0]["frames"] == [{"name": "<module>", "fid": 1, "line": 1, "vars": []}], "nothing exists before the first line"
    assert steps[-1]["event"] == "end" and t["output"] == "3\n" and steps[-1]["out"] == len(t["output"])
    assert steps[-2]["out"] == 0, "the output so far is a position in the whole output"
    assert var(steps[3], "nums") == {"t": "list", "n": 5, "id": 1, "items": [{"t": "int", "r": str(x)} for x in (2, 3, 5, 8, 9)]}
    assert (var(steps[3], "lo"), var(steps[3], "hi")) == ({"t": "int", "r": "0"}, {"t": "int", "r": "4"})


def test_questions_carry_the_value_after_the_line_ran():
    t = run(SEARCH)
    asks = [(s["line"], s["ask"]["expr"], s["ask"]["text"]) for s in t["steps"] if "ask" in s]
    assert asks == [(7, "lo", "3")], "only the marked lines that run ask, with the value once they have run"
    assert t["markers"] == {7: "lo", 9: "hi"} and t["hits"].get(9, 0) == 0, "line 9 never runs: the validator reports that"
    shown = tracer.display_code(SEARCH)
    assert "#?" not in shown and len(shown.splitlines()) == len(SEARCH.splitlines()), "the page shows the code without the markers, same line numbers"
    assert shown.splitlines()[6] == "        lo = mid + 1"
    assert tracer.ask_markers("x = 1  # a comment, not a question\ns = '#? not a marker'\n") == {}


def test_a_question_is_asked_at_most_three_times_per_line():
    t = run("total = 0\nfor x in range(6):\n    total += x  #? total\n")
    assert [s["ask"]["text"] for s in t["steps"] if "ask" in s] == ["0", "1", "3"], "the rest of the loop is watched, not asked"


def test_notes_say_what_the_last_step_did():
    notes = [s["note"] for s in run(SEARCH)["steps"]]
    assert notes[0] == "The program starts. Line 1 runs first."
    assert notes[1] == "Line 1 ran: `nums` = [2, 3, 5, 8, 9]."
    assert notes[3] == "Line 3 ran: `lo` = 0; `hi` = 4."
    assert notes[4] == "Line 4 ran: `lo <= hi` is true."
    assert "Line 6 ran: `nums[mid] < target` is true." in notes
    assert "Line 7 ran: `lo` changed from 0 to 3." in notes
    assert "Line 11 ran: `break` left the loop." in notes
    assert notes[-1] == "Line 12 ran: it printed 3; the program has finished."
    loop = [s["note"] for s in run("for x in [7]:\n    pass\n")["steps"]]
    assert loop[1:] == ["Line 1 ran: `x` = 7; the loop takes the next item.", "Line 2 ran: `pass` does nothing.", "Line 1 ran: the loop has no more items; the program has finished."]


def test_calls_get_their_own_frame_and_shared_objects_keep_one_id():
    t = run(CALLS)
    steps = t["steps"]
    inside = next(s for s in steps if len(s["frames"]) == 2)
    assert [f["name"] for f in inside["frames"]] == ["<module>", "bump"]
    assert var(inside, "items")["id"] == var(inside, "a", 0)["id"] == var(inside, "b", 0)["id"], "three names, one list"
    assert "it called `bump` with `items` = [1, 2], `k` = 3" in inside["note"]
    after = steps[steps.index(inside) + 1]
    assert after["note"] == "Line 2 ran: `items` changed from [1, 2] to [1, 2, 3].", "one object changed, so one change is reported"
    leaving = next(s for s in steps if s["event"] == "return")
    assert leaving["frames"][-1]["ret"] == {"t": "int", "r": "3"} and leaving["note"].endswith("`bump` is about to return 3.")
    back = steps[steps.index(leaving) + 1]
    assert back["note"] == "`bump` returned 3: `size` = 3." and len(back["frames"]) == 1
    assert steps[1]["note"] == "Line 1 ran: it defined the function `bump` (nothing in it runs yet)."


def test_values_are_encoded_for_drawing():
    t = run(
        "from collections import Counter, deque\n"
        "word = 'hi'\nq = deque([1, 2])\npair = (1, 'a')\nseen = {3, 1, 2}\ncount = Counter('aab')\n"
        "grid = [[0] * 2] * 2\nbig = list(range(100))\nflag = None\nratio = 0.5\n"
    )
    last = t["steps"][-1]
    assert var(last, "word") == {"t": "str", "r": "'hi'", "s": "hi", "n": 2}
    assert var(last, "q")["t"] == "deque" and [x["r"] for x in var(last, "q")["items"]] == ["1", "2"]
    assert var(last, "pair")["t"] == "tuple" and var(last, "pair")["items"][1]["r"] == "'a'"
    assert [x["r"] for x in var(last, "seen")["items"]] == ["1", "2", "3"], "a set is shown in sorted order: its real order means nothing"
    count = var(last, "count")
    assert count["t"] == "dict" and count["label"] == "Counter" and [[k["r"], v["r"]] for k, v in count["items"]] == [["'a'", "2"], ["'b'", "1"]]
    rows = var(last, "grid")["items"]
    assert rows[0]["id"] == rows[1]["id"], "the two rows are one list, and the drawing can say so"
    assert var(last, "big")["n"] == 100 and len(var(last, "big")["items"]) == tracer.MAX_ITEMS, "long lists are cut"
    assert (var(last, "flag"), var(last, "ratio")) == ({"t": "NoneType", "r": "None"}, {"t": "float", "r": "0.5"})
    assert "Counter" not in dict(last["frames"][0]["vars"]), "imported names, functions and modules are not variables to draw"
    assert tracer.text_of(var(last, "seen")) == "{1, 2, 3}" and tracer.text_of(var(last, "pair")) == "(1, 'a')"


def test_positions_are_read_off_the_code():
    assert tracer.pointer_map("while i < j:\n    if s[i] != s[j]:\n        pass\n    best = max(best, heights[i + 1])\n") == {"s": ["i", "j"], "heights": ["i"]}
    assert tracer.pointer_map("for i, x in enumerate(nums):\n    pass\nfor k in range(len(word)):\n    pass\n") == {"nums": ["i"], "word": ["k"]}
    assert tracer.pointer_map("window = nums[left:right]\n") == {"nums": ["left", "right"]}
    assert tracer.pointer_map("lo, hi = 0, len(nums) - 1\nmid = (lo + hi) // 2\n") == {}, "nothing indexes with lo or hi here: the lesson names them with mark= or span="
    assert tracer.pointer_map("count[word] += 1\nx = nums[0]\n") == {"count": ["word"]}, (
        "a constant is not a position; a name used as a dict key is kept, and the page ignores it unless it holds an integer and indexes a sequence"
    )


def test_programs_that_cannot_be_stepped_are_reported():
    t = tracer.trace_snippet("x = 1\nprint(1 / 0)\n")
    assert not t["ok"] and "ZeroDivisionError" in t["error"]
    t = tracer.trace_snippet("while True:\n    pass\n", timeout=5)
    assert t["truncated"] or t["timed_out"], "an endless loop is cut at the step limit"
    t = tracer.trace_snippet("n = 0\nfor i in range(1000):\n    n += i\n")
    assert t["truncated"] and len(t["steps"]) <= tracer.MAX_STEPS
    t = run("x = 1  #? y\n")
    assert "error" in t["steps"][0]["ask"] and "NameError" in t["steps"][0]["ask"]["error"], "a question about an unknown name is an author error"


@pytest.mark.parametrize(
    "given, text, same",
    [
        ("{3, 1}", "{1, 3}", True),
        ("{1,3}", "{1, 3}", True),
        ("[1,2]", "[1, 2]", True),
        ("[2, 1]", "[1, 2]", False),
        ('"ab"', "'ab'", True),
        ("ab", "'ab'", True),
        ("true", "True", True),
        ("none", "None", True),
        ("1", "True", False),
        ("3.0", "3", True),
        ("4", "3", False),
        ("set()", "set()", True),
        ("{}", "set()", False),
        ("deque([1, 2])", "deque([1, 2])", True),
        ("", "0", False),
        ("  7 ", "7", True),
        ("10101110", "'10101110'", True),
        ("00101100", "'00101100'", True),
        ("0000", "'0000'", True),
        ("101", "'0101'", False),
        ("12", "'12'", True),
        ("'12'", "12", False),
    ],
)
def test_a_typed_prediction_is_compared_as_a_value(given, text, same):
    assert tracer.same_answer(given, text) is same, f"same_answer({given!r}, {text!r}) should be {same}"


def test_a_name_used_in_a_comprehension_is_not_shown_one_step_late():
    """At the top level Python 3.12 keeps a comprehension's loop variable in a hidden slot of the frame, and
    f_locals then covers the program's own variable of that name with the value it had one assignment ago."""
    source = (
        'best = {node: 0 for node in "SBA"}\n'
        'items = ["S", "B", "A"]\n'
        "while items:\n"
        "    node = items.pop(0)  #? node\n"
        "    best[node] = 1  #! pick best[node]\n"
        "print(node)\n"
    )
    res = run(source)
    assert [s["ask"]["text"] for s in res["steps"] if s.get("ask")] == ["'S'", "'B'", "'A'"]
    assert [s["act"]["targets"] for s in res["steps"] if "act" in s] == [[{"cell": ["best", k]}] for k in "SBA"]
    shown = [var(s, "node")["r"] for s in res["steps"] if s["line"] == 5]
    assert shown == ["'S'", "'B'", "'A'"], shown
    assert all("node" not in dict(s["frames"][0]["vars"]) for s in res["steps"][:2]), "the loop variable is not shown"


def test_a_comprehension_is_one_step():
    """Python 3.12 runs a comprehension inside the frame around it; it must still be a single step."""
    source = (
        "def sq(v):\n"
        "    return v * v\n"
        "\n"
        "nums = [3, 1, 2]\n"
        "x = 99\n"
        "grid = [[0] * 2 for _ in range(3)]  #? grid\n"
        "big = [sq(x) for x in nums if x > 1]\n"
        "pairs = {\n"
        "    n: n + 1\n"
        "    for n in nums\n"
        "}\n"
        "print(x, big, pairs)\n"
    )
    res = tracer.trace_snippet(source)
    assert res["ok"], res["error"]
    assert res["output"] == "99 [9, 4] {3: 4, 1: 2, 2: 3}\n", res["output"]  # no interpreter warning in it
    top = [s["line"] for s in res["steps"] if len(s["frames"]) == 1 and s["event"] == "line"]
    assert top == [1, 4, 5, 6, 7, 8, 12], top  # lines 6, 7 and the comprehension of lines 8 to 11: once each
    asked = [s["ask"]["text"] for s in res["steps"] if s.get("ask")]
    assert asked == ["[[0, 0], [0, 0], [0, 0]]"], asked
    for s in res["steps"]:
        names = [name for name, _ in s["frames"][0]["vars"]]
        assert "_" not in names and "n" not in names, (s["line"], names)  # loop variables are not variables
        if s["line"] > 5 or len(s["frames"]) > 1:
            x = dict(s["frames"][0]["vars"]).get("x")
            assert x and x["r"] == "99", (s["line"], s["event"], x)  # the program's own x is never hidden
        assert "deleted" not in s["note"], s["note"]
    calls = [s["note"] for s in res["steps"] if len(s["frames"]) == 2 and s["event"] == "line"]
    assert "it called `sq` with `v` = 3" in calls[0], calls
    assert "`sq` returned 9" in calls[1] and "it called `sq` with `v` = 2" in calls[1], calls


# ----------------------------------------------------------------------------- objects, calls and by-hand moves

LINKED = '''from dataclasses import dataclass

@dataclass
class ListNode:
    val: int
    next: "ListNode | None" = None

head = None
for v in [3, 2, 1]:
    head = ListNode(v, head)
extra = ListNode(9)
cur = head.next
extra.next = cur.next
cur.next = extra
head = head.next
print(head.val)
'''

TREE = '''class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

root = TreeNode(8, TreeNode(3, TreeNode(1)), TreeNode(10))
order = []

def walk(node):
    if node is None:
        return 0
    n = walk(node.left)
    order.append(node.val)  #! pick node
    return n + 1 + walk(node.right)

total = walk(root)
'''

REVERSE = '''class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = ListNode(1, ListNode(2, ListNode(3)))
nodes = [head, head.next, head.next.next]
prev, cur = None, head
while cur:
    nxt = cur.next
    cur.next = prev  #! link cur -> prev
    prev, cur = cur, nxt
'''

SIFT = '''h = [9, 2, 3, 4]
i = 0
while 2 * i + 1 < len(h):
    c = 2 * i + 1
    if c + 1 < len(h) and h[c + 1] < h[c]:
        c += 1
    if h[i] <= h[c]:
        break
    h[i], h[c] = h[c], h[i]  #! swap h[i], h[c]
    i = c
x = None
y = 1  #! pick h[9]
z = 2  #! pick x
w = 3  #! pick nope
'''


def places(step: dict) -> dict:
    return {o["v"]: o["pos"] for o in step.get("objs", {}).values()}


def test_objects_of_the_program_are_drawn_once_and_referred_to():
    steps = run(LINKED)["steps"]
    assert [s["line"] for s in steps[:3]] == [1, 3, 8], "a decorated class is one step, and its body is not stepped through"
    assert "objs" not in steps[3], "nothing to draw before the first node exists"
    last = steps[-1]
    assert var(last, "head") == var(last, "cur") == {"t": "ref", "id": 2}, "two names for one node carry the same id"
    assert last["objs"]["2"] == {
        "cls": "ListNode",
        "fields": [["val", {"t": "int", "r": "2"}], ["next", {"t": "ref", "id": 4}]],
        "v": "2",
        "r": "ListNode(2)",
        "pos": [1.0, 0],
    }
    assert set(last["objs"]) == {"1", "2", "4"}, "a node that nothing refers to any more is not drawn"
    assert tracer.text_of({"t": "ref", "id": 4}, objs=last["objs"]) == "ListNode(9)"


def test_notes_name_the_node_whose_link_changed():
    notes = [s["note"] for s in run(LINKED)["steps"]]
    assert notes[2] == "Line 3 ran: it defined the class `ListNode` (nothing in it runs yet)."
    assert notes[5] == "Line 10 ran: `head` changed from None to ListNode(3)."
    assert notes[13] == "Line 13 ran: the `next` of ListNode(9) changed from None to ListNode(3)."
    assert notes[14] == "Line 14 ran: the `next` of ListNode(2) changed from ListNode(3) to ListNode(9)."
    assert notes[15] == "Line 15 ran: `head` changed from ListNode(1) to ListNode(2); nothing refers to ListNode(1) any more."


def test_a_node_keeps_its_place_in_the_drawing():
    steps = run(LINKED)["steps"]
    assert places(steps[10]) == {"1": [0.0, 0], "2": [1.0, 0], "3": [2.0, 0]}, "a list built from the back grows to the left"
    assert places(steps[11])["9"] == [1.5, 1], "a node that is linked in later waits below the gap it will go into"
    for before, after in zip(steps[5:], steps[6:]):
        kept = {v: pos for v, pos in places(before).items() if v in places(after)}
        assert kept == {v: places(after)[v] for v in kept}, f"a node moved between line {before['line']} and line {after['line']}"
    assert places(run(REVERSE)["steps"][-1]) == {"1": [0.0, 0], "2": [1.0, 0], "3": [2.0, 0]}, "reversing moves arrows, not nodes"


def test_the_inside_of_a_class_is_not_stepped_through():
    t = run(TREE)
    names = {f["name"] for s in t["steps"] for f in s["frames"]}
    assert names == {"<module>", "walk"}, f"__init__ and the class body are not stepped into: {names}"
    assert [s["line"] for s in t["steps"][:4]] == [1, 7, 8, 10], "building the whole tree is one step"
    root = t["steps"][2]["objs"]["1"]
    assert (root["r"], [name for name, _ in root["fields"]]) == ("TreeNode(8)", ["val", "left", "right"])


def test_calls_form_a_tree():
    t = run(TREE)
    calls = tracer.call_tree(t["steps"], ["walk"])
    assert [(c["id"], c["parent"], c["args"], c["ret"]) for c in calls] == [
        (2, None, "8", "4"), (3, 2, "3", "2"), (4, 3, "1", "1"), (5, 4, "None", "0"), (6, 4, "None", "0"),
        (7, 3, "None", "0"), (8, 2, "10", "1"), (9, 8, "None", "0"), (10, 8, "None", "0"),
    ]  # fmt: skip
    for c in calls:
        first, last = t["steps"][c["from"]], t["steps"][c["to"]]
        assert first["frames"][-1]["fid"] == c["id"] and c["id"] not in [f["fid"] for f in t["steps"][c["from"] - 1]["frames"]], c
        assert last["event"] == "return" and last["frames"][-1]["fid"] == c["id"], c
    assert tracer.call_tree(t["steps"], ["nope"]) == []
    deepest = max(t["steps"], key=lambda s: len(s["frames"]))
    assert [f["fid"] for f in deepest["frames"]] == [1, 2, 3, 4, 5], "every frame carries the number of its call"


def test_moves_are_read_off_the_code():
    moves, problems = tracer.act_markers(
        "a = 1  #! jump a\nb = 2  #! swap a\nc = 3  #! link a b\nd = 4 #! pick h[i]\ne = 5  #! swap h[i], h[j]\nf = 6  #! link a.next -> None\n"
    )
    assert {line: (m["verb"], [p["text"] for p in m["parts"]]) for line, m in moves.items()} == {
        4: ("pick", ["h[i]"]),
        5: ("swap", ["h[i]", "h[j]"]),
        6: ("link", ["a.next", "None"]),
    }
    assert [p.split(":")[0] for p in problems] == ["line 1", "line 2", "line 3"], problems
    assert "#!" not in tracer.display_code(TREE) and tracer.display_code(TREE).splitlines()[13] == "    order.append(node.val)"


def test_a_move_names_what_is_clicked_before_its_line_runs():
    picks = [s["act"] for s in run(TREE)["steps"] if "act" in s]
    assert picks == [{"verb": "pick", "targets": [{"obj": n}]} for n in (4, 2, 1, 3)], "nodes are numbered as they are first seen"
    acts = [(s["line"], s["act"]["targets"]) for s in run(SIFT)["steps"] if "act" in s]
    assert acts[:2] == [(9, [{"cell": ["h", 0]}, {"cell": ["h", 1]}]), (9, [{"cell": ["h", 1]}, {"cell": ["h", 3]}])]
    assert acts[3] == (13, [{"none": True}])
    assert "the index is 9 and the length 4" in acts[2][1][0]["error"] and "NameError" in acts[4][1][0]["error"]
    links = [s["act"]["targets"] for s in run(REVERSE)["steps"] if "act" in s]
    assert links == [[{"obj": 1}, {"none": True}], [{"obj": 2}, {"obj": 1}], [{"obj": 3}, {"obj": 2}]]


def test_a_by_hand_drawing_shows_what_the_named_variables_reach():
    stops = [s for s in run(REVERSE)["steps"] if "act" in s]
    alone = tracer.hand_state(stops[1], ["head"])
    kept = tracer.hand_state(stops[1], ["head"], ["nodes"])
    assert alone["vars"] == kept["vars"] == [["head", {"t": "ref", "id": 1}]], "keep= adds nodes, not a variable"
    assert (sorted(alone["objs"]), sorted(kept["objs"])) == (["1"], ["1", "2", "3"]), "keep= holds on to the nodes that were cut off"
    assert tracer.structures_text(kept["vars"], kept["objs"]) == ["head: 1 -> None", "cut off: 2 -> 3 -> None"]
    stop = next(s for s in run(TREE)["steps"] if "act" in s)
    state = tracer.hand_state(stop, ["root", "order", "missing"])
    assert [name for name, _ in state["vars"]] == ["root", "order"]
    assert tracer.structures_text(state["vars"], state["objs"]) == ["root: 8 (3 (1, -), 10)", "order = []"]


SEVERAL_LINES = """def add(a,
        b):
    return (a
            + b)

total = add(1,
            2)  #? total
big = [
    x * 2
    for x in (1, 2, 3)
]
if (total > 2 and
        big):
    total = \\
        0
print(total)
"""


def test_a_statement_over_several_lines_is_one_step():
    t = tracer.trace_snippet(SEVERAL_LINES)
    assert t["ok"], t
    lines = [(s["line"], s["event"]) for s in t["steps"]]
    assert lines == [(1, "line"), (6, "line"), (3, "line"), (3, "return"), (8, "line"), (12, "line"), (14, "line"), (16, "line"), (16, "end")], lines
    asked = [s["ask"] for s in t["steps"] if "ask" in s]
    assert asked == [{"expr": "total", "text": "3"}], "a question on the last line of a statement belongs to the statement"
    tracer.describe(t["steps"], SEVERAL_LINES, t["output"])
    notes = [s["note"] for s in t["steps"]]
    assert not [n for n in notes if n.rstrip(".").endswith("ran")], f"no step without anything to say: {notes}"


NODES_IN_A_LIST = """class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

nodes = [ListNode(1), ListNode(2), ListNode(3)]
for i in range(2):
    nodes[i].next = nodes[i + 1]  #! link nodes[i] -> nodes[i + 1]
"""


def test_a_cell_that_holds_a_node_means_the_node():
    moves, problems = tracer.act_markers(NODES_IN_A_LIST)
    assert not problems and [p.get("expr") for p in moves[8]["parts"]] == ["nodes[i]", "nodes[i + 1]"], "an arrow never joins cells"
    t = tracer.trace_snippet(NODES_IN_A_LIST)
    acts = [s["act"]["targets"] for s in t["steps"] if "act" in s]
    assert [[sorted(x) for x in a] for a in acts] == [[["obj"], ["obj"]]] * 2, acts
    picked = NODES_IN_A_LIST.replace("#! link nodes[i] -> nodes[i + 1]", "#! pick nodes[i]") + "h = [4, 2]\nh[0] = 1  #! pick h[0]\n"
    acts = [s["act"]["targets"][0] for s in tracer.trace_snippet(picked)["steps"] if "act" in s]
    assert [sorted(a) for a in acts] == [["obj"], ["obj"], ["cell"]] and acts[2] == {"cell": ["h", 0]}, acts


# ----------------------------------------------------------------------------- grids, tables, graphs, tries

GRID = '''grid = ["..#", ".#.", "..."]
dp = [[0] * 3 for _ in range(2)]
adj = {"A": ["B"], "B": ["A", "C"], "C": ["B"]}
r, c = 1, 2
x = grid[r][c]  #! pick grid[r][c]
y = dp[0][-1]  #! pick dp[0][-1]
z = adj["B"]  #! pick adj["B"]
w = 0  #! pick grid[r][7]
v = 0  #! pick adj["Z"]
dp[r][c] = dp[r - 1][c] + dp[r][c - 1] + 1
'''

TABLE = '''ways = [1, 1, 0, 0]
dp = [[1, 1, 1], [1, 0, 0]]
for i in range(2, 4):
    ways[i] = ways[i - 1] + ways[i - 2]
r = 1
for c in range(1, 3):
    if dp[r - 1][c] and c - 5 < 0 and ways[c - 5] == 9:
        pass
    dp[r][c] += dp[r][c - 1]
last = ways[-1] + sum(ways[k] for k in range(2))
row = dp[r]
'''

GRAPHS = '''adj = {"A": ["B", "C"], "B": ["A"], "C": ["A"], "D": []}
roads = {"S": [("A", 4), ("B", 1)], "A": [("T", 1)], "B": [("A", 2)], "T": []}
ring = [[1], [2], [0]]
flat = [1, 2]
parent = [0, 0, 1, 3]
spans = [(1, 4), (2, 6)]
'''

TRIE = '''class Node:
    def __init__(self):
        self.children = {}
        self.end = False

root = Node()
for word in ["to", "tea", "a"]:
    node = root
    for ch in word:
        node = node.children.setdefault(ch, Node())
    node.end = True
done = True
'''


def test_a_move_can_name_a_cell_of_a_grid_or_a_node_of_a_graph():
    moves, problems = tracer.act_markers("x = 1  #! pick g[r][c]\ny = 2  #! swap g[r][c], g[r][c + 1]\nz = 3  #! link g[0][0] -> None\n")
    assert not problems and moves[1]["parts"] == [{"text": "g[r][c]", "seq": "g", "index": "r", "index2": "c"}]
    assert "seq" not in moves[3]["parts"][0], "an arrow never starts at a cell"
    acts = [s["act"]["targets"][0] for s in run(GRID)["steps"] if "act" in s]
    assert acts[:3] == [{"cell": ["grid", 1, 2]}, {"cell": ["dp", 0, 2]}, {"cell": ["adj", "B"]}], "row and column, counted from the front"
    assert "the column is 7 and the row has 3" in acts[3]["error"] and "not a key of the dict adj" in acts[4]["error"]


def test_a_table_tells_what_the_next_line_reads_and_writes():
    steps = run(TABLE)["steps"]
    first: dict[int, dict] = {}
    for step, io in zip(steps, tracer.table_io(steps, TABLE, ["dp", "ways"])):
        if io:
            first.setdefault(step["line"], io)
    assert first[4] == {"reads": [["ways", 1], ["ways", 0]], "writes": [["ways", 2]]}
    assert first[7] == {"reads": [["dp", 0, 1]], "writes": []}, "an index that comes out negative is most likely guarded: left out"
    assert first[9] == {"reads": [["dp", 1, 1], ["dp", 1, 0]], "writes": [["dp", 1, 1]]}, "`+=` reads the cell it writes"
    assert first[10] == {"reads": [["ways", 3]], "writes": []}, "a negative number counts from the end; a comprehension is not looked into"
    assert 11 not in first, "a whole row is not a cell"
    assert tracer.table_io(steps, TABLE, []) == [None] * len(steps)
    assert tracer.cell_map("x = g[r][c] + g[r + 1][c]\ny = g[0][c]\nz = h[i][j - 1]\n") == {"g": [["r", "c"]], "h": [["i", "j"]]}
    assert "`dp[1][1]` changed from 0 to 1" in next(s["note"] for s in steps if s["note"].startswith("Line 9 ran"))


def test_a_graph_is_read_off_a_dict_or_a_list_of_neighbours():
    steps = run(GRAPHS)["steps"]
    v = dict(steps[-1]["frames"][0]["vars"])
    assert tracer.graph_of(v["adj"]) == {"nodes": ["A", "B", "C", "D"], "edges": [("A", "B", None), ("A", "C", None), ("B", "A", None), ("C", "A", None)]}
    assert tracer.graph_of(v["roads"])["edges"][:2] == [("S", "A", "4"), ("S", "B", "1")], "a neighbour may come with a weight"
    assert tracer.graph_of(v["ring"])["nodes"] == [0, 1, 2] and tracer.graph_of(v["flat"]) is None
    assert tracer.graph_layout(steps, "adj") == {"nodes": [["A", 0.5, 0], ["B", 0.0, 1], ["C", 1.0, 1], ["D", 2.4, 0]], "directed": False, "flow": "down"}
    roads = tracer.graph_layout(steps, "roads")
    assert (roads["flow"], roads["directed"]) == ("right", True), "no cycle: every arrow points to the right"
    assert [(n, col) for n, col, _ in roads["nodes"]] == [("S", 0), ("B", 1), ("A", 2), ("T", 3)], "a column per longest path from the start"
    ring = tracer.graph_layout(steps, "ring")
    assert (ring["flow"], ring["directed"]) == ("down", True) and tracer.graph_layout(steps, "nope") is None
    assert tracer.forest_ok(v["parent"]) and not tracer.forest_ok(v["adj"]) and not tracer.forest_ok(v["spans"])
    assert tracer.intervals_ok(v["spans"]) and not tracer.intervals_ok(v["parent"]) and not tracer.intervals_ok(v["ring"])


def test_grids_and_trees_of_children_are_put_in_words():
    last = run(GRID)["steps"][-1]
    assert tracer.structure_text("grid", var(last, "grid"), {}, grid=True) == "grid (row: cells from column 0):\n  0: . . #\n  1: . # .\n  2: . . ."
    assert tracer.structure_text("grid", var(last, "grid"), {}) == "grid = ['..#', '.#.', '...']", "row by row only where the block draws a grid"
    assert tracer.structures_text([["dp", var(last, "dp")]], {}, ["dp"]) == ["dp (row: cells from column 0):\n  0: 0 0 0\n  1: 0 0 1"]
    last = run(TRIE)["steps"][-1]
    objs = last["objs"]
    assert tracer.structure_text("root", var(last, "root"), objs) == "root: * (t (o[end], e (a[end])), a[end])"
    assert sorted(len(o["flags"]) for o in objs.values()) == [0, 0, 0, 1, 1, 1], "a node says what it carries besides its children"


# ----------------------------------------------------------------------------- arrays and tensors

ARRAYS = '''import numpy as np

x = np.arange(6).reshape(2, 3) / 2
row = x[1]
picked = x[[1, 0]]
row[0] = 9
mask = x > 1
x[mask] = 0
r, c = 0, 2
x[r, c] = 7
best = x.max(axis=1)  #? best
shape = x[:, None].shape  #? shape
total = x.sum()
big = np.zeros((20, 20))
kind = x.dtype  #? kind
'''


def test_an_array_carries_its_shape_dtype_and_cells():
    end = run(ARRAYS)["steps"][-1]
    x = var(end, "x")
    assert (x["t"], x["shape"], x["dtype"], x["n"]) == ("array", [2, 3], "float64", 2)
    assert [[c["r"] for c in row["items"]] for row in x["items"]] == [["0.0", "0.5", "7.0"], ["0.0", "0.0", "0.0"]]
    assert var(end, "total") == {"t": "float", "r": "7.5"}, "a NumPy number is shown as the Python number it stands for"
    big = var(end, "big")
    assert "items" not in big and big["shape"] == [20, 20], "of a large array only the shape is sent"
    assert var(end, "row")["mem"] == x["mem"] != var(end, "picked")["mem"], "a view shares its memory, a picked copy does not"
    assert tracer.text_of(var(end, "best")) == "[7., 0.], shape (2,)" and tracer.text_of(big) == "an array of shape (20, 20)"
    assert tracer.array_names(run(ARRAYS)["steps"]) == ["x", "row", "picked", "mask", "best", "big"]


def test_the_cells_an_index_touches_are_recorded():
    steps = {s["line"]: s for s in run(ARRAYS)["steps"] if s["event"] == "line"}
    assert steps[4]["touch"] == {"reads": [["x", 1, 0], ["x", 1, 1], ["x", 1, 2]], "writes": []}
    assert steps[5]["touch"]["reads"][:3] == [["x", 1, 0], ["x", 1, 1], ["x", 1, 2]], "in the order the index names them"
    assert steps[6]["touch"] == {"reads": [], "writes": [["row", 0]]}
    assert steps[8]["touch"]["writes"] == [["x", 1, 0], ["x", 1, 1], ["x", 1, 2]], "a mask: 9, 2 and 2.5 are above 1"
    assert steps[10]["touch"]["writes"] == [["x", 0, 2]]
    assert "touch" not in steps[7] and "touch" not in steps[13]
    io = tracer.table_io(run(ARRAYS)["steps"], ARRAYS, ["row"])
    assert [x for x in io if x] == [{"reads": [], "writes": [["row", 0]]}], "only the variables that table= names"
    assert tracer.cell_map(ARRAYS) == {"x": [["r", "c"]]}, "x[r, c] marks a cell just as x[r][c] does"


def test_an_index_with_a_call_in_it_is_not_run_twice():
    t = run("import numpy as np\n\ncalls = []\n\ndef f():\n    calls.append(1)\n    return 0\n\nx = np.arange(3)\ny = x[f()]\nprint(len(calls))\n")
    assert t["output"] == "1\n"


def test_notes_about_arrays_say_what_changed_and_why():
    notes = {s["line"]: s["note"] for s in run(ARRAYS)["steps"]}
    assert notes[7] == "Line 6 ran: `row` changed from [1.5, 2., 2.5] to [9., 2., 2.5]; `x` shares its values with `row`, so it changed too."
    assert "`x[0, 2]` changed from 1.0 to 7.0" in notes[11]


@pytest.mark.parametrize(
    "given, text, same",
    [
        ("[7, 0]", "[7.0, 0.0]", True),
        ("(2, 1, 3)", "(2, 1, 3)", True),
        ("0.67", "0.6667", True),
        ("0.7", "0.6667", False),
        ("0.66", "0.6667", False),
        ("[0.33, 0.67]", "[0.3333, 0.6667]", True),
        ("[0.33, 0.6]", "[0.3333, 0.6667]", False),
        ("np.float64", "float64", True),
        ("float32", "float64", False),
        ("0", "0.004", False),
        ("[true]", "[True]", False),
    ],
)
def test_answers_about_arrays(given, text, same):
    assert tracer.same_answer(given, text) is same


def test_questions_about_arrays_have_answers_that_can_be_typed():
    asks = {s["ask"]["expr"]: s["ask"]["text"] for s in run(ARRAYS)["steps"] if "ask" in s}
    assert asks == {"best": "[7.0, 0.0]", "shape": "(2, 1, 3)", "kind": "float64"}


def test_tensors_show_their_gradient_and_modules_their_parameters():
    t = run('''import torch
from torch import nn

w = torch.tensor([1.0, 2.0], requires_grad=True)
x = torch.tensor([3.0, -1.0])
y = (w * x).sum()
y.backward()

class Gain(nn.Module):
    def __init__(self):
        super().__init__()
        self.g = nn.Parameter(torch.ones(2))
        self.lin = nn.Linear(2, 1)

    def forward(self, x):
        h = x * self.g
        return h

out = Gain()(x)
layer = Gain()
''')
    steps = t["steps"]
    before, after = (next(s for s in steps if s["line"] == n and s["event"] == "line") for n in (7, 9))
    assert (var(before, "w")["grad"], "g" in var(before, "w"), var(before, "y")["fn"]) == (True, False, "SumBackward0")
    assert [c["r"] for c in var(after, "w")["g"]["items"]] == ["3.0", "-1.0"]
    assert after["note"] == "Line 7 ran: `w.grad` is now [3., -1.], shape (2,)."
    assert any(s["frames"][-1]["name"] == "forward" and s["event"] == "line" for s in steps), "forward is stepped through"
    assert not any(f["name"] == "__init__" for s in steps for f in s["frames"])
    layer = steps[-1]["objs"][str(var(steps[-1], "layer")["id"])]
    assert [name for name, _ in layer["fields"]] == ["g", "lin"] and layer["cls"] == "Gain"
    assert dict(layer["fields"])["lin"]["r"] == "Linear(in_features=2, out_features=1, bias=True)"


def test_the_gradient_of_a_module_is_told_when_it_comes_and_when_it_goes():
    t = run("""import torch
from torch import nn

class Gain(nn.Module):
    def __init__(self):
        super().__init__()
        self.g = nn.Parameter(torch.tensor([2.0, 5.0]))

model = Gain()
opt = torch.optim.SGD(model.parameters(), lr=1.0)
y = (model.g * 3).sum()
y.backward()
opt.step()
opt.zero_grad()
g = model.g
g.sum().backward()
g.grad = None
""")
    notes = {t["steps"][k]["line"]: t["steps"][k + 1]["note"] for k in range(len(t["steps"]) - 1)}
    assert notes[12] == "Line 12 ran: the `g.grad` of Gain() is now [3., 3.], shape (2,)."
    assert notes[13] == "Line 13 ran: the `g` of Gain() changed from [2., 5.], shape (2,) to [-1., 2.], shape (2,)."
    assert notes[14] == "Line 14 ran: the `g.grad` of Gain() was emptied: it is None again."
    assert notes[16] == "Line 16 ran: `g.grad` is now [1., 1.], shape (2,)."
    assert notes[17].startswith("Line 17 ran: `g.grad` was emptied: it is None again")


def test_a_new_array_with_the_old_values_is_not_called_changed():
    t = run("""import torch
x = torch.tensor([2.0, 5.0])
x = x * 1
s = x.sum()
s = s + 0
s = s + 1
""")
    notes = {t["steps"][k]["line"]: t["steps"][k + 1]["note"] for k in range(len(t["steps"]) - 1)}
    assert notes[3] == "Line 3 ran: `x` is a new tensor whose values look the same."
    assert notes[5] == "Line 5 ran: `s` is a new tensor whose values look the same."
    assert notes[6].startswith("Line 6 ran: `s` changed from 7.0 to 8.0")


def test_a_move_can_name_a_cell_of_an_array():
    source = "import numpy as np\n\nx = np.arange(6).reshape(2, 3)\ns = 0\nfor c in range(3):\n    s += x[1, c]  #! pick x[1, c]\n"
    t = run(source)
    acts = [s["act"]["targets"] for s in t["steps"] if "act" in s]
    assert acts == [[{"cell": ["x", 1, 0]}], [{"cell": ["x", 1, 1]}], [{"cell": ["x", 1, 2]}]]
    text = tracer.structures_text(*[tracer.hand_state(t["steps"][-1], ["x"])[k] for k in ("vars", "objs")])
    assert text == ["x (row: cells from column 0):\n  0: 0 1 2\n  1: 3 4 5"]


def test_a_line_that_raises_says_which_exception_it_was():
    t = run(dedent("""
        def check(n):
            if n < 0:
                raise ValueError("n is negative")
            return n
        out = []
        for n in [2, -1]:
            try:
                out.append(check(n))
            except ValueError:
                out.append(None)
    """))
    notes = [s["note"] for s in t["steps"]]
    said = [n for n in notes if "raised an exception" in n]
    assert said and "ValueError: n is negative" in said[0], notes
    assert any("was left because of the exception" in n for n in notes), notes
    left = [s for s in t["steps"] if s["event"] == "return" and "raised" in s]
    assert len(left) == 1 and "ret" not in left[0]["frames"][-1], left
    calls = tracer.call_tree(t["steps"], ["check"])
    assert [c["ret"] for c in calls] == ["2", "nothing"], calls


def test_a_loop_that_ends_is_not_an_exception():
    t = run(dedent("""
        it = iter([1])
        total = 0
        for x in it:
            total += x
    """))
    assert not any("raised" in s for s in t["steps"]), [s["note"] for s in t["steps"]]


def test_a_variable_of_the_function_around_is_not_an_argument():
    t = run(dedent("""
        def longest(words):
            best = 0
            def visit(k):
                nonlocal best
                if k == len(words):
                    return
                best = max(best, len(words[k]))
                visit(k + 1)
            visit(0)
            return best
        print(longest(["to", "tree"]))
    """))
    calls = tracer.call_tree(t["steps"], ["visit"])
    assert [c["args"] for c in calls] == ["0", "1", "2"], calls
    notes = [s["note"] for s in t["steps"]]
    assert "it called `visit` with `k` = 0." in " ".join(notes), notes
    told = [n for n in notes if "`best` changed from 0 to 2" in n]
    assert len(told) == 1 and told[0].count("`best`") == 1, notes


@pytest.mark.parametrize("value, shown", [(10001.0, "10001.0"), (0.123456, "0.1235"), (123456.75, "123457.0"), (2.0, "2.0")])
def test_large_numbers_keep_their_whole_part(value, shown):
    t = run(f"import numpy as np\nx = np.array([{value}])\ny = 1")
    cell = var(t["steps"][-1], "x")["items"][0]
    assert cell["r"] == shown, cell


def test_arrays_inside_a_list_are_told_without_their_shape():
    t = run("import numpy as np\nrows = [np.array([1, 2]), np.array([3])]\nx = np.array([1, 2])\n")
    notes = [s["note"] for s in t["steps"]]
    assert any("`rows` = [[1, 2], [3]]" in n for n in notes) and any("`x` = [1, 2], shape (2,)" in n for n in notes), notes
