"""Training objectives: next-token loss, reward model, DPO. Tested."""

import math
from itertools import pairwise

import numpy as np


# region: ntl
def next_token_loss(logits: np.ndarray, targets: np.ndarray,
                    mask: np.ndarray | None = None) -> float:
    """logits (T, V); targets (T,) = input shifted by one."""
    z = logits - logits.max(axis=1, keepdims=True)
    logp = z - np.log(np.exp(z).sum(axis=1, keepdims=True))
    nll = -logp[np.arange(len(targets)), targets]
    if mask is not None:          # SFT: score answer tokens only
        return float((nll * mask).sum() / mask.sum())
    return float(nll.mean())


# One training example per position, all in one forward pass:
text = ["The", "cat", "sat", "on", "the", "mat"]
pairs = list(pairwise(text))       # (context end, target)
# endregion


# region: ppl
def perplexity(loss: float) -> float:
    return math.exp(loss)   # choices per step


V = 100_000
loss = math.log(V)          # uniform guess
print(f"{loss=:.2f} ppl={perplexity(loss):,.0f}")
# endregion


# region: reward
def sigmoid(x: float) -> float:
    return 1 / (1 + math.exp(-x))


def reward_model_loss(r_chosen: float, r_rejected: float) -> float:
    """Bradley-Terry: score the preferred answer higher."""
    return -math.log(sigmoid(r_chosen - r_rejected))
# endregion


# region: dpo
def dpo_loss(logp_w, logp_l, ref_w, ref_l, beta=0.1):
    """w=chosen, l=rejected; policy vs frozen ref."""
    margin = beta * ((logp_w - ref_w) - (logp_l - ref_l))
    return -math.log(sigmoid(margin))
# endregion


def _tests() -> None:
    T, Vs = 4, 6
    rng = np.random.default_rng(0)
    targets = np.array([1, 2, 3, 4])
    uniform = np.zeros((T, Vs))
    assert abs(next_token_loss(uniform, targets) - math.log(Vs)) < 1e-9
    perfect = np.full((T, Vs), -50.0)
    perfect[np.arange(T), targets] = 50
    assert next_token_loss(perfect, targets) < 1e-6
    mixed = rng.normal(size=(T, Vs))
    mask = np.array([0, 0, 1, 1])
    assert next_token_loss(mixed, targets, mask) != next_token_loss(mixed, targets)
    assert pairs[0] == ("The", "cat") and len(pairs) == 5
    assert abs(reward_model_loss(0, 0) - math.log(2)) < 1e-9
    assert reward_model_loss(3, 0) < reward_model_loss(0, 3)
    assert dpo_loss(-10, -10, -10, -10) == math.log(2)
    assert dpo_loss(-8, -12, -10, -10) < math.log(2)   # moved the right way


if __name__ == "__main__":
    _tests()
    print("c09 ok")
