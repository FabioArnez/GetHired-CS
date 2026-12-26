import torch

from gymlib.loader import load_for

m = load_for(__file__)


def scores_for(best, vocab, seed=0):
    """Random scores whose largest value stands where `best` says."""
    best = torch.tensor(best)
    scores = torch.rand(*best.shape, vocab, generator=torch.Generator().manual_seed(seed))
    return scores.scatter(-1, best[..., None], 2.0)


def reference(scores, draft):
    kept, following = [], []
    for row, proposals in zip(scores.tolist(), draft.tolist()):
        choice = [place.index(max(place)) for place in row]
        n = 0
        while n < len(proposals) and proposals[n] == choice[n]:
            n += 1
        kept.append(n)
        following.append(choice[n])
    return kept, following


def check(scores, draft):
    draft = torch.as_tensor(draft)
    before = scores.clone(), draft.clone()
    got = m.check_draft(scores, draft)
    label = f"best tokens {scores.argmax(dim=-1).tolist()}, draft {draft.tolist()}"
    assert isinstance(got, tuple) and len(got) == 2, f"{label}: expected two tensors (kept, next token), got {type(got).__name__}"
    for name, g, w in zip(("kept", "the next token"), got, reference(scores, draft)):
        assert isinstance(g, torch.Tensor), f"{label}: {name} is a {type(g).__name__}, expected a tensor"
        assert tuple(g.shape) == (len(draft),), f"{label}: {name} has shape {tuple(g.shape)}, expected {(len(draft),)}"
        assert g.dtype == torch.int64, f"{label}: {name} has dtype {g.dtype}, expected torch.int64"
        assert g.tolist() == w, f"{label}: {name} is {g.tolist()}, expected {w}"
    assert torch.equal(scores, before[0]) and torch.equal(draft, before[1]), f"{label}: an input was changed"
    return got


def test_examples():
    best = [[7, 2, 5, 9]] * 3
    kept, following = check(scores_for(best, 11), [[7, 2, 5], [7, 4, 5], [1, 2, 5]])
    assert kept.tolist() == [3, 1, 0] and following.tolist() == [9, 2, 7], f"the examples gave {kept.tolist()} and {following.tolist()}"


def test_agreement_after_a_miss_does_not_count():
    check(scores_for([[1, 2, 3, 4, 5]], 6), [[0, 2, 3, 4]])
    check(scores_for([[1, 2, 3, 4, 5], [5, 4, 3, 2, 1]], 6), [[1, 0, 3, 0], [5, 4, 0, 2]])


def test_drafts_of_one_token():
    check(scores_for([[3, 1], [2, 0], [0, 4]], 5), [[3], [1], [0]])


def test_random():
    g = torch.Generator().manual_seed(1)
    for _ in range(100):
        batch, k = int(torch.randint(1, 5, (), generator=g)), int(torch.randint(1, 7, (), generator=g))
        scores = torch.rand(batch, k + 1, 9, generator=g)
        draft = scores.argmax(dim=-1)[:, :-1].clone()
        wrong = torch.rand(batch, k, generator=g) < 0.2
        draft[wrong] = (draft[wrong] + 1) % 9
        check(scores, draft)


def test_same_text_as_the_large_model_alone():
    # models that look at the last token only: a table of scores, one row per token
    g = torch.Generator().manual_seed(2)
    vocab, k = 8, 3
    for _ in range(20):
        large = torch.rand(vocab, vocab, generator=g)
        small = large + 0.4 * torch.rand(vocab, vocab, generator=g)  # often, but not always, the same choice
        alone, text = [0], [0]
        while len(alone) < 16:
            alone.append(int(large[alone[-1]].argmax()))
        while len(text) < 12:
            draft = [int(small[text[-1]].argmax())]
            while len(draft) < k:
                draft.append(int(small[draft[-1]].argmax()))
            read = torch.tensor([text[-1], *draft])
            kept, following = m.check_draft(large[read][None], torch.tensor([draft]))
            text += draft[: int(kept[0])] + [int(following[0])]
        assert text == alone[: len(text)], f"with drafts the text is {text}, the large model alone writes {alone[: len(text)]}"
