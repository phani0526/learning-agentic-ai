"""Tokenization: tiktoken usage and a toy BPE. Tested: python c05_tokens.py"""

from collections import Counter
from itertools import pairwise

import tiktoken


# region: explore
enc = tiktoken.get_encoding("cl100k_base")   # GPT-4-era vocabulary


def explore(text: str) -> list[tuple[int, str]]:
    ids = enc.encode(text)
    pieces = [(i, enc.decode_single_token_bytes(i)
               .decode("utf-8", errors="replace")) for i in ids]
    assert enc.decode(ids) == text            # lossless round trip
    return pieces


for tid, piece in explore("Tokenization isn't magic!"):
    print(f"{tid:>7}  {piece!r}")
# endregion


# region: compare
def count(text: str, name: str = "o200k_base") -> int:
    return len(tiktoken.get_encoding(name).encode(text))


samples = {
    "English": "Where is the nearest railway station?",
    "Hindi": "निकटतम रेलवे स्टेशन कहाँ है?",
    "Telugu": "దగ్గరలోని రైల్వే స్టేషన్ ఎక్కడ ఉంది?",
    "JSON": '{"station": "nearest", "type": "railway"}',
}
for lang, s in samples.items():
    print(f"{lang:<8} chars={len(s):>3}  "
          f"cl100k={count(s, 'cl100k_base'):>3}  o200k={count(s):>3}")
# endregion


# region: budget
def truncate_to_budget(text: str,
                       max_tokens: int) -> str:
    ids = enc.encode(text)
    if len(ids) <= max_tokens:
        return text
    # cut on a token boundary
    return enc.decode(ids[:max_tokens])


def safe_encode(user_text: str) -> list[int]:
    # special tokens in USER text become
    # plain text: "<|endoftext|>" can't
    # end or split your prompt
    return enc.encode(user_text,
                      disallowed_special=())
# endregion


# region: bpe
def train_bpe(text: str, merges: int) -> list[tuple[bytes, bytes]]:
    seq = [bytes([b]) for b in text.encode()]
    rules: list[tuple[bytes, bytes]] = []
    for _ in range(merges):
        pairs = Counter(pairwise(seq))
        if not pairs:
            break
        best = max(pairs, key=pairs.__getitem__)   # most frequent pair
        rules.append(best)
        out, i = [], 0
        while i < len(seq):
            if i + 1 < len(seq) and (seq[i], seq[i + 1]) == best:
                out.append(seq[i] + seq[i + 1])
                i += 2
            else:
                out.append(seq[i])
                i += 1
        seq = out
    return rules


print(train_bpe("low lower lowest low low", 3))
# endregion


def _tests() -> None:
    assert enc.encode("hello world") == [15339, 1917]
    p = explore(" the cat")
    assert [x[1] for x in p] == [" the", " cat"]
    assert count(samples["Telugu"], "cl100k_base") > 3 * count(samples["English"], "cl100k_base")
    assert truncate_to_budget("one two three four", 2) == "one two"
    assert len(safe_encode("<|endoftext|>")) > 1
    try:
        enc.encode("<|endoftext|>")
    except ValueError:
        pass
    else:
        raise AssertionError("default encode must reject special text")
    rules = train_bpe("low lower lowest low low", 3)
    assert rules[0] == (b"l", b"o") and rules[1] == (b"lo", b"w"), rules


if __name__ == "__main__":
    _tests()
    print("c05 ok")
