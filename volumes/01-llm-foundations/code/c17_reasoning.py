"""Reasoning models: hidden thinking tokens are billed and timed as output.
Tested: python c17_reasoning.py"""


# region: cost
def call_cost(n_in: int, n_think: int, n_answer: int,
              usd_in_per_m: float, usd_out_per_m: float) -> float:
    """Thinking tokens are output tokens: billed even if you never see them."""
    return (n_in * usd_in_per_m + (n_think + n_answer) * usd_out_per_m) / 1e6


def call_seconds(n_in: int, n_think: int, n_answer: int,
                 prefill_tps: float = 5000, decode_tps: float = 60) -> float:
    return n_in / prefill_tps + (n_think + n_answer) / decode_tps


# Same 1,000-token question, illustrative prices ($ per 1M tokens: 3 in, 15 out)
plain = call_cost(1000, 0, 300, 3, 15)        # answers directly
think = call_cost(1000, 4000, 300, 3, 15)     # thinks first
print(f"${plain:.4f} vs ${think:.4f} · "
      f"{call_seconds(1000, 0, 300):.1f}s vs {call_seconds(1000, 4000, 300):.1f}s")
# endregion


def _tests() -> None:
    assert abs(plain - 0.0075) < 1e-9
    assert abs(think - 0.0675) < 1e-9
    assert round(call_seconds(1000, 4000, 300), 1) == 71.9


if __name__ == "__main__":
    _tests()
    print("c17 ok")
