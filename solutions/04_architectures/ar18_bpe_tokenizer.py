"""ar18 · Byte-Pair Encoding Tokenizer  (medium · 35 min)

Skills: counting with dicts, careful list rewriting, UTF-8 bytes vs characters    Similar: minbpe, GPT-2 tokenizer
Why it matters: every LLM starts with a tokenizer, and many of its quirks (arithmetic, spelling, cost of
non-English text, glitch tokens) come from BPE. Writing a byte-level BPE from scratch is a common live
exercise because it is short, stateful and easy to get subtly wrong (overlaps, merge order, ties).

Problem
-------
Byte-level BPE, pure Python (no torch needed). Text is first converted to its UTF-8 bytes, so the base
vocabulary is the 256 byte values 0..255; merged tokens get ids 256, 257, ... in the order learned.

1. `get_pair_counts(ids) -> dict[(int, int), int]`: how often each adjacent pair occurs, counted at
   every position (overlaps count: [1, 1, 1] has the pair (1, 1) twice).

2. `merge(ids, pair, new_id) -> list[int]`: scan left to right and replace every occurrence of `pair`
   by `new_id`; after a replacement, continue after the pair (non-overlapping: [1, 1, 1] with pair
   (1, 1) becomes [new_id, 1]). Return a new list; do not modify `ids`.

3. `BPETokenizer` (its __init__ is given: `self.merges = {}` and `self.vocab` = the 256 single bytes).
   * `train(text, vocab_size)`: require vocab_size >= 256 (ValueError otherwise). Start from
     list(text.encode("utf-8")) and repeat until the vocabulary has vocab_size entries:
       - count the adjacent pairs of the current sequence;
       - take the most frequent pair; TIES go to the pair whose first occurrence in the current sequence
         is leftmost;
       - if that pair occurs fewer than 2 times (or there are no pairs), stop early;
       - give it the next id, merge it everywhere, record `self.merges[pair] = new_id` (the dict keeps
         the learned order) and `self.vocab[new_id] = vocab[a] + vocab[b]` (the bytes it stands for).
     Training starts from scratch each time it is called.
   * `encode(text) -> list[int]`: start from the UTF-8 bytes and apply the learned merges in the order
     they were learned: repeatedly find, among the adjacent pairs present, the one that was learned
     EARLIEST, and merge it; stop when no present pair is in `self.merges`.
   * `decode(ids) -> str`: concatenate the bytes of the ids and decode as UTF-8 with errors="replace"
     (an arbitrary id sequence may cut a multi-byte character; that must not raise).

Examples
--------
    get_pair_counts([1, 2, 3, 1, 2])        -> {(1, 2): 2, (2, 3): 1, (3, 1): 1}
    merge([1, 2, 3, 1, 2], (1, 2), 99)      -> [99, 3, 99]

    tok = BPETokenizer(); tok.train("aaabdaaabac", vocab_size=300)     # a=97, b=98, c=99, d=100
      step 1: (97, 97) occurs 4 times                    -> 256 ("aa");  [256, 97, 98, 100, 256, 97, 98, 97, 99]
      step 2: (256, 97) and (97, 98) both occur twice; (256, 97) appears first -> 257 ("aaa")
      step 3: (257, 98) occurs twice                     -> 258 ("aaab"); [258, 100, 258, 97, 99]
      step 4: every pair occurs once -> stop.  tok.merges == {(97, 97): 256, (256, 97): 257, (257, 98): 258}
    tok.encode("aaabdaaabac")  -> [258, 100, 258, 97, 99]
    tok.encode("aaaab")        -> [256, 256, 98]      (merge 256 first, everywhere; then nothing applies)
    tok.decode([258, 99])      -> "aaabc"

Aim for
-------
Correctness first: training O(num_merges * n) with a full recount per merge is fine here. Be ready to
say how production tokenizers make training and encoding fast (see the Notes).
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "get_pair_counts: for pair in zip(ids, ids[1:]): counts[pair] = counts.get(pair, 0) + 1. merge: a while "
    "loop with an index i; if ids[i], ids[i+1] match the pair, append new_id and jump i += 2, else append "
    "ids[i] and i += 1.",
    "Ties for free: a dict remembers insertion order, and max(counts, key=counts.get) returns the FIRST "
    "maximal key, i.e. the pair whose first occurrence is leftmost.",
    "train: for new_id in range(256, vocab_size): counts = ...; if not counts: break; pair = max(...); "
    "if counts[pair] < 2: break; ids = merge(ids, pair, new_id); record merges and vocab.",
    "encode: while len(ids) >= 2: pair = min(counts, key=lambda p: self.merges.get(p, float('inf'))); "
    "if pair not in self.merges: break; ids = merge(ids, pair, self.merges[pair]).",
]
# <<< HIDE


def get_pair_counts(ids: list[int]) -> dict[tuple[int, int], int]:
    # >>> SOLUTION
    counts: dict[tuple[int, int], int] = {}
    for pair in zip(ids, ids[1:]):  # every adjacent position, overlaps included
        counts[pair] = counts.get(pair, 0) + 1
    return counts  # insertion order = order of first occurrence
    # <<< SOLUTION


def merge(ids: list[int], pair: tuple[int, int], new_id: int) -> list[int]:
    # >>> SOLUTION
    out: list[int] = []
    i = 0
    while i < len(ids):
        if i + 1 < len(ids) and ids[i] == pair[0] and ids[i + 1] == pair[1]:
            out.append(new_id)
            i += 2  # skip both: occurrences never overlap
        else:
            out.append(ids[i])
            i += 1
    return out
    # <<< SOLUTION


class BPETokenizer:
    def __init__(self) -> None:
        self.merges: dict[tuple[int, int], int] = {}  # (a, b) -> new id, in the order learned
        self.vocab: dict[int, bytes] = {i: bytes([i]) for i in range(256)}  # id -> the bytes it stands for

    def train(self, text: str, vocab_size: int) -> None:
        # >>> SOLUTION
        if vocab_size < 256:
            raise ValueError("vocab_size must be at least 256 (the byte alphabet)")
        self.merges = {}
        self.vocab = {i: bytes([i]) for i in range(256)}
        ids = list(text.encode("utf-8"))
        for new_id in range(256, vocab_size):
            counts = get_pair_counts(ids)
            if not counts:
                break
            pair = max(counts, key=counts.get)  # first maximal key = leftmost first occurrence
            if counts[pair] < 2:
                break  # merging a pair seen once only memorizes the text
            ids = merge(ids, pair, new_id)
            self.merges[pair] = new_id
            self.vocab[new_id] = self.vocab[pair[0]] + self.vocab[pair[1]]
        # <<< SOLUTION

    def encode(self, text: str) -> list[int]:
        # >>> SOLUTION
        ids = list(text.encode("utf-8"))
        while len(ids) >= 2:
            counts = get_pair_counts(ids)
            # the present pair with the lowest merge id (learned earliest); unknown pairs rank last
            pair = min(counts, key=lambda p: self.merges.get(p, float("inf")))
            if pair not in self.merges:
                break
            ids = merge(ids, pair, self.merges[pair])
        return ids
        # <<< SOLUTION

    def decode(self, ids: list[int]) -> str:
        # >>> SOLUTION
        return b"".join(self.vocab[i] for i in ids).decode("utf-8", errors="replace")
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Why encode must follow the learned order: merges build on each other (257 = (256, 97) only exists
#   once 256 exists). Applying the earliest-learned applicable merge first reproduces exactly how the
#   training text was segmented. Greedy longest-match (WordPiece-style) gives different tokens:
#   "aaaab" would become [257, 97, 98] instead of [256, 256, 98].
# * Complexity: training as written is O(M * n) for M merges on n bytes (full recount per merge);
#   encode is O(n^2) in the worst case. Production BPE (HF tokenizers, sentencepiece, tiktoken) keeps pair
#   counts incrementally (only pairs next to a merge change) with a priority queue, trains on a
#   word-frequency table instead of raw text, and caches the encoding of each pre-token.
# * Pre-tokenization: GPT-2/GPT-4 first split text with a regex (letters, numbers, punctuation,
#   whitespace runs; GPT-4 splits digits into chunks of at most 3) and run BPE inside each chunk only.
#   Otherwise merges cross word boundaries and you get tokens like "dog." and "dog!" as separate
#   words, wasting vocabulary.
# * Special tokens (<|endoftext|>, chat-role markers): reserved ids handled OUTSIDE BPE. Split the text on
#   the special strings first, map them to their ids, and BPE the rest. They must never be produced by
#   merges, and user-provided text containing "<|endoftext|>" should not silently become the control token
#   (tiktoken's allowed_special / disallowed_special).
# * Why byte level: the 256 bytes cover every possible string, so there is no <unk> token and nothing is
#   ever out of vocabulary. The price: scripts outside ASCII take 2-4 bytes per character, so the same
#   sentence costs more tokens in Hindi or Thai than in English unless the corpus has enough of them.
# * Pitfalls: counting pairs without overlaps (or merging WITH overlaps); modifying the list while
#   iterating; decoding each token separately (a multi-byte character can span tokens: concatenate the
#   bytes first, then decode); forgetting errors="replace"; applying merges by frequency at encode time.
# * Follow-ups an interviewer may ask:
#   - BPE vs unigram LM (sentencepiece)? Unigram starts from a large vocabulary and prunes tokens that
#     least reduce the corpus likelihood; it can sample segmentations (subword regularization).
#   - Why do LLMs struggle with spelling or counting letters? They see token ids, not characters.
#   - Glitch tokens (" SolidGoldMagikarp")? Tokens frequent in the tokenizer corpus but nearly absent from
#     the model's training data, so their embeddings are barely trained.
#   - Tokenizer-free models? Byte-level models (ByT5, MegaByte, Meta's Byte Latent Transformer) group
#     bytes into dynamic patches instead of a fixed vocabulary.
# * Related: ar10 (decoding: sampling over this vocabulary), ar05 (tiny GPT).
# <<< HIDE
