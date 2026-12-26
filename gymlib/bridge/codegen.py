"""The generated main program: for each function the tests call, decode the arguments, call it, encode the answer."""

from __future__ import annotations

from gymlib.bridge.signatures import Native, Param
from gymlib.bridge.wire import contains

_CPP_NODE = {"list": "ListNode", "tree": "TreeNode", "graph": "GraphNode"}
_RUST_TABLE = {"list": "read_lists", "tree": "read_trees", "shared": "read_shared", "graph": "read_graph"}


def node_kind(n: Native) -> str | None:
    """The kind of node in a signature (one kind per function)."""
    for t in [*(p.type for p in n.params), n.returns]:
        if hit := contains(t, "node"):
            return hit[1]
    return None


def is_numbers(p: Param) -> bool:
    """A vector of 32- or 64-bit integers: long ones are kept by the program (worker.py)."""
    t = p.type
    return t[0] == "seq" and t[1][0] == "int" and (t[1][3] - t[1][2]).bit_length() >= 32 and p.text.replace("std::", "").startswith(("vector", "Vec<"))


def cpp(natives: list[Native], source_path: str) -> str:
    out = ['#include "harness.hpp"', f'#include "{source_path}"', "namespace bridge {", "void dispatch(int fn, Reader& r, Writer& w) {", "switch (fn) {"]
    for i, n in enumerate(natives):
        w, node = n.wanted, node_kind(n)
        out.append(f"case {i}: {{  // {w.owner + '::' if w.owner else ''}{n.name}")
        if node:
            out.append(f"Table<{_CPP_NODE[node]}>::read(r);")
        if w.owner and w.kind != "init":
            out.append(f"auto& self = *objects<{w.owner}>[r.raw<uint32_t>()];")
        names = []
        for j, p in enumerate(n.params):
            if p.type[0] == "object":
                out.append(f"auto& a{j} = *objects<{p.type[1]}>[r.raw<uint32_t>()];")
                names.append(f"&a{j}" if p.text.endswith("*") else f"a{j}")
                continue
            out.append(f"using A{j} = {p.text}; A{j} a{j} = argument<A{j}>(r);")
            names.append(f"a{j}")
        args = ", ".join(names)
        if w.kind == "init":
            out.append(f"{{ Clock clock; objects<{w.owner}>.push_back(new {w.owner}({args})); }}")
            out.append(f"w.raw<uint32_t>(objects<{w.owner}>.size() - 1);")
        else:
            call = f"{'self.' if w.owner else '::'}{n.name}({args})"
            if n.returns == ("void",):
                out.append(f"{{ Clock clock; {call}; }}")
            else:
                out.append(f"auto res = [&] {{ Clock clock; return {call}; }}();")
                out.append("put(w, res);")
            out += [f"put(w, a{j});" for j, p in enumerate(n.params) if p.back and p.type[0] != "object"]
        if node:
            out.append(f"Table<{_CPP_NODE[node]}>::write(w);")
        out.append("break; }")
    return "\n".join([*out, "}", "}", "}", ""])


def rust(natives: list[Native], source_path: str) -> str:
    classes = dict.fromkeys(n.wanted.owner for n in natives if n.wanted.owner)
    out = [
        "#![allow(warnings)]", "use gym::bridge::*;", f'#[path = "{source_path}"] mod answer;', "mod types {",
        "pub use std::{cell::RefCell, collections::*, rc::Rc}; pub use gym::{GraphNode, ListNode, SharedNode, TreeNode};", "}",
        "use types::*;", "fn main() { run(|| {",
        *(f"let mut objects_{c}: Vec<answer::{c}> = vec![];" for c in classes),
        "serve(move |f, r, w| match f {",
    ]
    for i, n in enumerate(natives):
        w, node = n.wanted, node_kind(n)
        out.append(f"{i} => {{ // {w.owner + '::' if w.owner else ''}{n.name}")
        if node:
            out.append(f"Nodes::{_RUST_TABLE[node]}(r);")
        if w.owner and w.kind != "init":
            out.append("let me = r.u32();")
        names = []
        for j, p in enumerate(n.params):
            if p.type[0] == "object":
                out.append(f"let a{j} = r.u32();")
                names.append(f"{p.ref} objects_{p.type[1]}[a{j}]")
                continue
            read = "numbers(r)" if is_numbers(p) else "Codec::read(r)"
            out.append(f"let mut a{j}: {p.text} = {read};")
            names.append(f"{p.ref} a{j}")
        args = ", ".join(names)
        if node:
            out.append("r.nodes.numbers_for(w);")
        if w.kind == "init":
            out.append(f"objects_{w.owner}.push(timed(|| answer::{w.owner}::new({args}))); w.len(objects_{w.owner}.len() - 1);")
        else:
            target = f"objects_{w.owner}[me].{n.name}" if w.owner else f"answer::{n.name}"
            out.append(f"let res = timed(|| {target}({args}));")
            if n.returns != ("void",):
                out.append("res.write(w);")
            out += [f"a{j}.write(w);" for j, p in enumerate(n.params) if p.back and p.type[0] != "object"]
        if node:
            out.append("Nodes::finish(w);")
        out.append("}")
    return "\n".join([*out, "_ => unreachable!(),", "}) }) }", ""])
