"""Chat templates and SFT label masking. Tested: python c10_chat.py"""

from jinja2 import Environment

# region: template
CHATML = (
    "{% for m in messages %}"
    "<|im_start|>{{ m.role }}\n{{ m.content }}<|im_end|>\n"
    "{% endfor %}"
    "{% if add_generation_prompt %}<|im_start|>assistant\n{% endif %}"
)


def apply_chat_template(messages: list[dict],
                        add_generation_prompt: bool = True) -> str:
    tpl = Environment(autoescape=False).from_string(CHATML)
    return tpl.render(messages=messages,
                      add_generation_prompt=add_generation_prompt)


prompt = apply_chat_template([
    {"role": "system", "content": "You are a concise tutor."},
    {"role": "user", "content": "What is a KV cache?"},
])
print(prompt)
# endregion


# region: hf
# Real models ship their template with the
# tokenizer:
#   from transformers import AutoTokenizer
#   name = "Qwen/Qwen2.5-0.5B-Instruct"
#   tok = AutoTokenizer.from_pretrained(name)
#   text = tok.apply_chat_template(
#       messages, tokenize=False,
#       add_generation_prompt=True)
# Never hand-write a real model's template.
# endregion


# region: mask
def sft_labels(messages):
    """(segment, mask): 1 = counted in loss."""
    out = []
    for m in messages:
        seg = (f"<|im_start|>{m['role']}\n"
               f"{m['content']}<|im_end|>\n")
        is_answer = m["role"] == "assistant"
        out.append((seg, int(is_answer)))
    return out
# endregion


def _tests() -> None:
    assert prompt.endswith("<|im_start|>assistant\n")
    assert prompt.count("<|im_start|>") == 3
    assert prompt.startswith("<|im_start|>system\nYou are a concise tutor.<|im_end|>")
    no_gen = apply_chat_template([{"role": "user", "content": "hi"}], False)
    assert not no_gen.endswith("assistant\n")
    labels = sft_labels([{"role": "user", "content": "2+2?"},
                         {"role": "assistant", "content": "4"}])
    assert [m for _, m in labels] == [0, 1]


if __name__ == "__main__":
    _tests()
    print("c10 ok")
