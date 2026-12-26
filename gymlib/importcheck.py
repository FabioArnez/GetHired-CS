"""Import each given file; print '<path>\t<error>' for the ones that fail (used by gym.py selfcheck)."""

import sys

from gymlib.loader import load_file

for path in sys.argv[1:]:
    try:
        load_file(path)
    except BaseException as exc:  # noqa: BLE001 — report anything, including SystemExit
        first = str(exc).splitlines()[0] if str(exc) else ""
        print(f"{path}\t{type(exc).__name__}: {first}")
