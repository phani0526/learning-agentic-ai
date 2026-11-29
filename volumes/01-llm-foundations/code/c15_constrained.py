"""How strict structured output works: mask logits that would break the format.
Also: how tool definitions reach the model. Tested: python c15_constrained.py"""

import json

import numpy as np
from jinja2 import Environment

# region: vocab
VOCAB = ["bill", "ing", "bug", "acc", "ount", "oth", "er", "hello", "!", "<eos>"]
ALLOWED = {"billing", "bug", "account", "other"}     # e.g. a JSON enum


def fake_logits(prefix: str) -> np.ndarray:
    z = np.zeros(len(VOCAB))
    z[VOCAB.index("hello")] = 5.0                     # the model's favourite
    z[VOCAB.index("!")] = 4.0
    z[VOCAB.index("bill")] = 2.0
    z[VOCAB.index("ing")] = 1.5
    z[VOCAB.index("<eos>")] = 1.0 if prefix else -5.0
    return z
# endregion


# region: mask
def allowed_mask(prefix: str) -> np.ndarray:
    """True where the token keeps `prefix` on a path to an allowed string."""
    ok = np.zeros(len(VOCAB), dtype=bool)
    for i, tok in enumerate(VOCAB):
        if tok == "<eos>":
            ok[i] = prefix in ALLOWED               # stop only when complete
        else:
            ok[i] = any(a.startswith(prefix + tok) for a in ALLOWED)
    return ok


def decode(constrained: bool, max_steps: int = 5) -> str:
    out = ""
    for _ in range(max_steps):
        z = fake_logits(out)
        if constrained:
            z = np.where(allowed_mask(out), z, -np.inf)   # mask, then pick
        tok = VOCAB[int(np.argmax(z))]
        if tok == "<eos>":
            break
        out += tok
    return out
# endregion


# region: tools_tpl
TPL = (
    "<|im_start|>system\n{{ system }}\n# Tools\n"
    "{% for t in tools %}{{ t | tojson }}\n{% endfor %}"
    "Call a tool as <tool_call>{\"name\": …, \"arguments\": …}</tool_call>"
    "<|im_end|>\n"
    "{% for m in messages %}<|im_start|>{{ m.role }}\n{{ m.content }}"
    "<|im_end|>\n{% endfor %}<|im_start|>assistant\n"
)


def render(system: str, tools: list[dict], messages: list[dict]) -> str:
    env = Environment(autoescape=False, keep_trailing_newline=True)
    env.policies["json.dumps_kwargs"] = {"sort_keys": False}
    return env.from_string(TPL).render(system=system, tools=tools,
                                       messages=messages)
# endregion


def _tests() -> None:
    assert decode(constrained=False) == "hello" * 5      # never stops
    assert decode(constrained=True) == "billing"
    assert allowed_mask("bill")[VOCAB.index("ing")]
    assert not allowed_mask("bill")[VOCAB.index("<eos>")]
    assert allowed_mask("bug")[VOCAB.index("<eos>")]
    tool = {"name": "get_weather", "parameters": {"type": "object",
            "properties": {"city": {"type": "string"}}}}
    s = render("You are helpful.", [tool],
               [{"role": "user", "content": "Weather in Pune?"}])
    assert '"name": "get_weather"' in s and s.endswith("assistant\n")
    assert s.index("# Tools") < s.index("Weather in Pune?")
    json.dumps(tool)


if __name__ == "__main__":
    _tests()
    print(decode(False), "->", decode(True))
    print("c15 ok")
