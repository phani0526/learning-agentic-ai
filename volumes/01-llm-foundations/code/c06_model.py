"""Embeddings, positional encoding, attention. Tested: python c06_model.py"""

import numpy as np


# region: cosine
def cosine(a: np.ndarray, b: np.ndarray) -> float:
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


def top_k(query: np.ndarray, docs: np.ndarray, k: int = 3) -> np.ndarray:
    """Brute-force nearest neighbours: O(N*d). Vector DBs use ANN."""
    d = docs / np.linalg.norm(docs, axis=1, keepdims=True)
    q = query / np.linalg.norm(query)
    return np.argsort(d @ q)[::-1][:k]       # best first
# endregion


# region: lookup
vocab, d_model = 50_000, 8
rng = np.random.default_rng(0)
E = rng.normal(size=(vocab, d_model))
# "The best language" in cl100k:
ids = np.array([791, 1888, 4221])
X = E[ids]          # (3, 8): row lookup
# endregion


# region: sinusoid
def sinusoidal_pe(n_pos: int, d: int) -> np.ndarray:
    pos = np.arange(n_pos)[:, None]
    i = np.arange(0, d, 2)[None, :]
    angle = pos / 10_000 ** (i / d)
    pe = np.zeros((n_pos, d))
    pe[:, 0::2], pe[:, 1::2] = np.sin(angle), np.cos(angle)
    return pe                                # added to embeddings
# endregion


# region: rope
def rope(x: np.ndarray, pos: int) -> np.ndarray:
    """Rotate dim pairs by an angle prop. to pos."""
    d = x.shape[-1]
    theta = pos / 10_000 ** (np.arange(0, d, 2) / d)
    c, s = np.cos(theta), np.sin(theta)
    x1, x2 = x[0::2], x[1::2]
    out = np.empty_like(x)
    out[0::2] = x1 * c - x2 * s
    out[1::2] = x1 * s + x2 * c
    return out
# endregion


# region: attention
def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    x = x - x.max(axis=axis, keepdims=True)  # stability: no overflow
    e = np.exp(x)
    return e / e.sum(axis=axis, keepdims=True)


def causal_attention(X, Wq, Wk, Wv):
    """X: (n, d). Time O(n^2 d), memory O(n^2)."""
    Q, K, V = X @ Wq, X @ Wk, X @ Wv
    scores = Q @ K.T / np.sqrt(K.shape[-1])  # (n, n) relevance
    n = len(X)
    future = np.triu(np.ones((n, n), dtype=bool), k=1)
    scores[future] = -np.inf                 # hide the future
    W = softmax(scores)                      # each row sums to 1
    return W @ V, W
# endregion


# region: multihead
def multi_head(X, Wq, Wk, Wv, Wo, h: int):
    n, d = X.shape
    dh = d // h

    def split(M):                            # (n, d) -> (h, n, dh)
        return M.reshape(n, h, dh).transpose(1, 0, 2)

    Q, K, V = split(X @ Wq), split(X @ Wk), split(X @ Wv)
    s = Q @ K.transpose(0, 2, 1) / np.sqrt(dh)        # (h, n, n)
    s = np.where(np.triu(np.ones((n, n)), 1) == 1, -np.inf, s)
    out = softmax(s) @ V                               # (h, n, dh)
    return out.transpose(1, 0, 2).reshape(n, d) @ Wo  # concat + mix
# endregion


def _tests() -> None:
    rng = np.random.default_rng(1)
    a = np.array([1.0, 0.0]); b = np.array([1.0, 1.0])
    assert abs(cosine(a, b) - 1 / np.sqrt(2)) < 1e-9
    docs = np.array([[1, 0], [0, 1], [0.9, 0.1]])
    assert list(top_k(np.array([1.0, 0.0]), docs, 2)) == [0, 2]
    assert X.shape == (3, 8) and np.allclose(X[0], E[791])
    pe = sinusoidal_pe(4, 8)
    assert pe.shape == (4, 8) and np.allclose(pe[0, 0::2], 0)
    q, k = rng.normal(size=8), rng.normal(size=8)
    # RoPE: score depends only on relative distance
    s1 = rope(q, 5) @ rope(k, 2)
    s2 = rope(q, 13) @ rope(k, 10)
    assert abs(s1 - s2) < 1e-9
    assert abs(np.linalg.norm(rope(q, 7)) - np.linalg.norm(q)) < 1e-9
    Xs = rng.normal(size=(4, 8))
    Ws = [rng.normal(size=(8, 8)) for _ in range(4)]
    out, W = causal_attention(Xs, *Ws[:3])
    assert out.shape == (4, 8) and np.allclose(W.sum(1), 1)
    assert np.all(W[np.triu_indices(4, 1)] == 0)
    # Causality: changing the last token cannot change earlier outputs
    X2 = Xs.copy(); X2[3] += 5
    out2, _ = causal_attention(X2, *Ws[:3])
    assert np.allclose(out[:3], out2[:3])
    m = multi_head(Xs, *Ws, h=2)
    assert m.shape == (4, 8)


if __name__ == "__main__":
    _tests()
    print("c06 ok")
