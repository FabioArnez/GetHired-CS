"""Which call made a test fail (gymlib/failing.py): run real tests against answers that are wrong on purpose."""

from __future__ import annotations

import re
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from gymlib import service as svc  # noqa: E402
from gymlib.catalog import load_catalog  # noqa: E402
from gymlib.loader import load_file  # noqa: E402

EXERCISES = {e.id: e for e in load_catalog()[0]}


def with_body(ex, body: str) -> str:
    """The solution file with `body` in the place of every marked part."""
    out, skip = [], False
    for line in ex.python_source().splitlines():
        if re.match(r"\s*# >>> SOLUTION", line):
            skip = True
            indent = line[: len(line) - len(line.lstrip())]
            out += [indent + x for x in body.splitlines()]
        elif re.match(r"\s*# <<< SOLUTION", line):
            skip = False
        elif not skip:
            out.append(line)
    return "\n".join(out) + "\n"


def run(tmp_path, ex_id: str, code: str) -> tuple[Path, dict]:
    ex = EXERCISES[ex_id]
    path = tmp_path / ex.relpath
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(code)
    result = svc.run_tests(ex, str(tmp_path))
    return path, {c.name: c for c in result.cases}


@pytest.mark.parametrize(
    ("ex_id", "test", "code"),
    [
        ("alg01", "test_examples", "two_sum([2, 7, 11, 15], 9)"),
        ("alg20", "test_example", "x = MinStack()\nx.push(5)\nx.push(2)\nx.push(7)\nx.get_min()"),
        ("alg32", "test_single_nodes", "merge_two_lists(from_list([1]), from_list([2]))"),
        ("alg42", "test_examples", "is_valid_bst(from_level_list([2, 1, 3]))"),
        ("alg55", "test_star_and_complete_graph", None),
        ("np03", "test_one_hot", "one_hot(np.array([2, 0]), 3)"),
        ("ldp05", None, None),
    ],
)
def test_the_call_can_be_typed_and_gives_the_same(tmp_path, ex_id, test, code):
    path, cases = run(tmp_path, ex_id, with_body(EXERCISES[ex_id], "return None"))
    failed = [c for c in cases.values() if c.outcome == "fail"]
    assert failed and all(c.call for c in failed), {c.name: c.message for c in failed if not c.call}
    if code:
        assert cases[test].call["code"] == code
    for c in failed:
        if c.call["tryable"]:
            names = dict(vars(load_file(path)))
            *before, last = c.call["code"].split("\n")
            exec("\n".join(before), names)
            assert repr(eval(last, names)) == c.call["returned"] == "None", c.call


def test_what_came_back(tmp_path):
    _, cases = run(tmp_path / "a", "alg01", with_body(EXERCISES["alg01"], "return nums[99]"))
    call = cases["test_examples"].call
    assert call["raised"] == "IndexError: list index out of range" and not call["returned"] and not call["tripped"]

    _, cases = run(tmp_path / "b", "alg31", with_body(EXERCISES["alg31"], "return head"))
    call = cases["test_examples"].call
    assert (call["code"], call["returned"]) == ("to_list(reverse_list(from_list([1, 2, 3, 4, 5])))", "[1, 2, 3, 4, 5]")

    _, cases = run(tmp_path / "c", "alg79", with_body(EXERCISES["alg79"], "matrix.reverse()"))
    call = cases["test_examples"].call
    assert call["code"].startswith("rotate([[1, 2") and call["returned"] == "None" and call["changed"].startswith("[["), call

    # the test needs a list and gets None: its own TypeError is not the learner's
    _, cases = run(tmp_path / "d", "alg04", with_body(EXERCISES["alg04"], "return None"))
    call = cases["test_counts_matter_not_just_letters"].call if "test_counts_matter_not_just_letters" in cases else next(c.call for n, c in cases.items() if n.startswith("test_counts_matter"))
    assert call["tripped"] == "TypeError: 'NoneType' object is not iterable"

    # a recursion is one call from outside, and it is not made deeper by the recorder
    body = "if root is None:\n    return 0\nreturn 2 + max_depth(root.left) + max_depth(root.right)"
    _, cases = run(tmp_path / "e", "alg37", with_body(EXERCISES["alg37"], body))
    assert cases["test_single_node"].call["code"] == "max_depth(from_level_list([7]))"
    assert cases["test_single_node"].call["returned"] == "2"


def test_a_right_answer_is_left_alone(tmp_path):
    result = svc.run_tests(EXERCISES["alg20"], "solutions")
    assert result.ok and not any(c.call for c in result.cases)


def test_the_second_run_prints_nothing(tmp_path):
    ex = EXERCISES["alg01"]
    path = tmp_path / ex.relpath
    path.parent.mkdir(parents=True)
    path.write_text(with_body(ex, "print('LOOK', nums)\nreturn [0, 0]"))
    result = svc.run_tests(ex, str(tmp_path))
    dots = next(x for x in result.output.splitlines() if re.search(r"[.F]{3}", x))
    assert "LOOK" not in dots and re.fullmatch(r"[.F]+\s*(\[100%\])?", dots), result.output[:600]
    first = result.output.split("Captured stdout call")[1]
    assert first.count("LOOK [2, 7, 11, 15]") == 1, "what the first run printed is still there, once"


@pytest.mark.parametrize("lang", ["cpp", "rust"])
def test_a_compiled_answer_that_hangs_is_not_run_again_but_a_crash_is(tmp_path, lang):
    from gymlib import langs

    try:
        langs.compiler(lang)
    except langs.ToolchainError as exc:
        pytest.skip(str(exc))
    ex = EXERCISES["alg01"].in_lang(lang)
    head = {"cpp": '#include "gym.hpp"\nvector<int> two_sum(const vector<int>& nums, int target) {', "rust": "pub fn two_sum(nums: &[i32], target: i32) -> Vec<usize> {"}[lang]
    crash = {"cpp": "cout << nums.size() << endl; return {nums[nums.size() + 5]};", "rust": 'println!("{}", nums.len()); vec![nums[nums.len() + 5] as usize]'}[lang]
    path = tmp_path / ex.relpath
    path.parent.mkdir(parents=True)

    path.write_text(f"{head} {crash} }}\n")
    result = svc.run_tests(ex, str(tmp_path))
    failed = [c for c in result.cases if c.outcome == "fail"]
    assert failed and failed[0].call and failed[0].call["raised"], [c.message for c in failed]

    if lang == "rust":
        return  # the same code waits for both languages, and it takes a while
    path.write_text(f"{head} volatile int x = 0; while (true) x = x ^ 1; return {{}}; }}\n")
    start = time.monotonic()
    result = svc.run_tests(ex, str(tmp_path))
    hung = [c for c in result.cases if "did not finish" in c.message + c.details]
    assert len(hung) >= 3 and not any(c.call for c in hung)
    assert time.monotonic() - start < 10 + 2 * len(result.cases) + 6, "each call that hangs is waited for once"
