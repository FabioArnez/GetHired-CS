"""Record how a short program runs, one step at a time: the data behind the step-through view of the lessons.

A step is taken just before a line runs (or when a function returns, or when the program ends) and holds the
call stack with every variable, encoded so that the page can draw lists, dicts, sets and strings:

    {"line": 5, "event": "line" | "return" | "end", "out": <characters printed so far>,
     "frames": [{"name": "<module>", "line": 5, "vars": [["nums", {"t": "list", "id": 1, "n": 3, "items": [...]}]]}],
     "note": "Line 4 ran: `mid` = 2.",          # what the step before did, in words (also what a screen reader gets)
     "ask": {"expr": "lo", "text": "3"}}        # optional: the learner predicts `lo` before the line runs

A line of the program that ends in a comment ``#? <expression>`` is a question: the first few times that line is
about to run, the view stops and asks what the expression will be once the line has run.

Objects of classes that the program defines itself (linked nodes, tree nodes, small records) are not drawn inside
the variable that names them. A variable holds {"t": "ref", "id": 7} and the step has the objects it can reach:

    "objs": {"7": {"cls": "ListNode", "r": "ListNode(3)", "v": "3", "fields": [["val", ...], ["next", ...]],
                   "pos": [2, 0]}}          # pos: where a node with a `next` field is drawn, the same in every step

Every frame carries "fid", the serial number of its call; call_tree() turns that into the tree of calls of a
recursive function. A line that ends in ``#! pick <expr>``, ``#! swap <a>, <b>`` or ``#! link <a> -> <b>`` is a
move of a by-hand exercise ('::: hand'): the step gets "act", the nodes or cells the learner has to click before
the line runs.
"""

from __future__ import annotations

import ast
import io
import json
import operator
import os
import re
import sys
import tokenize

from gymlib.runner import SNIPPET_TIMEOUT_S, run_process, snippet_env

MAX_STEPS = 300  # a program that needs more is too long to step through
MAX_ITEMS = 40  # items shown of one list, dict or set
MAX_DEPTH = 3  # lists inside lists inside lists; deeper values are shown as text
MAX_TEXT = 60  # characters of one value shown as text
ASKS_PER_LINE = 3  # a question line that runs again and again only asks the first few times
MAX_OBJECTS = 60  # objects of the program's own classes shown in one step
MAX_CELLS = 160  # cells of one array whose values are recorded; of a larger one only the shape and dtype
ASK_RE = re.compile(r"^#\?\s*(?P<expr>.*\S)?\s*$")
ACT_RE = re.compile(r"^#!\s*(?P<verb>[a-z]+)?\s*(?P<rest>.*\S)?\s*$")
ACT_VERBS = ("pick", "swap", "link")
LABEL_FIELDS = ("val", "value", "key", "data", "name", "item", "label")  # the field that names an object in words

_MARKER = "\x1eGYM-TRACE\x1e"

# Runs in a subprocess: argv = source, {line: expression} as JSON, "MAX_STEPS,MAX_ITEMS,MAX_DEPTH,MAX_TEXT,ASKS,
# MAX_OBJECTS,MAX_CELLS", {line: move of a by-hand exercise} as JSON.
_TRACE_RUNNER = r"""
import ast, collections, contextlib, io, json, linecache, re, sys, traceback, types, warnings

source = sys.argv[1]
asks = {int(k): v for k, v in json.loads(sys.argv[2]).items()}
MAX_STEPS, MAX_ITEMS, MAX_DEPTH, MAX_TEXT, ASKS_PER_LINE, MAX_OBJECTS, MAX_CELLS = (int(x) for x in sys.argv[3].split(","))
acts = {int(k): v for k, v in json.loads(sys.argv[4]).items()} if len(sys.argv) > 4 else {}
NAME = "<lesson>"
linecache.cache[NAME] = (len(source), None, source.splitlines(True), NAME)

buf = io.StringIO()
steps = []
ids = {}
keep = []      # keeps every traced object alive, so that an id() is never used twice
hits = {}
raised = {}    # id(frame) -> the exception that its last line ended in, until the next step is recorded
pending = {}   # id(frame) -> (index of the step that asks, expression)
queue = []     # objects of the program's own classes met while a step is encoded; their fields are encoded next
queued = set()
memory = {}    # the block of memory of an array -> its number
serials = {}   # id(frame) -> serial number of that call (a "call" event renews it: ids of dead frames are reused)
ncalls = [0]
HIDDEN = (types.ModuleType, types.FunctionType, types.BuiltinFunctionType, types.MethodType, type)

# Since Python 3.12 a list, set or dict comprehension runs inside the frame that contains it: every round would
# be a line event of its own, with the loop variable as a variable of that frame. A comprehension is one step
# here, as a generator expression is, so its further rounds are skipped and its loop variables are not shown.
COMP = {}        # line -> the first line of the comprehension that covers it
COMP_NAMES = {}  # line -> the loop variables of the comprehensions on it
# A statement written over several lines is visited line by line, in an order of the interpreter's own: it is one
# step as well, shown on its first line. The same holds for the header of an if, while, for or with.
STMT = {}        # line -> the first line of the statement (or header) written over several lines that covers it
BLOCKS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.If, ast.While, ast.For, ast.With, ast.Try, ast.Match)
try:
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.stmt):
            last = node.end_lineno
            if isinstance(node, (ast.If, ast.While)):
                last = node.test.end_lineno
            elif isinstance(node, ast.For):
                last = node.iter.end_lineno
            elif isinstance(node, ast.With):
                last = max(item.context_expr.end_lineno for item in node.items)
            elif isinstance(node, BLOCKS):
                last = node.lineno
            if last > node.lineno:
                for line in range(node.lineno, last + 1):
                    STMT[line] = node.lineno
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp)):
            names = {n.id for g in node.generators for n in ast.walk(g.target) if isinstance(n, ast.Name)}
            for line in range(node.lineno, node.end_lineno + 1):
                COMP[line] = min(COMP.get(line, node.lineno), node.lineno)
                COMP_NAMES.setdefault(line, set()).update(names)
        elif isinstance(node, (ast.ClassDef, ast.FunctionDef)) and node.decorator_list:
            # a decorated class or function is defined in several visits to its first lines: one step as well
            first = min(d.lineno for d in node.decorator_list)
            for line in range(first, node.lineno + 1):
                COMP.setdefault(line, first)
except SyntaxError:
    pass

# `name[index]` in the statement (or the header of an if, while or for) that starts on a line: [(name, the index as
# written, is it read, is it written)]. An index with a call in it is left out: it would run twice.
INDEXED = {}


def note_indexes(node, line, both=False):
    for sub in ast.walk(node):
        if isinstance(sub, ast.Subscript) and isinstance(sub.value, ast.Name):
            if any(isinstance(x, (ast.Call, ast.Await, ast.NamedExpr)) for x in ast.walk(sub.slice)):
                continue
            write = isinstance(sub.ctx, ast.Store)
            text = ast.get_source_segment(source, sub.slice)
            if text is not None:
                if isinstance(sub.slice, ast.Tuple) and text.startswith("(") and text.endswith(")") and not sub.slice.elts:
                    text = "()"
                INDEXED.setdefault(line, []).append((sub.value.id, text, both or not write, write))


try:
    for stmt in ast.walk(ast.parse(source)):
        if isinstance(stmt, (ast.If, ast.While)):
            note_indexes(stmt.test, stmt.lineno)
        elif isinstance(stmt, ast.For):
            note_indexes(stmt.iter, stmt.lineno)
        elif isinstance(stmt, ast.AugAssign):
            note_indexes(stmt.target, stmt.lineno, both=True)
            note_indexes(stmt.value, stmt.lineno)
        elif isinstance(stmt, (ast.Assign, ast.AnnAssign, ast.Expr, ast.Return, ast.Assert)):
            note_indexes(stmt, stmt.lineno)
except SyntaxError:
    pass
asks = {STMT.get(k, k): v for k, v in asks.items()}  # a marker may stand on any line of its statement
acts = {STMT.get(k, k): v for k, v in acts.items()}
inside = {}      # id(frame) -> the comprehension whose first step was recorded last in that frame
within = {}      # id(frame) -> the statement over several lines whose step was recorded last in that frame
outer = {}       # id(frame) -> what that comprehension's loop variable names held in the frame before it started
# the interpreter says this when a trace function looks at a frame whose comprehension has not started yet
warnings.filterwarnings("ignore", message="assigning None to unbound local")


class TooLong(BaseException):
    pass


def oid(v):
    key = id(v)
    if key not in ids:
        ids[key] = len(ids) + 1
        keep.append(v)
    return ids[key]


def short(text):
    text = re.sub(r" at 0x[0-9a-fA-F]+", "", text)
    return text if len(text) <= MAX_TEXT else text[: MAX_TEXT - 1] + "\u2026"


def ordered(items):
    items = list(items)
    try:
        return sorted(items)
    except TypeError:
        return sorted(items, key=lambda x: (type(x).__name__, repr(x)))


def is_obj(v):
    # an instance of a class that the program defines: a linked node, a tree node, a small record
    return type(v).__module__ == "__main__" and not isinstance(v, (type, BaseException))


def fields_of(v):
    if hasattr(v, "_parameters") and hasattr(v, "_modules"):  # a torch.nn.Module: what it holds, not how
        held = [*v._parameters.items(), *v._buffers.items(), *v._modules.items()]
        return held + [(k, x) for k, x in vars(v).items() if not k.startswith("_") and k != "training"]
    names = list(getattr(v, "__dict__", {}))
    for klass in reversed(type(v).__mro__):
        slots = klass.__dict__.get("__slots__", ())
        names.extend(n for n in ([slots] if isinstance(slots, str) else slots) if n not in names)
    return [(n, getattr(v, n)) for n in names if not n.startswith("__") and hasattr(v, n)]


# ---- arrays (NumPy) and tensors (PyTorch): neither library is imported here, a value says where it comes from
def is_array(v):
    kind = type(v)
    return (kind.__module__ == "numpy" and kind.__name__ == "ndarray") or (
        kind.__module__.partition(".")[0] == "torch" and hasattr(v, "requires_grad") and hasattr(v, "untyped_storage"))


def plain(v):
    # a NumPy scalar (np.float64(0.5), what x.max() returns) as the Python number it stands for
    return v.item() if type(v).__module__ == "numpy" and hasattr(v, "item") and not is_array(v) else v


def rounded(x):
    # one number of an array, with four significant digits: enough to follow, short enough to read. The part
    # before the point is never rounded away up to a million: 10001.0 and 10003.0 must stay different
    if not isinstance(x, float) or x != x or abs(x) == float("inf"):
        return x
    digits = max(4, len(str(int(abs(x))))) if abs(x) < 1e6 else 4
    return float("%.*g" % (digits, x))


def values_of(v):
    return (v.detach().cpu() if hasattr(v, "detach") else v).tolist()


def memory_of(v):
    # a number for the block of memory that holds the values: two arrays with the same number share their values
    if hasattr(v, "untyped_storage"):
        key = ("torch", v.untyped_storage().data_ptr())
    else:
        while getattr(v, "base", None) is not None and is_array(v.base):
            v = v.base
        key = ("numpy", id(v))
        keep.append(v)
    return memory.setdefault(key, len(memory) + 1)


def enc_array(v):
    shape = [int(n) for n in v.shape]
    size = 1
    for n in shape:
        size *= n
    out = {"t": "array", "shape": shape, "dtype": str(v.dtype).replace("torch.", ""), "id": oid(v), "n": shape[0] if shape else 1, "mem": memory_of(v)}
    if hasattr(v, "requires_grad"):
        out["lib"] = "torch"
        if v.requires_grad:
            out["grad"] = True
            if v.grad_fn is not None:
                out["fn"] = type(v.grad_fn).__name__
            elif v.grad is not None and size <= MAX_CELLS:
                out["g"] = enc_array(v.grad)

    def cells(x):
        if isinstance(x, list):
            return {"t": "row", "n": len(x), "items": [cells(y) for y in x]}
        return {"t": type(x).__name__, "r": repr(rounded(x))}

    if not shape:
        out["r"] = repr(rounded(values_of(v)))
    elif size <= MAX_CELLS and len(shape) <= 4:
        out["items"] = cells(values_of(v))["items"]
    return out


class Key:
    def __getitem__(self, index):
        return index


def touched(frame, line):
    # The cells that the statement about to run reads and writes in arrays, by evaluating its index expressions on
    # an array of positions: {"reads": [["x", 0, 2], ...], "writes": [...]}.
    out = {"reads": [], "writes": []}
    for name, source_text, read, write in INDEXED.get(line, ()):
        names = scope(frame)
        v = names.get(name, frame.f_globals.get(name))
        if not is_array(v) or not len(v.shape):
            continue
        size = 1
        for n in v.shape:
            size *= int(n)
        if not 0 < size <= MAX_CELLS:
            continue
        try:
            index = eval("__key__[" + source_text + "]", {**frame.f_globals, **names, "__key__": Key()})
            lib = sys.modules["torch" if hasattr(v, "untyped_storage") else "numpy"]
            found = lib.arange(size).reshape(tuple(v.shape))[index]
            flat = found.reshape(-1).tolist()
        except Exception:
            continue  # the line itself will raise, or uses an index that says nothing about cells
        where = []
        for at in dict.fromkeys(flat):
            cell = []
            for n in reversed([int(n) for n in v.shape]):
                cell.append(at % n)
                at //= n
            where.append([name] + cell[::-1])
        for kind, on in (("reads", read), ("writes", write)):
            if on:
                out[kind].extend(c for c in where if c not in out[kind])
    return out if out["reads"] or out["writes"] else None


def enc(v, depth=0):
    v = plain(v)
    if is_array(v):
        return enc_array(v)
    if v is None or isinstance(v, (bool, int, float, complex)):
        return {"t": type(v).__name__, "r": short(repr(v))}
    if isinstance(v, str):
        return {"t": "str", "r": short(repr(v)), "s": v[:MAX_ITEMS], "n": len(v)}
    if is_obj(v):
        n = oid(v)
        if n not in queued:
            queued.add(n)
            queue.append(v)
        return {"t": "ref", "id": n}
    if depth >= MAX_DEPTH:
        return {"t": "other", "r": short(repr(v))}
    if isinstance(v, (list, tuple, collections.deque)):
        kind = "list" if isinstance(v, list) else "deque" if isinstance(v, collections.deque) else "tuple"
        out = {"t": kind, "n": len(v), "items": [enc(x, depth + 1) for x in list(v)[:MAX_ITEMS]]}
        if kind != "tuple":
            out["id"] = oid(v)
        return out
    if isinstance(v, (set, frozenset)):
        return {"t": "set", "n": len(v), "id": oid(v), "items": [enc(x, depth + 1) for x in ordered(v)[:MAX_ITEMS]]}
    if isinstance(v, dict):
        items = [[enc(k, depth + 1), enc(x, depth + 1)] for k, x in list(v.items())[:MAX_ITEMS]]
        out = {"t": "dict", "n": len(v), "id": oid(v), "items": items}
        if type(v) is not dict:
            out["label"] = type(v).__name__
        return out
    return {"t": "other", "r": short(dtype_name(v) or re.sub(r"\s+", " ", repr(v)))}


def dtype_name(v):
    # "float32" for np.dtype("float32") and torch.float32
    kind = type(v)
    if kind.__name__ == "dtype" and kind.__module__ == "torch" or any(c.__name__ == "dtype" and c.__module__ == "numpy" for c in kind.__mro__):
        return str(v).replace("torch.", "")
    return None


def canon(v, depth=0):
    # The value as the learner would type it: sets in sorted order, a deque as a list, a Counter as a dict, an
    # array as a list of lists.
    if depth > 6:
        return "..."
    v = plain(v)
    if dtype_name(v):
        return dtype_name(v)
    if is_array(v):
        def nested(x):
            return [nested(y) for y in x] if isinstance(x, list) else rounded(x)
        return canon(nested(values_of(v)), depth + 1)
    if isinstance(v, (list, collections.deque)):
        return "[" + ", ".join(canon(x, depth + 1) for x in v) + "]"
    if isinstance(v, tuple):
        inner = ", ".join(canon(x, depth + 1) for x in v)
        return "(" + inner + ("," if len(v) == 1 else "") + ")"
    if isinstance(v, (set, frozenset)):
        return "{" + ", ".join(canon(x, depth + 1) for x in ordered(v)) + "}" if v else "set()"
    if isinstance(v, dict):
        return "{" + ", ".join(canon(k, depth + 1) + ": " + canon(x, depth + 1) for k, x in v.items()) + "}"
    return re.sub(r" at 0x[0-9a-fA-F]+", "", repr(v))


def scope(frame):
    # The variables of a frame. The program's own top level is read from its globals: since Python 3.12 the loop
    # variable of a comprehension written there lives in a hidden slot of the frame, and f_locals answers with a
    # copy in which that slot covers the program's own variable of the same name, one assignment late.
    return frame.f_globals if frame.f_code.co_name == "<module>" else frame.f_locals


def visible(name, v):
    return not name.startswith(("__", ".")) and not isinstance(v, HIDDEN)


def shown(code):
    # The program itself and its functions. Not shown, so part of the line that uses them: lambdas and generator
    # expressions, the body of a class statement (it has no locals of its own: flag 0x2 is missing), and methods
    # such as __init__ and __repr__, which Python calls behind the scenes.
    name = code.co_name
    if code.co_filename != NAME:
        return False
    if name == "<module>":
        return True
    return not name.startswith("<") and bool(code.co_flags & 0x2) and not (name.startswith("__") and name.endswith("__"))


def snapshot(frame, event, arg):
    # a comprehension written over several lines starts somewhere in its middle: show its first line as the step
    here = COMP.get(frame.f_lineno, frame.f_lineno) if event == "line" else frame.f_lineno
    here = STMT.get(here, here)
    stack = []
    f = frame
    while f is not None:
        if shown(f.f_code):
            stack.append(f)
        f = f.f_back
    frames = []
    for f in reversed(stack):
        # a frame that is waiting inside a comprehension (it called a function there) holds the loop variable
        # under its name: show what the frame's own variable of that name held before, or nothing
        waiting = f is not frame and f.f_lineno in COMP_NAMES
        loop_vars = COMP_NAMES[f.f_lineno] if waiting else ()
        own = dict(outer.get(id(f), {})) if waiting else {}
        pairs = []
        for k, v in list(scope(f).items()):
            if k in loop_vars:
                if k not in own:
                    continue
                v = own.pop(k)
            pairs.append((k, v))
        pairs.extend(own.items())
        frames.append({
            "name": f.f_code.co_name,
            "fid": serials.get(id(f), 0),
            "line": here if f is frame else STMT.get(f.f_lineno, f.f_lineno),
            "vars": [[k, enc(v)] for k, v in pairs if visible(k, v)],
        })
        if f.f_code.co_freevars:  # variables of an enclosing function (nonlocal, or only read): not arguments
            frames[-1]["free"] = list(f.f_code.co_freevars)
    if event == "return" and frame.f_code.co_name != "<module>":
        frames[-1]["ret"] = enc(arg)
    done = event == "return" and frame.f_code.co_name == "<module>"
    step = {"line": here, "event": "end" if done else event, "frames": frames, "out": len(buf.getvalue())}
    objs = {}
    while queue and len(objs) < MAX_OBJECTS:  # in the order met: the variables' own objects first, then what they reach
        v = queue.pop(0)
        objs[str(ids[id(v)])] = {"cls": type(v).__name__, "fields": [[k, enc(x, 1)] for k, x in fields_of(v)]}
    queue.clear()
    queued.clear()
    if objs:
        step["objs"] = objs
    if event == "line" and here in INDEXED:
        cells = touched(frame, here)
        if cells:
            step["touch"] = cells
    return step


def whole(i):
    # an index that is a NumPy integer or a tensor with one integer, as a Python int
    i = plain(i)
    return i.item() if is_array(i) and not len(i.shape) else i


def target(frame, part):
    # What the learner has to click for one part of a by-hand move: a cell `name[index]` of a list, a cell
    # `name[row][col]` of a grid, a node `name[key]` of a graph that is written as a dict, a node object, or None.
    try:
        if "seq" in part:
            seq = eval(part["seq"], frame.f_globals, scope(frame))
            i = whole(eval(part["index"], frame.f_globals, scope(frame)))
            if isinstance(seq, dict):
                if "index2" in part or isinstance(i, bool) or not isinstance(i, (int, str)) or i not in seq:
                    return {"error": part["text"] + " is not a key of the dict " + part["seq"]}
                return {"cell": [part["seq"], i]}
            n = len(seq)
            if isinstance(i, bool) or not isinstance(i, int) or not -n <= i < n:
                return {"error": part["text"] + " is not a cell: the index is " + repr(i) + " and the length " + str(n)}
            j = m = None
            if "index2" in part:
                m = len(seq[i])
                j = whole(eval(part["index2"], frame.f_globals, scope(frame)))
                if isinstance(j, bool) or not isinstance(j, int) or not -m <= j < m:
                    return {"error": part["text"] + " is not a cell: the column is " + repr(j) + " and the row has " + str(m)}
            held = eval(part["text"], frame.f_globals, scope(frame))
            if is_obj(held):
                return {"obj": oid(held)}  # a list of nodes: the learner clicks the node, not the cell
            return {"cell": [part["seq"], i % n] + ([j % m] if "index2" in part else [])}
        v = eval(part["expr"], frame.f_globals, scope(frame))
    except Exception as exc:
        return {"error": part["text"] + " raises " + type(exc).__name__ + ": " + str(exc)}
    if v is None:
        return {"none": True}
    if is_obj(v):
        return {"obj": oid(v)}
    return {"error": part["text"] + " is neither an object of one of the program's classes nor a cell `name[index]`"}


def resolve(frame, failed=False):
    item = pending.pop(id(frame), None)
    if item is None:
        return
    k, expr = item
    if failed:
        steps[k]["ask"] = {"expr": expr, "error": "the line raised an exception"}
        return
    try:
        value = eval(expr, frame.f_globals, scope(frame))
        steps[k]["ask"] = {"expr": expr, "text": canon(value)}
    except Exception as exc:
        steps[k]["ask"] = {"expr": expr, "error": type(exc).__name__ + ": " + str(exc)}


def tracer(frame, event, arg):
    if not shown(frame.f_code):
        return None  # library code, lambdas and generator expressions count as part of the line that uses them
    if event == "call":
        ncalls[0] += 1
        serials[id(frame)] = ncalls[0]
        inside.pop(id(frame), None)  # the id of a frame that has gone is used again
        within.pop(id(frame), None)
        raised.pop(id(frame), None)
        return tracer
    if event == "exception":
        resolve(frame, failed=True)
        kind, exc = arg[0], arg[1]
        if not issubclass(kind, (StopIteration, GeneratorExit)):  # those two only end a loop
            text = str(exc).strip().split("\n")[0]
            raised[id(frame)] = kind.__name__ + (": " + text if text else "")
        return tracer
    if event not in ("line", "return"):
        return tracer
    if event == "line":
        comp = COMP.get(frame.f_lineno)
        if comp is not None and inside.get(id(frame)) == comp:
            return tracer  # a further round of a comprehension that is already a step
        inside[id(frame)] = comp
        if comp is not None:
            outer[id(frame)] = {k: v for k, v in scope(frame).items() if k in COMP_NAMES.get(frame.f_lineno, ())}
        stmt = STMT.get(frame.f_lineno)
        if stmt is not None and within.get(id(frame)) == stmt:
            return tracer  # another line of a statement that is already a step
        within[id(frame)] = stmt
    resolve(frame)
    if len(steps) >= MAX_STEPS:
        raise TooLong
    step = snapshot(frame, event, arg)
    if id(frame) in raised:
        step["raised"] = raised.pop(id(frame))  # the line before this step ended in an exception
        if event == "return":
            step["frames"][-1].pop("ret", None)  # the function is left without a result
    if event == "line" and step["line"] in acts:
        move = acts[step["line"]]
        step["act"] = {"verb": move["verb"], "targets": [target(frame, part) for part in move["parts"]]}
    if event == "line" and step["line"] in asks:
        n = hits.get(step["line"], 0)
        hits[step["line"]] = n + 1
        if n < ASKS_PER_LINE:
            pending[id(frame)] = (len(steps), asks[step["line"]])
    steps.append(step)
    return tracer


res = {"ok": True, "error": "", "truncated": False}
with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
    try:
        compiled = compile(source, NAME, "exec")
        sys.settrace(tracer)
        try:
            exec(compiled, {"__name__": "__main__"})
        finally:
            sys.settrace(None)
    except TooLong:
        res["truncated"] = True
    except SystemExit as exc:
        if exc.code not in (None, 0):
            res.update(ok=False, error="SystemExit: " + str(exc.code))
    except BaseException as exc:
        frames = [f for f in traceback.extract_tb(exc.__traceback__) if f.filename == NAME]
        head = "Traceback (most recent call last):\n" + "".join(traceback.format_list(frames)) if frames else ""
        res.update(ok=False, error=head + "".join(traceback.format_exception_only(type(exc), exc)))
res["steps"] = steps
res["hits"] = hits
res["output"] = buf.getvalue()[-20000:]
sys.__stdout__.write("\x1eGYM-TRACE\x1e" + json.dumps(res) + "\n")
"""


# ----------------------------------------------------------------------------- reading the program


def ask_markers(source: str) -> dict[int, str]:
    """{line number: expression} for every line that ends in a '#? expression' comment."""
    out: dict[int, str] = {}
    try:
        for tok in tokenize.generate_tokens(io.StringIO(source).readline):
            if tok.type == tokenize.COMMENT:
                m = ASK_RE.match(tok.string)
                if m:
                    out[tok.start[0]] = (m["expr"] or "").strip()
    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass
    return out


def _part(text: str, cells: bool = True) -> dict:
    """One thing to click in a by-hand move: `h[i]` is a cell of the list h (or the node `i` of a graph h),
    `g[r][c]` a cell of the grid g (unless that cell holds a node, or `cells` is false: an arrow never starts or
    ends at a cell), anything else must be a node."""
    text = text.strip()
    node = ast.parse(text, mode="eval").body  # SyntaxError for the caller
    if cells and isinstance(node, ast.Subscript) and not isinstance(node.slice, ast.Slice):
        inner = node.value
        if isinstance(inner, ast.Name) and isinstance(node.slice, ast.Tuple) and len(node.slice.elts) == 2:
            first, second = (ast.get_source_segment(text, x) or "" for x in node.slice.elts)  # x[r, c] of an array
            return {"text": text, "seq": inner.id, "index": first, "index2": second}
        if isinstance(inner, ast.Name):
            return {"text": text, "seq": inner.id, "index": ast.get_source_segment(text, node.slice) or ""}
        if isinstance(inner, ast.Subscript) and isinstance(inner.value, ast.Name) and not isinstance(inner.slice, ast.Slice):
            first, second = (ast.get_source_segment(text, x) or "" for x in (inner.slice, node.slice))
            return {"text": text, "seq": inner.value.id, "index": first, "index2": second}
    return {"text": text, "expr": text}


def act_markers(source: str) -> tuple[dict[int, dict], list[str]]:
    """({line: {"verb", "parts", "text"}}, problems) for the lines that end in a '#! <verb> ...' comment:
    '#! pick node', '#! pick h[i]', '#! swap h[i], h[j]', '#! link cur -> prev'."""
    out: dict[int, dict] = {}
    problems: list[str] = []
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return out, problems
    for tok in tokens:
        m = ACT_RE.match(tok.string) if tok.type == tokenize.COMMENT else None
        if not m:
            continue
        line, verb, rest = tok.start[0], m["verb"], (m["rest"] or "").strip()
        if verb not in ACT_VERBS or not rest:
            problems.append(f"line {line}: write '#! pick <node or cell>', '#! swap <a>, <b>' or '#! link <node> -> <node or None>'")
            continue
        texts = [rest]
        if verb == "link":
            texts = rest.split("->")
        elif verb == "swap":
            try:
                node = ast.parse(rest, mode="eval").body
            except SyntaxError:
                node = None
            texts = [ast.get_source_segment(rest, e) or "" for e in node.elts] if isinstance(node, ast.Tuple) else []
        if len(texts) != (1 if verb == "pick" else 2):
            problems.append(f"line {line}: '#! {verb}' needs {'one thing' if verb == 'pick' else 'two things'} ({rest!r})")
            continue
        try:
            out[line] = {"verb": verb, "text": rest, "parts": [_part(t, cells=verb != "link") for t in texts]}
        except SyntaxError:
            problems.append(f"line {line}: '#! {verb} {rest}' is not made of Python expressions")
    return out, problems


def display_code(source: str) -> str:
    """The program as the learner sees it: without the '#?' and '#!' comments, line numbers unchanged."""
    lines = source.split("\n")
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return source
    for tok in tokens:
        if tok.type == tokenize.COMMENT and (ASK_RE.match(tok.string) or ACT_RE.match(tok.string)):
            row, col = tok.start
            lines[row - 1] = lines[row - 1][:col].rstrip()
    return "\n".join(lines)


def pointer_map(source: str) -> dict[str, list[str]]:
    """Which variables are used as positions in which sequences, read off the code: {"nums": ["lo", "mid", "hi"]}.

    `nums[i]`, `nums[i + 1]`, `nums[lo:hi]`, `for i, x in enumerate(nums)` and `for i in range(len(nums))` all make
    `i` a position in `nums`. The page draws such a variable as a marker under the list while it holds an int.
    """
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return {}
    out: dict[str, list[str]] = {}

    def add(seq: str, name: str) -> None:
        names = out.setdefault(seq, [])
        if name not in names and name != seq:
            names.append(name)

    def position(seq: str, node: ast.expr | None) -> None:
        if isinstance(node, ast.Name):
            add(seq, node.id)
        elif isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub)):
            if isinstance(node.left, ast.Name) and isinstance(node.right, ast.Constant):
                add(seq, node.left.id)

    def call_of(node: ast.expr, name: str) -> ast.Call | None:
        return node if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == name else None

    for node in ast.walk(tree):
        if isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name):
            index = node.slice
            for part in [index.lower, index.upper] if isinstance(index, ast.Slice) else [index]:
                position(node.value.id, part)
        elif isinstance(node, (ast.For, ast.comprehension)):
            loop = call_of(node.iter, "enumerate")
            target = node.target
            if loop and loop.args and isinstance(loop.args[0], ast.Name):
                if isinstance(target, ast.Tuple) and target.elts and isinstance(target.elts[0], ast.Name):
                    add(loop.args[0].id, target.elts[0].id)
            loop = call_of(node.iter, "range")
            if loop and isinstance(target, ast.Name):
                for arg in loop.args:
                    inner = call_of(arg, "len")
                    if inner and inner.args and isinstance(inner.args[0], ast.Name):
                        add(inner.args[0].id, target.id)
    return out


def cell_map(source: str) -> dict[str, list[list[str]]]:
    """Which pairs of variables are used as a position in which grid, read off the code: `grid[r][c]` and
    `grid[r + 1][c]` make (r, c) a position in `grid`: {"grid": [["r", "c"], ["nr", "nc"]]}."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return {}

    def name_of(node: ast.expr) -> str | None:
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub)) and isinstance(node.left, ast.Name) and isinstance(node.right, ast.Constant):
            return node.left.id
        return None

    out: dict[str, list[list[str]]] = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Subscript):
            continue
        if isinstance(node.value, ast.Subscript) and isinstance(node.value.value, ast.Name):
            seq, index = node.value.value.id, (node.value.slice, node.slice)
        elif isinstance(node.value, ast.Name) and isinstance(node.slice, ast.Tuple) and len(node.slice.elts) == 2:
            seq, index = node.value.id, tuple(node.slice.elts)  # x[r, c] of an array
        else:
            continue
        pair = [name_of(part) for part in index]
        pairs = out.setdefault(seq, [])
        if None not in pair and pair not in pairs:
            pairs.append(pair)
    return out


_INT_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod}
_NO_CELLS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp, ast.Lambda)  # their variables are not ours to read


def _index_value(node: ast.expr, ints: dict[str, int]) -> int:
    """An index written with names, whole numbers and + - * // % only; KeyError for anything else."""
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return node.value
    if isinstance(node, ast.Name):
        return ints[node.id]
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        value = _index_value(node.operand, ints)
        return -value if isinstance(node.op, ast.USub) else value
    if isinstance(node, ast.BinOp) and type(node.op) in _INT_OPS:
        try:
            return _INT_OPS[type(node.op)](_index_value(node.left, ints), _index_value(node.right, ints))
        except ZeroDivisionError:
            raise KeyError("division by zero") from None
    raise KeyError("not a plain index")


def _cell_plan(source: str, names: list[str]) -> dict[int, list[tuple[str, list[ast.expr], bool, bool]]]:
    """{line: [(table, index expressions, is read, is written)]} for every `table[i]` and `table[i][j]` in the
    statement (or the header of the if, while or for) that starts on that line."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return {}
    out: dict[int, list] = {}

    def visit(node: ast.AST, line: int, both: bool = False) -> None:
        if isinstance(node, _NO_CELLS):
            return
        if isinstance(node, ast.Subscript):
            chain: list[ast.expr] = []
            cur: ast.expr = node
            while isinstance(cur, ast.Subscript):
                chain.append(cur.slice)
                cur = cur.value
            if isinstance(cur, ast.Name) and cur.id in names and len(chain) <= 2 and not any(isinstance(x, ast.Slice) for x in chain):
                write = isinstance(node.ctx, ast.Store)
                out.setdefault(line, []).append((cur.id, list(reversed(chain)), both or not write, write))
            for index in chain:
                visit(index, line)
            if not isinstance(cur, ast.Name):
                visit(cur, line)
            return
        for child in ast.iter_child_nodes(node):
            visit(child, line)

    for stmt in ast.walk(tree):
        if isinstance(stmt, (ast.If, ast.While)):
            visit(stmt.test, stmt.lineno)
        elif isinstance(stmt, ast.For):
            visit(stmt.iter, stmt.lineno)
        elif isinstance(stmt, ast.AugAssign):
            visit(stmt.target, stmt.lineno, both=True)  # `dp[i] += x` reads the cell and writes it
            visit(stmt.value, stmt.lineno)
        elif isinstance(stmt, (ast.Assign, ast.AnnAssign, ast.Expr, ast.Return, ast.Assert, ast.Delete)):
            visit(stmt, stmt.lineno)
    return out


def table_io(steps: list[dict], source: str, names: list[str]) -> list[dict | None]:
    """For each step, the cells of the tables in `names` that the line about to run reads and writes:
    {"reads": [["dp", 2], ["dp", 1]], "writes": [["dp", 3]]} (a cell of a table of rows is ["dp", row, column]),
    or None where it touches none. The indexes are worked out from the whole numbers the step shows, so only
    indexes written with names, numbers and + - * // % count; an index that comes out negative without being
    written as a negative number is left out (the line most likely guards against it)."""
    plan = _cell_plan(source, names) if names else {}
    out: list[dict | None] = []
    for step in steps:
        # the cells of arrays were worked out while the program ran (`touched` in the recorder)
        arrays = {kind: [c for c in cells if c[0] in names] for kind, cells in step.get("touch", {}).items()}
        cells = plan.get(step["line"]) if step["event"] == "line" else None
        if any(arrays.values()):
            out.append(arrays)
            continue
        if not cells:
            out.append(None)
            continue
        frames = step["frames"]
        scope = [frames[0], frames[-1]] if frames else []  # the program's own variables, then the running function's
        ints: dict[str, int] = {}
        tables: dict[str, dict] = {}
        for f in scope:
            for name, e in f["vars"]:
                if e["t"] == "int":
                    ints[name] = int(e["r"])
                elif name in names and "items" in e and e["t"] != "array":
                    tables[name] = e
        io: dict[str, list] = {"reads": [], "writes": []}
        for name, indexes, read, write in cells:
            table = tables.get(name)
            if table is None:
                continue
            rows = bool(table["items"]) and all("items" in x for x in table["items"])
            if len(indexes) != (2 if rows else 1):
                continue
            cell: list = [name]
            sizes = [table["n"]]
            try:
                for depth, index in enumerate(indexes):
                    value = _index_value(index, ints)
                    literal = isinstance(index, ast.UnaryOp) and isinstance(index.operand, ast.Constant)
                    size = sizes[depth]
                    if not -size <= value < size or (value < 0 and not literal):
                        raise KeyError("outside the table")
                    cell.append(value % size)
                    if depth == 0 and rows:
                        if cell[1] >= len(table["items"]):
                            raise KeyError("a row that is not shown")
                        sizes.append(table["items"][cell[1]]["n"])
            except KeyError:
                continue
            if read and cell not in io["reads"]:
                io["reads"].append(cell)
            if write and cell not in io["writes"]:
                io["writes"].append(cell)
        out.append(io if io["reads"] or io["writes"] else None)
    return out


# ----------------------------------------------------------------------------- what each step did, in words


def text_of(e: dict | None, limit: int = 48, objs: dict | None = None) -> str:
    """An encoded value as short text: [1, 2, 3], {'a': 1}, {1, 2}; a node as its name in `objs`: ListNode(3)."""
    if e is None:
        return "?"
    kind = e["t"]
    if kind == "ref":
        return (objs or {}).get(str(e["id"]), {}).get("r", "an object")
    if kind == "array":
        return array_text(e, limit)
    if "items" not in e:
        return e["r"]
    more = ", …" if e["n"] > len(e["items"]) else ""

    def inside(x: dict) -> str:  # an array inside a list or dict: its values say its shape
        return array_text(x, limit, shape=False) if x["t"] == "array" else text_of(x, limit, objs)

    if kind == "dict":
        inner = ", ".join(f"{inside(k)}: {inside(v)}" for k, v in e["items"])
        text = "{" + inner + more + "}"
        if e.get("label") not in (None, "defaultdict", "OrderedDict"):
            text = f"{e['label']}({text})"
    elif kind == "set":
        text = "{" + ", ".join(inside(x) for x in e["items"]) + more + "}" if e["items"] else "set()"
    else:
        inner = ", ".join(inside(x) for x in e["items"]) + more
        text = "(" + inner + ("," if len(e["items"]) == 1 and kind == "tuple" else "") + ")" if kind == "tuple" else "[" + inner + "]"
        if kind == "deque":
            text = f"deque({text})"
    return text if len(text) <= limit else text[: limit - 1] + "…"


def shape_text(e: dict) -> str:
    """The shape of an array as Python writes it: (2, 3), (4,), ()."""
    shape = e["shape"]
    return "(" + ", ".join(map(str, shape)) + ("," if len(shape) == 1 else "") + ")"


def array_text(e: dict, limit: int = 48, shape: bool = True) -> str:
    """An array in words: its values when they are few (and, unless told otherwise, its shape), else only its shape."""
    if not e["shape"]:
        return e["r"]

    def cells(x: dict) -> str:
        return "[" + ", ".join(map(cells, x["items"])) + "]" if "items" in x else x["r"].removesuffix(".0") + ("." if x["r"].endswith(".0") else "")

    kind = "a tensor" if e.get("lib") == "torch" else "an array"
    if "items" in e:
        text = cells(e) + (f", shape {shape_text(e)}" if shape else "")
        if len(text) <= max(limit, 48):
            return text
    return f"{kind} of shape {shape_text(e)}"


def _tests(source: str) -> dict[int, tuple[str, str, int, int]]:
    """{line: (kind, condition as written, first body line, last body line)} for if, while and for statements."""
    out: dict[int, tuple[str, str, int, int]] = {}
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return out
    for node in ast.walk(tree):
        if isinstance(node, (ast.If, ast.While, ast.For)) and node.body and node.body[0].lineno > node.lineno:
            kind = "for" if isinstance(node, ast.For) else "while" if isinstance(node, ast.While) else "if"
            text = "" if isinstance(node, ast.For) else (ast.get_source_segment(source, node.test) or "")
            out[node.lineno] = (kind, " ".join(text.split()), node.body[0].lineno, node.body[-1].end_lineno or node.body[-1].lineno)
    return out


def _definitions(source: str) -> dict[int, str]:
    """{line: what it did} for statements that leave no visible variable behind: def, class, import, break,
    continue and pass."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return {}
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            kind = "class" if isinstance(node, ast.ClassDef) else "function"
            first = min([d.lineno for d in node.decorator_list] + [node.lineno])
            out[first] = out[node.lineno] = f"it defined the {kind} `{node.name}` (nothing in it runs yet)"
        elif isinstance(node, ast.Break):
            out[node.lineno] = "`break` left the loop"
        elif isinstance(node, ast.Continue):
            out[node.lineno] = "`continue` skipped the rest of this round"
        elif isinstance(node, ast.Pass):
            out[node.lineno] = "`pass` does nothing"
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            out[node.lineno] = "it imported what the program needs"
    return out


def _one_cell(before: dict, after: dict) -> tuple[int, int, dict, dict] | None:
    """(row, column, old, new) when `before` and `after` are the same list of rows but for one cell."""
    rows_a, rows_b = before.get("items"), after.get("items")
    if before["t"] not in ("list", "array") or after["t"] != before["t"] or not rows_a or not rows_b or len(rows_a) != len(rows_b) or before["n"] != after["n"]:
        return None
    if before.get("shape") != after.get("shape") or len(before.get("shape", "rc")) != 2:
        return None  # an array is a grid of cells only when it has two axes
    row = "row" if before["t"] == "array" else "list"
    if not all(x["t"] == row and y["t"] == row and len(x["items"]) == len(y["items"]) for x, y in zip(rows_a, rows_b)):
        return None
    changed = [(r, c) for r, (x, y) in enumerate(zip(rows_a, rows_b)) for c, (p, q) in enumerate(zip(x["items"], y["items"])) if p != q]
    if len(changed) != 1:
        return None
    r, c = changed[0]
    return r, c, rows_a[r]["items"][c], rows_b[r]["items"][c]


def _gradient_news(before: dict, after: dict) -> str:
    """What happened to the `.grad` of a tensor between two steps, in words; "" when nothing did."""
    old, new = before.get("g"), after.get("g")
    if old == new or before.get("id") != after.get("id"):
        return f"is {text_of(new)}" if new and old != new else ""
    if new is None:
        return "was emptied: it is None again"
    return ("is now " if old is None else "changed to ") + text_of(new)


def _shown(e: dict):
    """What the page draws of an array: its cells, its one number, or None when it is too large to draw."""
    return e.get("items", e.get("r"))


def describe(steps: list[dict], source: str, output: str = "") -> None:
    """Give every step a 'note': one sentence about what the step before it did."""
    tests = _tests(source)
    defs = _definitions(source)
    for k, cur in enumerate(steps):
        if k == 0:
            cur["note"] = f"The program starts. Line {cur['line']} runs first."
            continue
        prev = steps[k - 1]
        parts: list[str] = []
        pf, cf = prev["frames"], cur["frames"]
        po, co = prev.get("objs", {}), cur.get("objs", {})
        if prev["event"] == "return" and "raised" in prev:
            head = f"`{pf[-1]['name']}` was left because of the exception"
        elif prev["event"] == "return":
            head = f"`{pf[-1]['name']}` returned {text_of(pf[-1].get('ret'), objs=po)}"
        elif "raised" in cur:
            what = cur["raised"].replace("`", "'")
            head = f"Line {prev['line']} raised an exception, `{what if len(what) <= 110 else what[:109] + '…'}`"
        else:
            head = f"Line {prev['line']} ran"
        if prev["event"] == "line" and prev["line"] in defs and len(cf) == len(pf):
            parts.append(defs[prev["line"]])
        # a function returned and the same line called again at once, as in f(1) + f(2) or in a comprehension
        again = prev["event"] == "return" and len(cf) == len(pf)
        if len(cf) > len(pf) or again:  # a call: describe the new frame's arguments
            new = cf[-1]
            args = ", ".join(f"`{name}` = {text_of(e, objs=co)}" for name, e in new["vars"] if name not in new.get("free", ()))
            parts.append(f"it called `{new['name']}`" + (f" with {args}" if args else ""))
        told: set[int] = set()  # objects already described: a list with two names changes once, not twice
        shared: dict[int, str] = {}  # a block of memory whose change was described -> the array it was told of
        written = {c[0] for c in prev.get("touch", {}).get("writes", [])}  # the arrays the line wrote to come first
        outer: set[str] = set()  # changed variables that belong to an enclosing function: one change, told once
        for depth in reversed(range(min(len(pf), len(cf)))):  # the running function first, then its callers
            if again and depth == len(cf) - 1:
                continue  # a new call: its variables are its arguments, already told
            before, after = dict(pf[depth]["vars"]), dict(cf[depth]["vars"])
            owner = "the program" if cf[depth]["name"] == "<module>" else f"`{cf[depth]['name']}`"
            where = "" if depth == len(cf) - 1 else f" (in {owner})"
            for name, e in sorted(after.items(), key=lambda pair: pair[0] not in written):
                if name in before and before[name] == e:
                    continue
                if name in outer:
                    continue
                if name in cf[depth].get("free", ()):
                    outer.add(name)
                if name in before and e["t"] == before[name]["t"] == "array":
                    grad = _gradient_news(before[name], e)
                    if grad and e["id"] not in told:
                        parts.append(f"`{name}.grad` {grad}{where}")
                    if grad and {**e, "g": 0} == {**before[name], "g": 0}:
                        told.add(e["id"])
                        continue
                    if e["id"] == before[name]["id"] and e["id"] not in told:
                        if e["mem"] in shared:
                            told.add(e["id"])
                            parts.append(f"`{name}` shares its values with `{shared[e['mem']]}`, so it changed too{where}")
                            continue
                        shared[e["mem"]] = name
                if "id" in e:
                    if e["id"] in told:
                        continue
                    told.add(e["id"])
                cell = _one_cell(before[name], e) if name in before else None
                if name not in before:
                    parts.append(f"`{name}` = {text_of(e, objs=co)}{where}")
                elif cell:
                    r, c, was, now = cell
                    at = f"{name}[{r}, {c}]" if e["t"] == "array" else f"{name}[{r}][{c}]"
                    parts.append(f"`{at}` changed from {text_of(was, objs=po)} to {text_of(now, objs=co)}{where}")
                elif before[name]["t"] == e["t"] == "array" and before[name]["shape"] == e["shape"]:
                    was, now = array_text(before[name], shape=False), array_text(e, shape=False)
                    if was != now:
                        news = f"changed from {was} to {now}"
                    elif e["id"] != before[name]["id"] and _shown(e) is not None and _shown(e) == _shown(before[name]):
                        news = f"is a new {'tensor' if e.get('lib') == 'torch' else 'array'} whose values look the same"
                    else:
                        news = "has new values"
                    parts.append(f"`{name}` {news}{where}")
                else:
                    parts.append(f"`{name}` changed from {text_of(before[name], objs=po)} to {text_of(e, objs=co)}{where}")
            for name in before:
                if name not in after:
                    parts.append(f"`{name}` was deleted{where}")
        for key, o in co.items():  # the fields of nodes and other objects of the program's own classes
            if key not in po:
                continue
            before = dict(po[key]["fields"])
            for name, e in o["fields"]:
                if before.get(name) == e or ("id" in e and e["t"] != "ref" and e["id"] in told):
                    continue
                if "id" in e and e["t"] != "ref":
                    told.add(e["id"])
                if name in before and e["t"] == before[name]["t"] == "array":
                    grad = _gradient_news(before[name], e)
                    if grad:
                        parts.append(f"the `{name}.grad` of {po[key]['r']} {grad}")
                    if grad and {**e, "g": 0} == {**before[name], "g": 0}:
                        continue
                was = f" changed from {text_of(before[name], objs=po)} to" if name in before else " is now"
                parts.append(f"the `{name}` of {po[key]['r']}{was} {text_of(e, objs=co)}")
        if prev["event"] == "line" and len(cf) == len(pf):
            gone = [o["r"] for key, o in po.items() if key not in co]
            if gone:
                names = ", ".join(gone[:2]) + (f" and {len(gone) - 2} more" if len(gone) > 2 else "")
                parts.append(f"nothing refers to {names} any more")
        if cur["out"] > prev["out"]:
            printed = output[prev["out"] : cur["out"]].rstrip("\n").replace("\n", " ⏎ ")
            parts.append("it printed " + (printed if len(printed) <= 60 else printed[:59] + "…"))
        test = tests.get(prev["line"]) if prev["event"] == "line" and len(cf) <= len(pf) else None
        if test:
            kind, text, first, last = test
            inside = len(cf) == len(pf) and cur["event"] == "line" and first <= cur["line"] <= last
            if kind == "for":
                parts.append("the loop takes the next item" if inside else "the loop has no more items")
            else:
                parts.append(f"`{text}` is {'true' if inside else 'false'}")
        if cur["event"] == "end":
            parts.append("the program has finished")
        elif cur["event"] == "return":
            parts.append(f"`{cf[-1]['name']}` is about to return {text_of(cf[-1].get('ret'), objs=co)}")
        cur["note"] = head + (": " + "; ".join(parts) if parts else "") + "."


# ----------------------------------------------------------------------------- objects: names, places, calls


def label_objects(steps: list[dict]) -> None:
    """Give every object of every step its name in words ("r": ListNode(3)) and its short form ("v": 3), taken
    from the first of LABEL_FIELDS it has. An object with a `key` and a `val` (or `value`) shows both: Node(a: 1),
    short a:1. An object with none of these fields (a record such as a list class with `head` and `size`) is
    named by its class alone (`LinkedMap()`), so that its name does not change while its fields do."""
    for step in steps:
        for o in step.get("objs", {}).values():
            plain = [(name, e) for name, e in o["fields"] if e["t"] != "ref" and "items" not in e]
            pick = next((e for want in LABEL_FIELDS for name, e in plain if name == want), None)
            have = dict(plain)
            pair = next(((have["key"], have[name]) for name in ("val", "value") if "key" in have and name in have), None)
            if pair:
                key, val = (e["r"].strip("'\"") if e["t"] == "str" else e["r"] for e in pair)
                o["v"], o["r"] = f"{key}:{val}", f"{o['cls']}({key}: {val})"
                continue
            o["v"] = pick["r"] if pick else ""
            o["r"] = f"{o['cls']}({pick['r'] if pick else ''})"
            if child_links(o) is not None:
                o["flags"] = node_flags(o)  # what a node of a trie carries: `end`, `count=2`


def _links(objs: dict, field: str = "next") -> dict[int, int | None]:
    """{id: id of the object its `next` points to, or None} for the objects that have such a field."""
    has = {int(key) for key, o in objs.items() if any(name == field for name, _ in o["fields"])}
    out: dict[int, int | None] = {}
    for key, o in objs.items():
        if int(key) in has:
            e = dict(o["fields"])[field]
            out[int(key)] = e["id"] if e["t"] == "ref" and e["id"] in has else None
    return out


def place_chains(steps: list[dict]) -> None:
    """Give every linked node (an object with a `next` field) a place [x, y] that stays the same for the whole
    run, so that rewiring shows as arrows that move while the boxes stand still.

    A node gets its place when it is first seen. New nodes in front of a placed node go to its left, new nodes
    behind one to its right; when that place is taken (an insertion in the middle) they go a row lower and half a
    step aside. A node that is created first and linked in later is placed by that later link. Chains that are
    never linked to anything start a row of their own; nodes created one by one stand side by side.
    """
    pos: dict[int, tuple[float, int]] = {}
    lone_row: int | None = None  # the row of the node placed last, if it was placed on its own
    origin: dict[int, int] = {}  # row -> the row of the chain it hangs under (itself for a chain of its own)

    def free(x: float, y: int) -> bool:
        return all(py != y or abs(px - x) >= 0.75 for px, py in pos.values())

    def lower_row(xs: list[float], y: int) -> int:
        while not all(free(x, y) for x in xs):
            y += 1
        return y

    chains = [_links(step.get("objs", {})) for step in steps]

    def later_link(at: int, run: list[int]) -> tuple[int | None, int | None]:
        """(the placed node this new run will point to, the placed node that will point to it), read off the
        first later step that links the run to anything."""
        for chain in chains[at + 1 :]:
            if run[-1] not in chain:
                break
            target = chain[run[-1]]
            if target is not None and target not in run:
                return (target, None) if target in pos else (None, None)
            pointing = [q for q in chain if chain[q] == run[0] and q not in run]
            if pointing:
                return (None, pointing[0]) if pointing[0] in pos else (None, None)
        return None, None

    for at, chain in enumerate(chains):
        new = [k for k in chain if k not in pos]
        pointed = {chain[k] for k in new}
        heads = [k for k in new if k not in pointed] or new[:1]
        for head in heads:
            run, k = [], head
            while k is not None and k not in pos and k not in run:
                run.append(k)
                k = chain[k]
            n = len(run)
            behind = next((q for q in chain if q in pos and chain[q] == head), None)
            if (k is None or k not in pos) and behind is None:
                k, behind = later_link(at, run)
            lone = False
            if k is not None and k in pos:  # the run leads into a placed node: stand to its left
                px, py = pos[k]
                xs = [px - n + i for i in range(n)]
                y = py
                if not all(free(x, y) for x in xs):
                    xs = [x + 0.5 for x in xs]
                    y = lower_row(xs, py + 1)
                    origin.setdefault(y, origin[py])
            elif behind is not None:  # a placed node points to the run: stand to its right
                px, py = pos[behind]
                xs = [px + 1 + i for i in range(n)]
                y = py
                if not all(free(x, y) for x in xs):
                    xs = [x - 0.5 for x in xs]
                    y = lower_row(xs, py + 1)
                    origin.setdefault(y, origin[py])
            elif n == 1 and lone_row is not None:  # one more node on its own: next to the last one
                y = lone_row
                xs = [max(px for px, py in pos.values() if py == y) + 1]
                lone = True
            else:  # a chain of its own: a new row, starting at the left edge
                y = max((py for _, py in pos.values()), default=-1) + 1
                xs = [float(i) for i in range(n)]
                origin[y] = y
                lone = n == 1
            lone_row = y if lone else None
            for node, x in zip(run, xs):
                pos[node] = (x, y)
    if not pos:
        return
    for row in [r for r, top in origin.items() if r == top]:  # chains of their own start at the same left edge
        shift = min(x for x, y in pos.values() if y == row)
        for node, (x, y) in pos.items():
            if origin[y] == row:
                pos[node] = (x - shift, y)
    left = min(x for x, _ in pos.values())
    for step in steps:
        for key, o in step.get("objs", {}).items():
            if int(key) in pos:
                x, y = pos[int(key)]
                o["pos"] = [x - left, y]


def call_tree(steps: list[dict], names: list[str]) -> list[dict]:
    """The calls of the functions in `names`, in the order they start: {"id", "parent", "name", "args", "from":
    the first step of the call, "to": the step at which it returns (None if it never does), "ret"}. In `args` a
    list, dict or other container is named by its parameter (`largest(nums, 0, 3)`), so that the label stays
    short; numbers, strings and nodes show their value."""
    calls: dict[int, dict] = {}

    def brief(e: dict, objs: dict) -> str:
        if e["t"] == "ref":
            o = objs.get(str(e["id"]), {})
            return o.get("v") or o.get("cls", "object")
        return text_of(e, 14, objs)

    for k, step in enumerate(steps):
        frames, objs = step["frames"], step.get("objs", {})
        for depth, f in enumerate(frames):
            if f["name"] not in names or f["fid"] in calls:
                continue
            parent = next((g["fid"] for g in reversed(frames[:depth]) if g["name"] in names), None)
            args = ", ".join(name if "items" in e or e["t"] in ("dict", "set", "frozenset") else brief(e, objs) for name, e in f["vars"] if name not in f.get("free", ()))
            calls[f["fid"]] = {"id": f["fid"], "parent": parent, "name": f["name"], "args": args, "from": k, "to": None, "ret": None}
        if step["event"] == "return" and frames[-1]["fid"] in calls:
            call = calls[frames[-1]["fid"]]
            call["to"], call["ret"] = k, brief(frames[-1]["ret"], objs) if "ret" in frames[-1] else "nothing"
    return list(calls.values())


def reachable(values: list[dict], objs: dict) -> dict:
    """The objects of `objs` that the encoded `values` lead to, directly or through other objects."""
    found: dict = {}
    todo = list(values)
    while todo:
        e = todo.pop()
        if e["t"] == "ref":
            key = str(e["id"])
            if key in objs and key not in found:
                found[key] = objs[key]
                todo.extend(x for _, x in objs[key]["fields"])
        elif e["t"] == "dict":
            todo.extend(x for pair in e["items"] for x in pair)
        elif "items" in e:
            todo.extend(e["items"])
    return {key: objs[key] for key in objs if key in found}


def hand_state(step: dict, show: list[str], keep: list[str] | tuple = ()) -> dict:
    """What a by-hand exercise draws at one step: the variables named in `show` (each from the innermost running
    function that has it) and the objects they reach. The variables in `keep` are not drawn themselves, but what
    they reach is: nodes that a half-finished rewiring has cut off stay in the picture."""
    found: dict[str, dict] = {}
    for f in step["frames"]:
        found.update({name: e for name, e in f["vars"] if name in show or name in keep})
    pairs = [[name, found[name]] for name in show if name in found]
    roots = [e for _, e in pairs] + [found[name] for name in keep if name in found]
    return {"vars": pairs, "objs": reachable(roots, step.get("objs", {}))}


def structures_text(pairs: list, objs: dict, grids: list[str] | tuple = ()) -> list[str]:
    """Everything a by-hand exercise draws, one entry per variable (a grid named in `grids` takes a line per
    row); nodes that no drawn variable reaches any more (a rewiring cut them off) are listed as well."""
    lines = [structure_text(name, e, objs, grid=name in grids) for name, e in pairs]
    rest = [key for key in objs if key not in reachable([e for _, e in pairs], objs)]
    while rest:
        pointed = {str(e["id"]) for key in rest for _, e in objs[key]["fields"] if e["t"] == "ref"}
        head = next((key for key in rest if key not in pointed), rest[0])
        lines.append(structure_text("cut off", {"t": "ref", "id": int(head)}, objs))
        gone = reachable([{"t": "ref", "id": int(head)}], objs)
        rest = [key for key in rest if key not in gone]
    return lines


def grid_rows(e: dict) -> list[list[dict]] | None:
    """The cells of a value that can be drawn as a grid, row by row: a list of lists (or tuples), or a list of
    strings (one cell per character), or an array with two axes. None for anything else."""
    if e["t"] not in ("list", "tuple", "array") or not e.get("items") or len(e.get("shape", "rc")) != 2:
        return None
    rows = []
    for row in e["items"]:
        if row["t"] == "row":
            rows.append(row["items"])
        elif row["t"] == "str":
            rows.append([{"t": "str", "r": repr(ch), "s": ch, "n": 1} for ch in row["s"]])
        elif row["t"] in ("list", "tuple") and "items" in row:
            rows.append(row["items"])
        else:
            return None
    return rows


def _cell_text(e: dict, objs: dict) -> str:
    return e["s"] if e["t"] == "str" else text_of(e, 12, objs)


def child_links(o: dict) -> list[tuple[str, int]] | None:
    """[(label of the edge, id of the child)] for an object with a `children` field (a dict from a key to a
    node, or a list of nodes): the node of a trie or of any tree with many children. None without the field."""
    kids = dict(o["fields"]).get("children")
    if kids is None or "items" not in kids:
        return None
    if kids["t"] == "dict":
        return [(_cell_text(k, {}), v["id"]) for k, v in kids["items"] if v["t"] == "ref"]
    return [("", x["id"]) for x in kids["items"] if x["t"] == "ref"]


def node_flags(o: dict) -> list[str]:
    """What a node of a tree of children carries besides its children, as short words: `end` for a field
    `end = True`, `count=2` for a number that is not zero."""
    out = []
    for name, e in o["fields"]:
        if name == "children" or name in LABEL_FIELDS or e["t"] == "ref" or "items" in e:
            continue
        if e["t"] == "bool":
            if e["r"] == "True":
                out.append(name)
        elif e["t"] in ("int", "float"):
            if e["r"] not in ("0", "0.0"):
                out.append(f"{name}={e['r']}")
        elif e["t"] == "str" and e["s"]:
            out.append(f"{name}={e['s']}")
    return out


def structure_text(name: str, e: dict, objs: dict, grid: bool = False) -> str:
    """A drawn structure in words, for the terminal and for screen readers: a chain as `1 -> 2 -> None`, a tree
    as nested brackets `8 (3 (1, 6), 10 (-, 14))`, a tree of children the same way with the key of each edge, a
    grid row by row, anything else as its value."""
    rows = grid_rows(e) if grid or e["t"] == "array" else None
    if rows is not None:
        width = max((len(_cell_text(c, objs)) for row in rows for c in row), default=1)
        body = [f"  {r}: " + " ".join(_cell_text(c, objs).rjust(width) for c in row) for r, row in enumerate(rows)]
        return "\n".join([f"{name} (row: cells from column 0):"] + body)
    if e["t"] != "ref":
        return f"{name} = {text_of(e, 200, objs)}"

    def short(key: str) -> str:
        return objs[key].get("v") or objs[key]["cls"]

    def link(o: dict, field: str) -> str | None:
        f = dict(o["fields"]).get(field)
        return str(f["id"]) if f and f["t"] == "ref" and str(f["id"]) in objs else None

    key = str(e["id"])
    if key not in objs:
        return f"{name} = an object"
    fields = dict(objs[key]["fields"])
    if "next" in fields:
        seen, parts = set(), []
        while key is not None and key not in seen:
            seen.add(key)
            parts.append(short(key))
            key = link(objs[key], "next")
        parts.append("None" if key is None else f"back to {short(key)}")
        return f"{name}: " + " -> ".join(parts)
    if "left" in fields and "right" in fields:

        def tree(k: str | None, seen: frozenset) -> str:
            if k is None:
                return "-"
            if k in seen:
                return f"back to {short(k)}"
            left, right = link(objs[k], "left"), link(objs[k], "right")
            if left is None and right is None:
                return short(k)
            return f"{short(k)} ({tree(left, seen | {k})}, {tree(right, seen | {k})})"

        return f"{name}: " + tree(key, frozenset())
    if child_links(objs[key]) is not None:

        def many(k: str, edge: str, seen: frozenset) -> str:
            o = objs[k]
            flags = node_flags(o)
            text = (edge or o.get("v") or "*") + (f"[{', '.join(flags)}]" if flags else "")
            kids = [(label, str(child)) for label, child in child_links(o) or [] if str(child) in objs and str(child) not in seen]
            if not kids:
                return text
            return f"{text} ({', '.join(many(child, label, seen | {k}) for label, child in kids)})"

        return f"{name}: " + many(key, "", frozenset())
    inner = ", ".join(f"{f}={text_of(x, 40, objs)}" for f, x in objs[key]["fields"])
    return f"{name} = {objs[key]['cls']}({inner})"


# ----------------------------------------------------------------------------- graphs, forests, intervals
# A graph is written the way interview code writes it: a dict from a node to its neighbours (`{"A": ["B", "C"]}`,
# with weights `{"A": [("B", 4)]}` or `{"A": {"B": 4}}`) or a list of lists in which the index is the node.


def _key(e: dict):
    """The node that an encoded value names: a whole number or a string; None for anything else."""
    if e["t"] == "int":
        return int(e["r"])
    return e["s"] if e["t"] == "str" else None


def array_names(steps: list[dict]) -> list[str]:
    """The variables that hold an array or a tensor at some step; the page draws them as cells without being asked."""
    return list(dict.fromkeys(name for s in steps for f in s["frames"] for name, e in f["vars"] if e["t"] == "array"))


def graph_of(e: dict) -> dict | None:
    """{"nodes": [...], "edges": [(u, v, weight as text or None)]} for a value that is written as a graph, the
    nodes in the order they are first met; None for anything else."""
    if e["t"] == "dict":
        pairs = [(_key(k), v) for k, v in e["items"]]
    elif e["t"] == "list" and "items" in e:
        pairs = list(enumerate(e["items"]))
    else:
        return None
    nodes: list = []
    edges: list[tuple] = []
    for u, _ in pairs:
        if u is None:
            return None
        if u not in nodes:
            nodes.append(u)
    for u, outs in pairs:
        if outs["t"] == "dict":
            items = [(k, text_of(w, 6)) for k, w in outs["items"]]
        elif outs["t"] in ("list", "tuple", "set", "deque") and "items" in outs:
            items = []
            for x in outs["items"]:
                pair = x["t"] in ("tuple", "list") and "items" in x
                if pair and len(x["items"]) != 2:
                    return None
                items.append((x["items"][0], text_of(x["items"][1], 6)) if pair else (x, None))
        else:
            return None
        for k, weight in items:
            v = _key(k)
            if v is None:
                return None
            if v not in nodes:
                nodes.append(v)
            edges.append((u, v, weight))
    return {"nodes": nodes, "edges": edges}


def graph_layout(steps: list[dict], name: str) -> dict | None:
    """Where the nodes of the graph `name` stand for the whole run, so that they do not move while edges come and
    go: {"nodes": [[node, column, row], ...], "directed": bool}, worked out from every node and edge the variable
    ever has. A directed graph without a cycle is laid out in columns, every arrow pointing to the right; any
    other graph in rows, by the number of edges from the first node of each connected part."""
    nodes: list = []
    edges: list[tuple] = []
    for step in steps:
        for f in step["frames"]:
            for var, e in f["vars"]:
                g = graph_of(e) if var == name else None
                if g:
                    nodes.extend(n for n in g["nodes"] if n not in nodes)
                    edges.extend(pair for pair in ((u, v) for u, v, _ in g["edges"]) if pair not in edges)
    if not nodes:
        return None
    pairs = set(edges)
    directed = any((v, u) not in pairs for u, v in pairs if u != v)
    out_of: dict = {n: [] for n in nodes}
    both: dict = {n: [] for n in nodes}
    for u, v in edges:
        out_of[u].append(v)
        both[u].append(v)
        both[v].append(u)
    layer: dict = {}
    if directed:  # columns by the longest path from a node without incoming edges, when there is no cycle
        waiting = {n: sum(1 for u, v in pairs if v == n and u != n) for n in nodes}
        ready = [n for n in nodes if waiting[n] == 0]
        for n in ready:
            layer.setdefault(n, 0)
        k = 0
        while k < len(ready):
            u = ready[k]
            k += 1
            for v in out_of[u]:
                if v == u:
                    continue
                layer[v] = max(layer.get(v, 0), layer[u] + 1)
                waiting[v] -= 1
                if waiting[v] == 0:
                    ready.append(v)
        if len(ready) == len(nodes):
            columns: dict[int, list] = {}
            for n in nodes:
                columns.setdefault(layer[n], []).append(n)
            tallest = max(len(c) for c in columns.values())
            placed = [[n, col, i + (tallest - len(members)) / 2] for col, members in sorted(columns.items()) for i, n in enumerate(members)]
            return {"nodes": placed, "directed": True, "flow": "right"}
    placed = []
    seen: set = set()
    left = 0.0
    for start in nodes:  # one connected part after the other, side by side
        if start in seen:
            continue
        seen.add(start)
        levels = [[start]]
        while True:
            nxt = []
            for u in levels[-1]:
                for v in both[u]:
                    if v not in seen:
                        seen.add(v)
                        nxt.append(v)
            if not nxt:
                break
            levels.append(nxt)
        widest = max(len(level) for level in levels)
        for row, level in enumerate(levels):
            placed.extend([n, left + i + (widest - len(level)) / 2, row] for i, n in enumerate(level))
        left += widest + 0.4
    return {"nodes": placed, "directed": directed, "flow": "down"}


def forest_ok(e: dict) -> bool:
    """A list in which cell i holds the parent of i (itself, a negative number or None for a root)."""
    if e["t"] != "list" or "items" not in e or e["n"] > len(e["items"]):
        return False
    return all(x["t"] == "NoneType" or (x["t"] == "int" and int(x["r"]) < e["n"]) for x in e["items"])


def intervals_ok(e: dict) -> bool:
    """A list of pairs of numbers, each pair a start and an end that is not before it."""
    if e["t"] not in ("list", "tuple", "deque") or "items" not in e:
        return False
    for x in e["items"]:
        if x["t"] not in ("list", "tuple") or len(x.get("items", [])) != 2 or any(y["t"] not in ("int", "float") for y in x["items"]):
            return False
        if float(x["items"][0]["r"]) > float(x["items"][1]["r"]):
            return False
    return True


# ----------------------------------------------------------------------------- running


def trace_snippet(source: str, timeout: float | None = None, hash_seed: str | None = None) -> dict:
    """Run a program and record its steps. Returns {ok, error, timed_out, truncated, steps, output, hits, markers}."""
    timeout = SNIPPET_TIMEOUT_S if timeout is None else timeout
    markers = ask_markers(source)
    moves, _ = act_markers(source)
    base = {"ok": False, "error": "", "timed_out": False, "truncated": False, "steps": [], "output": "", "hits": {}, "markers": markers}
    limits = ",".join(str(n) for n in (MAX_STEPS, MAX_ITEMS, MAX_DEPTH, MAX_TEXT, ASKS_PER_LINE, MAX_OBJECTS, MAX_CELLS))
    env = snippet_env()
    if hash_seed is not None:
        env["PYTHONHASHSEED"] = hash_seed
    asks = {str(line): expr for line, expr in markers.items() if expr}
    acts = {str(line): {"verb": m["verb"], "parts": m["parts"]} for line, m in moves.items()}
    cmd = [sys.executable, "-c", _TRACE_RUNNER, source, json.dumps(asks), limits, json.dumps(acts)]
    proc = run_process(cmd, env=env, timeout=timeout)
    if proc.timed_out:
        return {**base, "timed_out": True}
    if _MARKER not in proc.stdout:
        return {**base, "error": proc.stdout[-5000:] or "The run crashed without output."}
    result = json.loads(proc.stdout.rpartition(_MARKER)[2].strip().splitlines()[0])
    result["hits"] = {int(k): v for k, v in result.get("hits", {}).items()}
    label_objects(result["steps"])
    place_chains(result["steps"])
    describe(result["steps"], source, result.get("output", ""))
    return {**base, **result}


def same_answer(given: str, text: str) -> bool:
    """Does what the learner typed name the value whose canonical text is `text`?

    Both are read as Python literals where possible, so spacing, quote style and the order of a set do not matter;
    a string may be typed without its quotes, and true/false/none in any case.
    """
    given = given.strip()
    if not given:
        return False

    def literal(s: str):
        try:
            return True, ast.literal_eval(s)
        except (ValueError, SyntaxError, MemoryError, RecursionError):
            return False, None

    def plain(v):
        return list(v) if isinstance(v, tuple) else v

    def near(want, got) -> bool:
        """Equal, or a decimal fraction that was typed rounded to at least two places: 0.67 for 0.6667."""
        want, got = plain(want), plain(got)
        if isinstance(want, list) and isinstance(got, list):
            return len(want) == len(got) and all(map(near, want, got))
        if want == got:
            return isinstance(want, bool) == isinstance(got, bool) or isinstance(want, float)
        if isinstance(want, float) and isinstance(got, float):
            places = len(repr(got).partition(".")[2])
            return places >= 2 and abs(want - got) <= 0.5 * 10**-places * 1.0001
        return False

    ok_want, want = literal(text)
    if ok_want and isinstance(want, str) and given == want:
        return True  # a string typed without its quotes, even one that reads as a number: 10101110, 007
    ok_got, got = literal(given)
    if ok_want and ok_got:
        if isinstance(want, bool) != isinstance(got, bool):
            return False
        return plain(want) == plain(got) or near(want, got)
    if ok_want and isinstance(want, str):
        return given == want
    if ok_want and (want is None or isinstance(want, bool)):
        return given.casefold() == text.casefold()

    def loose(s: str) -> str:
        s = re.sub(r"^(np|numpy|torch)\.(?=[a-z]+\d*$)", "", s.strip())  # np.float64 for float64
        return re.sub(r" ?([,:()\[\]{}]) ?", r"\1", re.sub(r"\s+", " ", s.strip()).replace('"', "'"))

    return loose(given) == loose(text)
