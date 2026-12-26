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
    # Level 1: BFS with a deque and a `seen` set.
    # Level 2: submit fetch calls to a ThreadPoolExecutor; process finished ones in this thread.
    # Level 3: try/except around the result; stop at max_pages.
    raise NotImplementedError
