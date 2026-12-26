"""pe05 · A Thread-Safe Bounded Queue  (medium · 30 min)

Skills: Lock + Condition, "while not ready: wait()", deadlines, clean shutdown    Similar: queue.Queue, Go channels
Why it matters: practical-engineering rounds test concurrency: reported Anthropic live-coding tasks include making a
web crawler concurrent (prep-site report), and a Google DeepMind candidate's recruiter listed SWE and systems
fundamentals for the "quiz" (candidate blog). This producer-consumer queue sits under data loaders, inference-server
batching and robot sensor pipelines; "why a while loop, not an if?" is the classic follow-up. This exact task is
illustrative, not a reported question.

Problem
-------
Implement `BoundedQueue`, a first-in-first-out queue holding at most `capacity` items that many threads may use at
once. Build it from `threading.Lock` / `threading.Condition` and a `collections.deque`; do not use `queue.Queue`,
`queue.SimpleQueue` or `multiprocessing`. The exceptions `Full`, `Empty` and `Closed` are given below.
The spec grows in four levels (tests test_level<N>_...); run one level with:  pytest <test file> -k level1

Level 1 - the single-threaded API
    BoundedQueue(capacity)      raise ValueError if capacity < 1. Store it as the attribute `capacity`.
    put(item, timeout=None)     append item at the back.
    get(timeout=None) -> item   remove and return the item at the front (the oldest one).
    len(q)                      number of items currently stored.
    * Any object is a valid item, including None, 0 and "" (do not use None as a marker for "no item").
    * timeout=0 means "never wait": put on a full queue raises Full, get on an empty queue raises Empty, at once.
    * A negative timeout raises ValueError. A failed put leaves the queue unchanged.

Level 2 - blocking, many threads
    * timeout=None means "wait as long as needed": put blocks while the queue is full, get blocks while it is empty.
    * Any number of producer and consumer threads may call put/get concurrently: no item is ever lost or returned
      twice, the capacity is never exceeded, and items come out in the order they went in.
    * Waiting must not burn CPU (no polling loops with time.sleep) and must not hold the lock.

Level 3 - timeouts
    * timeout > 0 (seconds, a float) means "wait at most this long": if no space (put) or no item (get) became
      available in time, raise Full or Empty; a failed put does not add the item.
    * The timeout is a total budget for the call, measured from when it starts: being woken up and finding that
      another thread got there first does not restart it.
    Timeouts are real seconds (Condition.wait measures real time); the tests keep them well below a second.

Level 4 - close()
    close() -> None     mark the queue closed and wake up every thread blocked in put or get. Calling it again
                        does nothing.
    closed              read-only property: True once close() has been called.
    * After close, put raises Closed (also if it was already blocked waiting for space); the item is not added.
    * get keeps returning the remaining items; once the queue is closed AND empty, get raises Closed at once,
      whatever the timeout (also if it was already blocked waiting for an item).
    * Closed takes precedence over Full and Empty.

Examples
--------
    q = BoundedQueue(2)
    q.put("a"); q.put("b")
    len(q)                  ->  2
    q.put("c", timeout=0)   ->  raises Full           # full, and not allowed to wait
    q.get(), q.get()        ->  ("a", "b")            # first in, first out
    q.get(timeout=0.01)     ->  raises Empty          # after waiting ~0.01 s

    # a consumer thread blocked in q.get() returns "x" as soon as another thread calls q.put("x")

    q.put(1); q.close()
    q.put(2)                ->  raises Closed
    q.get()                 ->  1                     # remaining items are still delivered
    q.get()                 ->  raises Closed         # closed and drained

Aim for
-------
O(1) put/get, one lock. Before coding, say out loud the condition each side waits for and who notifies whom. Then
explain why the wait sits inside a while loop, and what close() must do so no thread sleeps forever.
"""

from __future__ import annotations

import threading
import time
from collections import deque
from typing import Any


class Full(Exception):
    """Raised by put() when the queue stays full until the timeout runs out."""


class Empty(Exception):
    """Raised by get() when the queue stays empty until the timeout runs out."""


class Closed(Exception):
    """Raised by put() after close(), and by get() once the queue is closed and empty."""


class BoundedQueue:
    """Thread-safe FIFO queue with a fixed capacity, timeouts and close() (see the module docstring)."""

    def __init__(self, capacity: int) -> None:
        # TODO: validate capacity and store it as self.capacity, then create the rest of your state (the items,
        # a lock, condition variable(s), ...). Use instance attributes; the state grows with the levels.
        raise NotImplementedError

    # ---- Levels 1-3 -------------------------------------------------------------------------------------------

    def put(self, item: Any, timeout: float | None = None) -> None:
        # TODO: your code here
        raise NotImplementedError

    def get(self, timeout: float | None = None) -> Any:
        # TODO: your code here
        raise NotImplementedError

    def __len__(self) -> int:
        # TODO: your code here
        raise NotImplementedError

    # ---- Level 4 ----------------------------------------------------------------------------------------------

    def close(self) -> None:
        # TODO: your code here
        raise NotImplementedError

    @property
    def closed(self) -> bool:
        # TODO: your code here
        raise NotImplementedError
