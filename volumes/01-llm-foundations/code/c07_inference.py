"""Inference: autoregressive loop, KV cache, cost maths. Tested."""

import numpy as np



def _softmax(x):
    e = np.exp(x - x.max(-1, keepdims=True))
    return e / e.sum(-1, keepdims=True)


# region: nocache
rng = np.random.default_rng(0)
V, D = 20, 8                       # toy vocab size and width
E = rng.normal(size=(V, D))        # embedding table
Wq, Wk, Wv = (rng.normal(size=(D, D)) / np.sqrt(D)
              for _ in range(3))
W_out = rng.normal(size=(D, V))    # LM head


def next_logits_nocache(ids: list[int]) -> np.ndarray:
    X = E[ids]                               # recompute EVERYTHING
    Q, K, Vv = X @ Wq, X @ Wk, X @ Wv
    s = Q[-1] @ K.T / np.sqrt(D)             # last token attends to all
    return (_softmax(s) @ Vv) @ W_out
# endregion


# region: kvcache
class KVCache:
    def __init__(self) -> None:
        self.K: list[np.ndarray] = []
        self.V: list[np.ndarray] = []

    def step(self, tok: int) -> np.ndarray:
        x = E[tok]
        self.K.append(x @ Wk)                # store once, reuse forever
        self.V.append(x @ Wv)
        q = x @ Wq                           # only the NEW token's query
        s = np.stack(self.K) @ q / np.sqrt(D)
        return (_softmax(s) @ np.stack(self.V)) @ W_out


def generate(prompt: list[int], n_new: int) -> list[int]:
    cache, out = KVCache(), list(prompt)
    for t in prompt[:-1]:
        cache.step(t)                        # PREFILL (parallel in real
    logits = cache.step(prompt[-1])          #   engines: one big matmul)
    for _ in range(n_new):                   # DECODE: one token per step
        nxt = int(np.argmax(logits))         # greedy; see sampling page
        out.append(nxt)
        logits = cache.step(nxt)
    return out
# endregion


# region: kvbytes
def kv_cache_bytes(layers: int, kv_heads: int, head_dim: int,
                   seq_len: int, batch: int = 1, bytes_per: int = 2) -> int:
    return 2 * layers * kv_heads * head_dim * seq_len * batch * bytes_per


# 8B-class model: 32 layers, 8 KV heads (GQA), head dim 128, fp16
per_tok = kv_cache_bytes(32, 8, 128, 1)
ctx = kv_cache_bytes(32, 8, 128, seq_len=8192)
print(f"{per_tok / 1024:.0f} KiB/token; 8k ctx = {ctx / 2**30:.2f} GiB")
# endregion


# region: latency
def estimate_latency(n_in, n_out,
                     prefill_tps=5000,
                     decode_tps=50, net_s=0.2):
    ttft = net_s + n_in / prefill_tps
    return ttft + n_out / decode_tps


a = estimate_latency(n_in=4000, n_out=100)
b = estimate_latency(n_in=400, n_out=1000)
print(f"{a:.1f}s vs {b:.1f}s")  # 3.0s vs 20.3s
# endregion


# region: prefix
def cached_prefix_tokens(prev: list[int], new: list[int]) -> int:
    n = 0
    for a, b in zip(prev, new, strict=False):
        if a != b:
            break                  # first difference ends reuse
        n += 1
    return n
# endregion


def _tests() -> None:
    prompt = [3, 7, 1, 9]
    gen = generate(prompt, 5)
    ids = list(prompt)
    for _ in range(5):                       # same result without cache
        ids.append(int(np.argmax(next_logits_nocache(ids))))
    assert gen == ids, (gen, ids)
    assert per_tok == 131072
    assert estimate_latency(4000, 100) < estimate_latency(400, 1000)
    sys_a = [1, 2, 3, 4, 5, 6]
    assert cached_prefix_tokens(sys_a, [*sys_a, 9, 9]) == 6   # append: all
    assert cached_prefix_tokens(sys_a, [0, *sys_a[1:]]) == 0  # edit start: none


if __name__ == "__main__":
    _tests()
    print("c07 ok")
