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


# >>> HIDE
HINTS = [
    "State: a deque of items, a `closed` flag, ONE threading.Lock, and two threading.Condition objects built on "
    "that same lock: `not_full` (producers wait on it) and `not_empty` (consumers wait on it). Every read or write "
    "of the deque or the flag happens while holding the lock (`with self._not_empty: ...`).",
    "put: with the lock held, `while full and not closed: not_full.wait(...)`; then raise Closed if closed, else "
    "append and `not_empty.notify()` (one new item -> one consumer can make progress). get mirrors it: wait while "
    "empty and not closed, pop from the left, `not_full.notify()`. cond.wait() releases the lock while sleeping "
    "and re-acquires it before returning, so re-check the condition every time: that is the while loop.",
    "Timeouts: compute `deadline = time.monotonic() + timeout` once, before the loop. Inside the loop, "
    "`remaining = deadline - time.monotonic()`; if remaining <= 0 raise Full/Empty, else wait(remaining). "
    "timeout=None -> wait(None); timeout=0 -> the first check raises immediately.",
    "close: set the flag under the lock, then notify_all() on BOTH conditions so every sleeper wakes, re-checks its "
    "loop condition and leaves. In get, test 'is there an item?' before 'is it closed?', so remaining items are "
    "drained first.",
]
# <<< HIDE


class BoundedQueue:
    """Thread-safe FIFO queue with a fixed capacity, timeouts and close() (see the module docstring)."""

    def __init__(self, capacity: int) -> None:
        # >>> SOLUTION
        if capacity < 1:
            raise ValueError(f"capacity must be >= 1, got {capacity}")
        self.capacity = capacity
        self._items: deque[Any] = deque()
        self._closed = False
        # One lock guards ALL shared state. Two conditions share it, so that a put wakes only consumers and a get
        # wakes only producers: each notify() then goes to a thread that can actually make progress.
        self._lock = threading.Lock()
        self._not_empty = threading.Condition(self._lock)  # consumers wait here
        self._not_full = threading.Condition(self._lock)  # producers wait here
        # === STUB
        # # TODO: validate capacity and store it as self.capacity, then create the rest of your state (the items,
        # # a lock, condition variable(s), ...). Use instance attributes; the state grows with the levels.
        # raise NotImplementedError
        # <<< SOLUTION
    # >>> HIDE

    @staticmethod
    def _deadline(timeout: float | None) -> float | None:
        if timeout is None:
            return None
        if timeout < 0:
            raise ValueError(f"timeout must be >= 0 or None, got {timeout}")
        # Absolute deadline, computed ONCE: a wake-up that finds nothing to do must not restart the clock.
        return time.monotonic() + timeout

    @staticmethod
    def _remaining(deadline: float | None) -> float | None:
        # None = wait forever; a value <= 0 = time is up.
        return None if deadline is None else deadline - time.monotonic()
    # <<< HIDE

    # ---- Levels 1-3 -------------------------------------------------------------------------------------------

    def put(self, item: Any, timeout: float | None = None) -> None:
        # >>> SOLUTION
        deadline = self._deadline(timeout)  # validates timeout before touching any state
        with self._not_full:  # acquires the shared lock
            # WHILE, not if: after wait() returns, another producer may already have filled the slot we were woken
            # for (or the wake-up was spurious). Only a fresh check under the lock tells the truth.
            while len(self._items) >= self.capacity and not self._closed:
                remaining = self._remaining(deadline)
                if remaining is not None and remaining <= 0:
                    raise Full(f"queue still full after {timeout} s")
                self._not_full.wait(remaining)  # releases the lock while asleep, re-acquires before returning
            if self._closed:
                raise Closed("put() on a closed queue")
            self._items.append(item)
            self._not_empty.notify()  # one new item -> wake (at most) one consumer
        # <<< SOLUTION

    def get(self, timeout: float | None = None) -> Any:
        # >>> SOLUTION
        deadline = self._deadline(timeout)
        with self._not_empty:
            while not self._items and not self._closed:
                remaining = self._remaining(deadline)
                if remaining is not None and remaining <= 0:
                    raise Empty(f"queue still empty after {timeout} s")
                self._not_empty.wait(remaining)
            if not self._items:  # the loop only exits empty when the queue is closed: drained -> Closed
                raise Closed("get() on a closed, drained queue")
            item = self._items.popleft()
            self._not_full.notify()  # one free slot -> wake (at most) one producer
            return item
        # <<< SOLUTION

    def __len__(self) -> int:
        # >>> SOLUTION
        with self._lock:  # cheap, and keeps every access to shared state under the one lock
            return len(self._items)
        # <<< SOLUTION

    # ---- Level 4 ----------------------------------------------------------------------------------------------

    def close(self) -> None:
        # >>> SOLUTION
        with self._lock:
            self._closed = True
            # notify_all on BOTH conditions: every blocked producer must raise Closed, and every blocked consumer
            # must either take a remaining item or raise Closed. notify() would leave the others asleep forever.
            self._not_empty.notify_all()
            self._not_full.notify_all()
        # <<< SOLUTION

    @property
    def closed(self) -> bool:
        # >>> SOLUTION
        with self._lock:
            return self._closed
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: put / get / len / close are O(1) apart from waiting (deque append / popleft; notify is O(1),
#   notify_all is O(number of waiters)). Memory O(capacity).
#
# The shape to know by heart (it is the whole exercise):
#     with cond:                              # 1. take the lock
#         while not ready() and not closed:   # 2. re-check the predicate on EVERY wake-up
#             cond.wait(remaining)            # 3. atomically release the lock, sleep, re-acquire
#         ...act on the shared state...       # 4. the predicate is true AND we hold the lock
#         other_cond.notify()                 # 5. tell the other side that its predicate may now be true
#   threading.Condition.wait_for(predicate, timeout) packages steps 2-3 (with a correct deadline) in one call.
#
# Why "while not ready: wait()" and not "if not ready: wait()":
#   * Stolen wake-ups. notify() makes a waiter runnable, but it still has to re-acquire the lock, and a thread that
#     just arrived may get the lock first ("barging") and take the item. With `if`, the woken consumer then pops
#     from an empty deque (IndexError) or a producer overfills the queue.
#   * notify_all() wakes every waiter although only one of them can take the single new item.
#   * Spurious wake-ups: POSIX pthread_cond_wait, Java's Object.wait and C++ std::condition_variable may all
#     return without any notify. CPython's Condition happens not to, but the Python docs still prescribe the loop,
#     and the first two reasons apply in any case.
#   * A timed wait returning tells you nothing about the predicate either; only the check under the lock does.
#
# Timeouts are a deadline, not a per-wait duration: `while ...: cond.wait(timeout)` restarts the full timeout on
#   every wake-up that finds nothing to do, so a busy queue can hold get(timeout=1) for far longer than 1 s. Use
#   time.monotonic(), never time.time(): the wall clock can jump (NTP, daylight saving).
#
# notify vs notify_all:
#   * Two conditions on one lock (as here, and as in CPython's queue.Queue): a put can only help consumers, so it
#     notifies not_empty, and one item helps at most one consumer, so notify() is enough.
#   * With a SINGLE condition shared by producers and consumers, notify() can wake a thread of the wrong kind (a
#     producer woken by another producer's put). It goes back to sleep, the notification is lost, and with a
#     few threads the whole system can end up asleep: a lost-wake-up deadlock. There, use notify_all() (correct,
#     at the cost of a "thundering herd") or split into two conditions.
#   * close() changes the answer for everyone, so it must notify_all() on both conditions.
#
# Deadlock and liveness checklist:
#   * Hold the lock only for O(1) bookkeeping. Never call user code, do I/O or sleep while holding it.
#   * One lock only, so no lock-ordering cycle is possible. With several locks, always take them in one global
#     order.
#   * `with cond:` releases the lock even when Full/Empty/Closed is raised; manual acquire() needs try/finally.
#   * A thread that is both consumer and producer of the same full queue can block itself forever.
#   * Every blocking call needs a way out: a timeout, or close(). Otherwise a crashed producer leaves consumers
#     hanging and the program never exits. Tests should join() threads with a timeout and assert they finished.
#   * The GIL does not save you: deque.append / popleft are individually atomic in CPython, but "check len, then
#     append" is two steps, and another thread can run in between. Free-threaded Python (3.13t+) makes this even
#     more visible.
#
# close() vs a "poison pill": the classic alternative is for producers to put one sentinel per consumer
#   (e.g. None, or a private object()) at the end. That needs to know the number of consumers, cannot wake blocked
#   producers, and breaks if the sentinel could also be a real item. close() + a Closed exception avoids all three
#   problems (Go channels, Python 3.13's queue.Queue.shutdown() and asyncio.Queue.shutdown() work this way).
#
# How PyTorch's DataLoader relates (num_workers > 0):
#   * Each worker process has its own index queue; the main process sends it batch indices. All workers put
#     finished batches on one shared result queue (a multiprocessing.Queue: a pipe + a feeder thread + pickling).
#   * Backpressure: the main process keeps at most prefetch_factor * num_workers batches in flight, which is the
#     "bounded" part. It bounds memory, the same job `capacity` does here.
#   * The main process calls result_queue.get(timeout=...) in a loop instead of blocking forever, so it can
#     notice a worker that died (a real `timeout=` argument also exists for the user). Results can arrive out of
#     order; the iterator buffers them and yields them in order (unless in_order=False).
#   * Shutdown: it sets a "workers done" event and puts None (a poison pill) on each index queue, then joins the
#     workers with a timeout. With pin_memory=True a thread moves batches from one queue to another.
#   * Robotics analogue: a camera thread feeding a controller. For control you often want a "keep only the newest
#     frame" queue (drop the oldest when full) instead of blocking, because stale data is worse than dropped data.
#
# Follow-ups interviewers ask next:
#   * "Implement it with semaphores": one Semaphore(capacity) counting free slots, one Semaphore(0) counting items,
#     and a Lock for the deque. put: slots.acquire(); append under the lock; items.release(). close is harder.
#   * "Add task_done() / join()" (as in queue.Queue): a count of unfinished tasks and a third condition,
#     all_tasks_done, notified when the count reaches 0.
#   * "A priority queue / a drop-oldest variant": replace the deque with heapq, or popleft() when full.
#   * "Is it fair?": no. A barging thread can overtake a woken waiter. FIFO fairness among waiters needs a ticket
#     per waiter (and costs throughput).
#   * "Single producer, single consumer, no locks?": a ring buffer with separate head and tail indices, each
#     written by one side only (lock-free SPSC queues in real-time robotics and audio). In Python you would still
#     need the GIL's guarantees or proper atomics.
#   * "asyncio version?": asyncio.Queue has the same design (futures instead of conditions) and runs in one thread.
#   Related: pe01 (class design across levels), pe04 (injectable sleep, retries), alg35 (LRU cache).
# <<< HIDE
