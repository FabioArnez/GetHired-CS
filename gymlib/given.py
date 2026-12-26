"""What the gym gives to every C++ and Rust answer, shown to the learner: the part of gym.hpp and gym.rs meant for them.

The code comes from the files themselves (gymlib/bridge/), so it cannot say something else than what is compiled.
"""

from __future__ import annotations

import re
from pathlib import Path

from gymlib.loader import ROOT

HERE = Path(__file__).resolve().parent / "bridge"
FILES = {"cpp": "gym.hpp", "rust": "gym.rs"}

TEXTS = {
    "cpp": """
**`gym.hpp` is a small file of this gym, not a part of C++.** Every C++ exercise starts with `#include "gym.hpp"`, and the
programs in the lessons have it too, although they do not show the line. It gives you:

- **The usual standard headers** and `using namespace std;`, so `vector` and `sort` work straight away. Add any other header
  yourself, such as `#include <ranges>`.
- **Node types** for linked lists, trees and graphs: `ListNode`, `TreeNode` and `GraphNode`.
- **`show(x)`**, which turns a value into text while you look for a mistake: `cout << show(nums) << "\\n";`
- **`NotImplemented`**, which the parts you have not written yet throw.

**Without the gym**, in a plain editor, you write the headers yourself: `#include <vector>`, `#include <unordered_map>`. Many
teams also prefer `std::vector` to `using namespace std;`. You can practise both here, but the gym does not notice when you
forget a header.
""",
    "rust": """
**`gym` is a small crate of this gym, not a part of Rust.** The exercises that need it start with `use gym::*;`. It gives you
**node types** and nothing else: `ListNode`, `TreeNode`, `GraphNode`, and `SharedNode` for a list that may contain a cycle.

**Rust itself always gives you** `Vec`, `String`, `Option`, `Result` and `Box`.

**The rest you import yourself**, here as anywhere else:

```rust
use std::cell::RefCell;
use std::cmp::Reverse;
use std::collections::{BTreeMap, BinaryHeap, HashMap, HashSet, VecDeque};
use std::rc::Rc;
```

If you forget one, the compiler says so and usually suggests the line. To look at a value, write `println!("{:?}", x);`.
""",
}


def code(lang: str) -> str:
    """The file as far as it concerns the learner: without the body of `show`, and without the gym's side of the bridge."""
    text = (HERE / FILES[lang]).read_text()
    if lang == "cpp":
        shown, n = re.subn(r"(?ms)^(string show\(const T& x\)) \{\n.*?^\}$", r"\1;  // its body is left out here", text)
    else:
        shown, n = re.subn(r"(?ms)\A.*?^(?=use )|^pub mod bridge \{\n.*\Z", "", text)
        n -= 1
    if n != 1:
        raise ValueError(f"{FILES[lang]} has another form than gymlib/given.py expects")
    return shown.strip() + "\n"


def view(lang: str) -> dict:
    """The text and the code; the types come before the long list of headers. Raises KeyError for a language that is given nothing."""
    text = code(lang)
    parts = [{"title": "Types" if lang == "rust" else "Types and helpers", "code": text}]
    if lang == "cpp":
        headers, using, rest = text.partition("using namespace std;\n")
        parts = [{**parts[0], "code": rest.strip() + "\n"}, {"title": "Headers", "code": headers + using}]
    return {"lang": lang, "path": str((HERE / FILES[lang]).relative_to(ROOT)), "text": TEXTS[lang].strip(), "parts": parts}
