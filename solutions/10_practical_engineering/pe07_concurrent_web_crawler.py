"""pe07 · A Concurrent Web Crawler  (medium · 35 min)

Skills: BFS with a visited set, ThreadPoolExecutor, thread-safe bookkeeping, error handling    Similar: LeetCode 1242
Why it matters: a web crawler that is first sequential and then made concurrent is reported as a live-coding task in
Anthropic loops (prep-site report), and practical-engineering rounds at Google DeepMind and CodeSignal-style
assessments (Mistral) grade the same things: clean API, edge cases, and whether shared state is safe. The same
skeleton is a data-collection or dataset-download pipeline. This exact task is illustrative, not a confirmed question.

Problem
-------
Implement `crawl(start_url, fetch, max_workers=1, max_pages=None) -> CrawlResult`.

`fetch(url) -> list[str]` is injected (a real one would do an HTTP GET; tests use a fake web that sleeps ~5 ms) and
returns the links found on that page. It may raise any `Exception` (a dead page). `CrawlResult` is given below and
has two attributes: `visited` (a `set[str]` of pages fetched successfully) and `failed` (a `dict[str, Exception]`
mapping each page whose fetch raised to that exception).
The spec grows in three levels (tests test_level<N>_...); run one level with:  pytest <test file> -k level1

Level 1 - sequential crawl (max_workers=1)
    * Start from `start_url` and follow links breadth-first: a FIFO queue, links taken in the order fetch returned
      them. With max_workers=1 the pages are therefore fetched in exactly that order.
    * Same site only: follow a link only if its scheme is http or https and its host part (`netloc`, compared
      case-insensitively) equals that of the start URL. Drop everything else: other hosts, `mailto:...`, etc.
    * A link may be relative (`/about`, `../x`): resolve it against the URL of the page it was found on.
    * Drop the fragment: `http://a.com/x#top` and `http://a.com/x` are the same page. Do not otherwise rewrite URLs
      (`/x` and `/x/` are different pages; the query string is part of the URL).
    * Fetch every URL at most once, even with cycles and links back to the start. `start_url` itself is fetched first
      (also with its fragment dropped).
    * Return `CrawlResult(visited=..., failed=...)`; in Level 1 nothing fails.

Level 2 - concurrent (max_workers > 1)
    * Use up to `max_workers` threads (`concurrent.futures.ThreadPoolExecutor`; raise ValueError if max_workers < 1).
      Fetches must overlap in time, but never more than max_workers at once.
    * The result must be identical to the sequential one: each reachable page fetched exactly once, no lost pages.
    * The crawl ends when there is no page left to fetch and none in flight, and does not hang or busy-wait.

Level 3 - failures and a budget
    * If fetch(url) raises an `Exception`, do not crash and do not retry: record it in `failed[url]`, leave the url
      out of `visited`, and simply get no links from that page. If the start page fails, the result is
      `visited == set()` and `failed == {start: error}`.
    * `max_pages` (None = unlimited, else an int >= 0) is the largest number of fetch calls in total, successful or
      not. Never start more, even when several workers are busy at once. With max_workers=1 the crawl stops after the
      first `max_pages` pages in BFS order; with more workers which pages made it in is up to timing.

Examples
--------
    web = {"http://a.com/": ["/x#top", "http://b.com/", "mailto:me@a.com", "/y"],
           "http://a.com/x": ["/", "/y"],
           "http://a.com/y": []}
    r = crawl("http://a.com/", lambda u: web[u])
    r.visited  ->  {"http://a.com/", "http://a.com/x", "http://a.com/y"}     # b.com and mailto dropped, no fragment
    r.failed   ->  {}

    # if fetch("http://a.com/y") raised TimeoutError("slow"):
    #     r.visited -> {"http://a.com/", "http://a.com/x"};  r.failed -> {"http://a.com/y": TimeoutError("slow")}

Constraints
-----------
Up to a few thousand pages; fetch is slow (I/O bound) and thread-safe; the pages form an arbitrary directed graph.
Use only the standard library (urllib.parse, collections, concurrent.futures, threading).

Aim for
-------
O(pages + links) work outside fetch, and wall time about (pages / max_workers) x fetch latency. Say out loud who owns
the visited set: only one thread should ever mutate it (or guard it with a Lock). Say what you would add for a real
crawler: politeness, robots.txt, timeouts and retries.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable
from urllib.parse import urldefrag, urljoin, urlsplit

# >>> HIDE
from collections import deque
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait

HINTS = [
    "Level 1 first: a deque of URLs to visit and a set of URLs already scheduled. urljoin(page, link) resolves relative links, "
    "urldefrag(url)[0] drops the fragment, urlsplit(url).netloc is the host.",
    "Add a URL to the 'seen' set when you SCHEDULE it, not when its fetch finishes: otherwise two workers can both fetch the same page.",
    "Level 2: keep all bookkeeping (seen, visited, failed, the queue) in the calling thread. Submit fetch to executor.submit(fetch, url) and "
    "loop on concurrent.futures.wait(pending, return_when=FIRST_COMPLETED); each finished future's links get processed by the main thread. "
    "No Lock is needed because workers only run fetch.",
    "Level 3: future.result() re-raises the fetch exception, so wrap it in try/except Exception. For max_pages count URLs you SUBMIT "
    "(at most max_pages), and stop submitting once the count is reached. The loop ends when nothing is pending.",
]
# <<< HIDE


@dataclass
class CrawlResult:
    visited: set[str] = field(default_factory=set)  # pages fetched successfully
    failed: dict[str, Exception] = field(default_factory=dict)  # page -> the exception its fetch raised


def crawl(
    start_url: str,
    fetch: Callable[[str], list[str]],
    max_workers: int = 1,
    max_pages: int | None = None,
) -> CrawlResult:
    # >>> SOLUTION
    if max_workers < 1:
        raise ValueError("max_workers must be >= 1")
    start = urldefrag(start_url)[0]
    host = urlsplit(start).netloc.lower()
    result = CrawlResult()
    seen = {start}  # everything ever SCHEDULED: this is what guarantees "at most once"
    frontier: deque[str] = deque()
    if max_pages is None or max_pages > 0:
        frontier.append(start)
    scheduled = 0  # fetches started so far, checked against max_pages
    pending: dict[Future, str] = {}  # in-flight fetches: future -> url

    # Only THIS thread touches seen/frontier/result. Workers just run fetch(url) and hand back a list,
    # so no lock is needed and there is no check-then-act race.
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        while frontier or pending:
            # keep the pool full, respecting the page budget
            while frontier and len(pending) < max_workers and (max_pages is None or scheduled < max_pages):
                url = frontier.popleft()
                pending[pool.submit(fetch, url)] = url
                scheduled += 1
            if not pending:  # budget exhausted with nothing running
                break
            done, _ = wait(pending, return_when=FIRST_COMPLETED)
            # with max_workers=1 there is exactly one future in flight, so BFS order is preserved
            for fut in done:
                url = pending.pop(fut)
                try:
                    links = fut.result()
                except Exception as exc:  # a dead page must not kill the crawl
                    result.failed[url] = exc
                    continue
                result.visited.add(url)
                for link in links:
                    nxt = urldefrag(urljoin(url, link))[0]
                    parts = urlsplit(nxt)
                    if parts.scheme not in ("http", "https") or parts.netloc.lower() != host:
                        continue
                    if nxt not in seen:
                        seen.add(nxt)
                        frontier.append(nxt)
    return result
    # === STUB
    # # Level 1: BFS with a deque and a `seen` set.
    # # Level 2: submit fetch calls to a ThreadPoolExecutor; process finished ones in this thread.
    # # Level 3: try/except around the result; stop at max_pages.
    # raise NotImplementedError
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(P + L) bookkeeping for P pages and L links; wall time ~ ceil(P / workers) x latency when the graph is wide
#   enough (a chain is inherently sequential: you only learn the next URL after fetching the current one).
# Design choice: one coordinator thread owns all state, workers only call fetch. That is "thread-safe by confinement" and
#   is easier to get right than a shared set + Lock. The alternative (workers pull from a queue.Queue and take a Lock
#   around `if url in seen: ...; seen.add(url)`) works too, but the check and the add MUST be one atomic step; two
#   separate `in` / `add` operations each being thread-safe is not enough (check-then-act race).
# Common bugs: marking a URL as seen only after its fetch finishes (duplicate fetches); forgetting to strip the fragment
#   (`/x` and `/x#a` fetched twice); resolving relative links against the start URL instead of the current page;
#   comparing `netloc` case-sensitively; letting one exception escape a worker and lose the crawl; overshooting max_pages
#   because several workers check the budget at once; terminating when the queue is empty while fetches are still in flight
#   (their links are not known yet) - the stop condition is "queue empty AND nothing pending".
# Follow-ups interviewers ask:
#   * Why do threads help despite the GIL?  fetch spends its time waiting on the network/disk; the GIL is released while a
#     thread blocks in I/O (and in time.sleep), so waits overlap. CPU-bound parsing would not speed up: use processes.
#   * asyncio instead?  Same structure with `async def fetch`, `asyncio.Semaphore(n)` for the concurrency limit and
#     `asyncio.gather` / TaskGroup. It scales to thousands of connections because a task is far cheaper than a thread, and
#     no locks are needed as the event loop switches only at `await`. The cost: every library on the path must be async.
#   * Politeness?  Respect robots.txt, a per-host rate limit / delay (a token bucket),
#     a descriptive User-Agent, and low per-host concurrency; max_workers is a global cap, not a per-host one.
#   * Real-world hardening?  Timeouts on every fetch, bounded retries with backoff for transient errors (see pe04), URL
#     normalisation (trailing slashes, default ports, query order), a depth limit and a page limit against crawler traps,
#     content-type checks, and a persistent frontier to resume.
#   * Memory for billions of URLs?  A Bloom filter or sharded on-disk set for `seen` (false positives just skip a page).
# <<< HIDE
