"""Managing context across many turns: budget, trim, summarise, shorten tool
results, keep the prefix stable. Tested: python c16_memory.py"""

import tiktoken

enc = tiktoken.get_encoding("cl100k_base")


def n_tokens(m: dict) -> int:
    return len(enc.encode(m["content"])) + 4      # + role/format overhead


# region: shorten
def shorten_tool_result(text: str, max_tokens: int = 150) -> str:
    ids = enc.encode(text)
    if len(ids) <= max_tokens:
        return text
    head = enc.decode(ids[: max_tokens - 20])
    return f"{head}\n…[truncated {len(ids) - max_tokens + 20} tokens]"
# endregion


# region: fit
def fit_history(system: dict, turns: list[dict], budget: int,
                summarize) -> list[dict]:
    """Keep system first (cache-friendly), newest turns verbatim, and a
    summary of whatever no longer fits. Never split a tool call from its
    result."""
    kept: list[dict] = []
    used = n_tokens(system) + 200                 # reserve for summary
    for m in reversed(turns):                     # newest first
        if used + n_tokens(m) > budget:
            break
        kept.insert(0, m)
        used += n_tokens(m)
    while kept and kept[0]["role"] == "tool":     # orphaned tool result
        kept.pop(0)
    dropped = turns[: len(turns) - len(kept)]
    if not dropped:
        return [system, *kept]
    note = {"role": "system",
            "content": "Earlier conversation (summary): " + summarize(dropped)}
    return [system, note, *kept]
# endregion


def _tests() -> None:
    system = {"role": "system", "content": "You are a support agent."}
    turns = []
    for i in range(30):
        turns += [{"role": "user", "content": f"Question {i}: " + "detail " * 40},
                  {"role": "assistant", "content": f"Answer {i}: " + "info " * 40}]
    calls = []

    def summarize(ms):
        calls.append(len(ms))
        return f"{len(ms)} earlier messages about orders."

    out = fit_history(system, turns, budget=1500, summarize=summarize)
    assert out[0] == system and out[1]["content"].startswith("Earlier")
    assert out[-1] == turns[-1]
    assert sum(n_tokens(m) for m in out) <= 1500
    assert calls and calls[0] + len(out) - 2 == len(turns)
    small = fit_history(system, turns[:2], budget=1500, summarize=summarize)
    assert small == [system, *turns[:2]]
    t = [*turns[:3], {"role": "tool", "content": "rows " * 500}]
    s = shorten_tool_result(t[-1]["content"], 100)
    assert len(enc.encode(s)) < 120 and "truncated" in s


if __name__ == "__main__":
    _tests()
    print("c16 ok")
