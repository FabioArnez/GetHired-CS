import threading
import time

import pytest

from gymlib.loader import load_for

m = load_for(__file__)

H = "http://a.com"


class FakeWeb:
    """A dict-backed web. fetch() sleeps `latency`, counts calls per url and tracks the peak number of concurrent calls."""

    def __init__(self, pages, latency=0.0, bad=(), barrier=None):
        self.pages, self.latency, self.bad, self.barrier = pages, latency, set(bad), barrier
        self.calls = []
        self.lock = threading.Lock()
        self.inflight = self.peak = 0

    def fetch(self, url):
        with self.lock:
            self.calls.append(url)
            self.inflight += 1
            self.peak = max(self.peak, self.inflight)
        try:
            if self.barrier is not None and url in self.barrier_urls:
                self.barrier.wait()
            if self.latency:
                time.sleep(self.latency)
            if url in self.bad:
                raise ConnectionError(f"dead: {url}")
            return list(self.pages[url])
        finally:
            with self.lock:
                self.inflight -= 1

    def once_each(self):
        return len(self.calls) == len(set(self.calls))


def reachable(pages, start):
    """Reference BFS on an already-clean graph (absolute, fragment-free, same-host links only)."""
    seen, todo = {start}, [start]
    while todo:
        for v in pages[todo.pop()]:
            if v not in seen:
                seen.add(v)
                todo.append(v)
    return seen


def messy_web():
    return {
        f"{H}/": ["/a#intro", f"{H}/b", "http://other.com/z", "mailto:me@a.com", "ftp://a.com/file", "javascript:void(0)", "/c"],
        f"{H}/a": ["/", "/b?x=1", f"{H}/a#again", "rel", "../up"],
        f"{H}/b": ["/a", "http://b.com/", "/b"],
        f"{H}/c": ["/d/", "/d"],
        f"{H}/b?x=1": [],
        f"{H}/rel": ["/"],
        f"{H}/up": [],
        f"{H}/d/": [],
        f"{H}/d": ["/c#x"],
    }


MESSY_EXPECTED = {f"{H}/", f"{H}/a", f"{H}/b", f"{H}/c", f"{H}/b?x=1", f"{H}/rel", f"{H}/up", f"{H}/d/", f"{H}/d"}


def crawl_ok(web, start, **kw):
    r = m.crawl(start, web.fetch, **kw)
    assert isinstance(r.visited, set), f"visited must be a set, got {type(r.visited).__name__}"
    return r


def grid_web(n):
    """Complete directed graph on n pages: every page links to every other page and to itself (worst case for races)."""
    urls = [f"{H}/p{i}" for i in range(n)]
    return {u: list(urls) for u in urls}, urls


# ---------------------------------------------------------------- level 1


def test_level1_docstring_example():
    pages = {f"{H}/": ["/x#top", "http://b.com/", "mailto:me@a.com", "/y"], f"{H}/x": ["/", "/y"], f"{H}/y": []}
    web = FakeWeb(pages)
    r = crawl_ok(web, f"{H}/")
    assert r.visited == {f"{H}/", f"{H}/x", f"{H}/y"}, f"got {sorted(r.visited)}"
    assert r.failed == {}


def test_level1_single_page_and_no_links():
    web = FakeWeb({f"{H}/": []})
    r = crawl_ok(web, f"{H}/")
    assert r.visited == {f"{H}/"} and r.failed == {}
    assert web.calls == [f"{H}/"]


def test_level1_messy_web_exact_set():
    web = FakeWeb(messy_web())
    r = crawl_ok(web, f"{H}/")
    assert r.visited == MESSY_EXPECTED, f"missing {sorted(MESSY_EXPECTED - r.visited)}, extra {sorted(r.visited - MESSY_EXPECTED)}"
    assert web.once_each(), f"a page was fetched more than once: {web.calls}"
    assert all(u.startswith(H + "/") for u in web.calls), f"fetched an off-site or non-http url: {web.calls}"


def test_level1_start_fragment_is_dropped():
    web = FakeWeb({f"{H}/p": ["/p#a", "/q"], f"{H}/q": ["/p#b"]})
    r = crawl_ok(web, f"{H}/p#start")
    assert r.visited == {f"{H}/p", f"{H}/q"}
    assert sorted(web.calls) == [f"{H}/p", f"{H}/q"]


def test_level1_relative_links_resolve_against_the_current_page():
    web = FakeWeb({
        f"{H}/docs/": ["guide", "../top", "sub/page"],
        f"{H}/docs/guide": ["intro", "/root"],
        f"{H}/docs/intro": [],
        f"{H}/docs/sub/page": ["sibling"],
        f"{H}/docs/sub/sibling": [],
        f"{H}/top": [],
        f"{H}/root": [],
    })
    r = crawl_ok(web, f"{H}/docs/")
    assert r.visited == {f"{H}/docs/", f"{H}/docs/guide", f"{H}/docs/intro", f"{H}/top", f"{H}/root",
                         f"{H}/docs/sub/page", f"{H}/docs/sub/sibling"}, sorted(r.visited)


def test_level1_only_the_start_host_and_port():
    web = FakeWeb({
        "https://a.com:8080/": ["https://a.com:8080/x", "https://a.com/x", "https://sub.a.com:8080/", "http://a.com:8080/y"],
        "https://a.com:8080/x": [],
        "http://a.com:8080/y": [],
    })
    r = crawl_ok(web, "https://a.com:8080/")
    assert r.visited == {"https://a.com:8080/", "https://a.com:8080/x", "http://a.com:8080/y"}, sorted(r.visited)


def test_level1_bfs_order_with_one_worker():
    pages = {
        f"{H}/": ["/a", "/b", "/c"],
        f"{H}/a": ["/a1", "/a2"],
        f"{H}/b": ["/b1"],
        f"{H}/c": [],
        f"{H}/a1": ["/deep"],
        f"{H}/a2": [],
        f"{H}/b1": [],
        f"{H}/deep": [],
    }
    web = FakeWeb(pages)
    crawl_ok(web, f"{H}/", max_workers=1)
    order = ["/", "/a", "/b", "/c", "/a1", "/a2", "/b1", "/deep"]
    assert web.calls == [H + p for p in order], f"expected breadth-first order {order}, got {[u[len(H):] for u in web.calls]}"


def test_level1_deep_chain_no_recursion_limit():
    n = 3000
    pages = {f"{H}/{i}": [f"/{i + 1}"] for i in range(n)}
    pages[f"{H}/{n}"] = []
    r = crawl_ok(FakeWeb(pages), f"{H}/0")
    assert len(r.visited) == n + 1


# ---------------------------------------------------------------- level 2


@pytest.mark.parametrize("workers", [2, 8])
def test_level2_same_result_as_sequential_and_each_page_once(workers):
    web = FakeWeb(messy_web(), latency=0.002)
    r = crawl_ok(web, f"{H}/", max_workers=workers)
    assert r.visited == MESSY_EXPECTED and r.failed == {}
    assert web.once_each(), f"duplicate fetches with {workers} workers: {web.calls}"


def test_level2_dense_graph_no_duplicate_fetches():
    pages, urls = grid_web(30)
    web = FakeWeb(pages, latency=0.001)
    r = crawl_ok(web, urls[0], max_workers=8)
    assert r.visited == set(urls)
    assert web.once_each(), f"{len(web.calls) - len(set(web.calls))} duplicate fetches (race between 'seen?' and 'mark seen')"


def test_level2_random_graphs_match_reference():
    import random

    rng = random.Random(3)
    for trial in range(6):
        n = rng.randint(5, 40)
        urls = [f"{H}/n{i}" for i in range(n)]
        pages = {u: [rng.choice(urls) for _ in range(rng.randint(0, 3))] for u in urls}
        web = FakeWeb(pages, latency=0.0005)
        r = crawl_ok(web, urls[0], max_workers=4)
        assert r.visited == reachable(pages, urls[0]), f"trial {trial}"
        assert web.once_each()


def test_level2_fetches_overlap_in_time():
    n = 40
    pages = {f"{H}/": [f"/p{i}" for i in range(n)]}
    pages.update({f"{H}/p{i}": [] for i in range(n)})
    web = FakeWeb(pages, latency=0.005)
    t0 = time.perf_counter()
    r = crawl_ok(web, f"{H}/", max_workers=8)
    parallel = time.perf_counter() - t0
    assert len(r.visited) == n + 1
    sequential = (n + 1) * 0.005  # lower bound of a one-at-a-time crawl
    assert parallel < 0.6 * sequential, f"8 workers took {parallel:.3f}s; one-at-a-time needs >= {sequential:.3f}s"
    assert 2 <= web.peak <= 8, f"peak concurrent fetches was {web.peak}; expected between 2 and 8"


def test_level2_never_more_than_max_workers_in_flight():
    n = 30
    pages = {f"{H}/": [f"/p{i}" for i in range(n)]}
    pages.update({f"{H}/p{i}": [] for i in range(n)})
    for workers in (1, 3):
        web = FakeWeb(pages, latency=0.003)
        crawl_ok(web, f"{H}/", max_workers=workers)
        assert web.peak <= workers, f"{web.peak} concurrent fetches with max_workers={workers}"


def test_level2_pages_really_run_at_the_same_time():
    # Both children wait for each other at a barrier: only possible if they are fetched concurrently.
    pages = {f"{H}/": ["/l", "/r"], f"{H}/l": [], f"{H}/r": []}
    web = FakeWeb(pages)
    web.barrier = threading.Barrier(2, timeout=1.0)
    web.barrier_urls = {f"{H}/l", f"{H}/r"}
    r = crawl_ok(web, f"{H}/", max_workers=2)
    assert r.visited == set(pages) and r.failed == {}, "the two children were not fetched concurrently"


def test_level2_terminates_on_chain_and_invalid_workers():
    pages = {f"{H}/{i}": [f"/{i + 1}"] for i in range(20)}
    pages[f"{H}/20"] = []
    done = []
    t = threading.Thread(target=lambda: done.append(crawl_ok(FakeWeb(pages, latency=0.001), f"{H}/0", max_workers=8)), daemon=True)
    t.start()
    t.join(3.0)
    assert done, "crawl did not finish on a chain (stop condition must be: queue empty AND nothing in flight)"
    assert len(done[0].visited) == 21
    with pytest.raises(ValueError):
        m.crawl(f"{H}/0", FakeWeb(pages).fetch, max_workers=0)


# ---------------------------------------------------------------- level 3


@pytest.mark.parametrize("workers", [1, 4])
def test_level3_failures_are_recorded_not_raised(workers):
    pages = {
        f"{H}/": ["/ok", "/dead", "/hub"],
        f"{H}/ok": ["/hub"],
        f"{H}/dead": ["/only_behind_dead"],
        f"{H}/hub": ["/dead", "/leaf"],
        f"{H}/leaf": [],
        f"{H}/only_behind_dead": [],
    }
    web = FakeWeb(pages, latency=0.002, bad={f"{H}/dead"})
    r = crawl_ok(web, f"{H}/", max_workers=workers)
    assert r.visited == {f"{H}/", f"{H}/ok", f"{H}/hub", f"{H}/leaf"}, sorted(r.visited)
    assert set(r.failed) == {f"{H}/dead"}, f"failed = {r.failed}"
    assert isinstance(r.failed[f"{H}/dead"], ConnectionError), "keep the original exception object"
    assert web.once_each(), f"a failed page must not be retried: {web.calls}"


def test_level3_failed_page_is_not_in_visited_and_other_paths_still_work():
    pages = {f"{H}/": ["/a", "/b"], f"{H}/a": ["/b"], f"{H}/b": ["/c"], f"{H}/c": []}
    r = crawl_ok(FakeWeb(pages, bad={f"{H}/a"}), f"{H}/")
    assert r.visited == {f"{H}/", f"{H}/b", f"{H}/c"} and list(r.failed) == [f"{H}/a"]


def test_level3_start_page_fails():
    web = FakeWeb({f"{H}/": ["/x"], f"{H}/x": []}, bad={f"{H}/"})
    r = crawl_ok(web, f"{H}/#frag", max_workers=3)
    assert r.visited == set()
    assert list(r.failed) == [f"{H}/"] and isinstance(r.failed[f"{H}/"], ConnectionError)
    assert web.calls == [f"{H}/"]


def test_level3_non_ioerror_exceptions_are_also_recorded():
    def fetch(url):
        if url.endswith("/boom"):
            raise KeyError("boom")
        return ["/boom"] if url.endswith("/") else []

    r = m.crawl(f"{H}/", fetch)
    assert r.visited == {f"{H}/"} and isinstance(r.failed[f"{H}/boom"], KeyError)


def test_level3_max_pages_sequential_takes_the_first_pages_in_bfs_order():
    pages = {f"{H}/": ["/a", "/b"], f"{H}/a": ["/a1"], f"{H}/b": ["/b1"], f"{H}/a1": [], f"{H}/b1": []}
    web = FakeWeb(pages)
    r = crawl_ok(web, f"{H}/", max_workers=1, max_pages=3)
    assert r.visited == {f"{H}/", f"{H}/a", f"{H}/b"}, sorted(r.visited)
    assert web.calls == [f"{H}/", f"{H}/a", f"{H}/b"]


def test_level3_max_pages_edge_values():
    pages = {f"{H}/": ["/a"], f"{H}/a": []}
    web = FakeWeb(pages)
    r = crawl_ok(web, f"{H}/", max_pages=0, max_workers=2)
    assert r.visited == set() and r.failed == {} and web.calls == [], "max_pages=0 must fetch nothing"
    web = FakeWeb(pages)
    assert crawl_ok(web, f"{H}/", max_pages=1).visited == {f"{H}/"}
    assert crawl_ok(FakeWeb(pages), f"{H}/", max_pages=100).visited == {f"{H}/", f"{H}/a"}


@pytest.mark.parametrize("workers", [1, 4, 8])
def test_level3_budget_is_exact_under_concurrency(workers):
    pages, urls = grid_web(40)
    web = FakeWeb(pages, latency=0.002)
    r = crawl_ok(web, urls[0], max_workers=workers, max_pages=10)
    assert len(web.calls) == 10, f"{len(web.calls)} fetch calls with max_pages=10 on a 40-page web"
    assert len(r.visited) == 10 and r.visited <= set(urls) and web.once_each()


def test_level3_failures_count_against_the_budget():
    pages = {f"{H}/": [f"/p{i}" for i in range(10)]}
    pages.update({f"{H}/p{i}": [] for i in range(10)})
    bad = {f"{H}/p{i}" for i in range(10)}
    web = FakeWeb(pages, bad=bad)
    r = crawl_ok(web, f"{H}/", max_workers=1, max_pages=4)
    assert len(web.calls) == 4, f"expected 4 fetches (1 ok + 3 failed), got {len(web.calls)}"
    assert r.visited == {f"{H}/"} and len(r.failed) == 3


def test_level3_everything_together():
    web = FakeWeb(messy_web(), latency=0.002, bad={f"{H}/c"})
    r = crawl_ok(web, f"{H}/", max_workers=4)
    assert r.visited == MESSY_EXPECTED - {f"{H}/c", f"{H}/d/", f"{H}/d"}, sorted(r.visited)
    assert set(r.failed) == {f"{H}/c"}


def test_level1_host_comparison_ignores_case_and_url_is_kept_as_found():
    web = FakeWeb({f"{H}/": ["http://A.COM/z"], "http://A.COM/z": []})
    r = crawl_ok(web, f"{H}/")
    assert r.visited == {f"{H}/", "http://A.COM/z"}, sorted(r.visited)
