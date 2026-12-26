# Practical engineering

Some coding rounds are not puzzles but small engineering tasks: design a class with a clean API, handle the edge
cases, and extend it when the interviewer adds a requirement. Google DeepMind research-engineer candidates report
tasks such as "implement a basic file system interface" and "syncing to a mock database" (Glassdoor), and
CodeSignal-style assessments (used by Mistral) grow a spec through levels. The exercises here are built the same way:
the tests are grouped by level, so pass Level 1 first, then extend.

How to approach them:
1. Restate the API and ask about the edge cases (missing keys, empty paths, duplicate calls) before coding.
2. Choose the data structures out loud (dict of dicts, trie, heap, lock), then write the happy path.
3. Handle the errors explicitly, with the exception types the spec names.
4. Write two or three quick checks of your own and run them, as you would in the interview.
5. Close with complexity per operation and how you would extend it (persistence, concurrency, scale).

| Id | Exercise |
|---|---|
| pe01 | Key-Value Store with TTL and Transactions |
| pe02 | An In-Memory File System |
| pe03 | From Stack Samples to a Trace |
| pe04 | Syncing to a Flaky Remote Database |
| pe05 | A Thread-Safe Bounded Queue |
| pe06 | Find Duplicate Files |
| pe07 | A Concurrent Web Crawler |
| pe08 | Rate Limiters: Token Bucket and Sliding Window |
| pe09 | A Task Scheduler with Dependencies |
| pe10 | Streaming Statistics: Welford, Reservoir Sampling, Running Median |
| pe11 | A Small JSON Parser |

Toolbox: `dataclasses`, `collections` (`defaultdict`, `OrderedDict`, `deque`), `heapq`, `bisect`, `pathlib`,
`hashlib`, `threading.Lock` / `Condition`, `concurrent.futures`.
