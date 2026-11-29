"""Sampling from logits. Tested: python c08_sampling.py"""

import numpy as np


# region: temperature
def probs_at(logits, T: float):
    z = logits / T
    e = np.exp(z - z.max())   # stable
    return e / e.sum()


# " Python", " Java", " R", " C"
logits = np.array([2.0, 1.0, 0.5, -1.0])
for T in (0.2, 1.0, 2.0):
    p = np.round(probs_at(logits, T), 3)
    print(f"T={T:<4}", p)
# endregion


# region: sample
def sample(logits: np.ndarray, temperature: float = 1.0,
           top_k: int | None = None, top_p: float | None = None,
           min_p: float | None = None,
           rng: np.random.Generator | None = None) -> int:
    rng = rng or np.random.default_rng()
    if temperature <= 0:
        return int(np.argmax(logits))        # greedy
    p = probs_at(logits, temperature)
    order = np.argsort(p)[::-1]              # most likely first
    keep = np.ones(len(p), dtype=bool)
    if top_k is not None:
        keep[top_k:] = False
    if top_p is not None:
        before = np.cumsum(p[order]) - p[order]
        keep &= before < top_p               # keep the token crossing p
    if min_p is not None:
        keep &= p[order] >= min_p * p[order[0]]
    kept = order[keep]
    q = p[kept] / p[kept].sum()              # renormalise
    return int(rng.choice(kept, p=q))
# endregion


# region: penalties
def apply_penalties(logits, generated,
                    presence=0.0, frequency=0.0):
    out = logits.copy()
    counts = np.bincount(generated,
                         minlength=len(logits))
    out -= presence * (counts > 0)  # once
    out -= frequency * counts       # per repeat
    return out
# endregion


def _tests() -> None:
    p_cold, p_hot = probs_at(logits, 0.2), probs_at(logits, 2.0)
    assert p_cold[0] > 0.99 and p_hot[0] < 0.6
    assert list(np.argsort(p_cold)) == list(np.argsort(p_hot))  # rank kept
    rng = np.random.default_rng(0)
    assert sample(logits, 0) == 0
    draws = {sample(logits, 1.0, top_k=2, rng=rng) for _ in range(300)}
    assert draws == {0, 1}
    p1 = probs_at(logits, 1.0)               # [.61 .22 .14 .03]
    draws = {sample(logits, 1.0, top_p=0.8, rng=rng) for _ in range(300)}
    assert draws == {0, 1}, (draws, p1)
    draws = {sample(logits, 1.0, min_p=0.2, rng=rng) for _ in range(300)}
    assert draws == {0, 1, 2}
    pen = apply_penalties(logits, [0, 0, 1], presence=0.5, frequency=0.25)
    assert np.allclose(pen, [2.0 - 0.5 - 0.5, 1.0 - 0.5 - 0.25, 0.5, -1.0])


if __name__ == "__main__":
    _tests()
    print("c08 ok")
