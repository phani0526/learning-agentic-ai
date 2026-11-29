"""Everyday coding practices for LLM apps. Tested: python c04_practices.py"""

import logging
import time
from datetime import datetime, timezone



def fstring_demo() -> list[str]:
    # region: fstrings
    model, ms, cost, toks = "gpt-x", 1234.5678, 0.004321, 1234567
    share, name = 0.4567, "o'neil"
    when = datetime(2026, 1, 9, 14, 5, tzinfo=timezone.utc)
    rows = [
        f"{model:<10}|{ms:>10.1f} ms|",   # left 10, right 10, 1 dp
        f"{model:^10}|{toks:>12,}|",      # centre; thousands sep
        f"{cost:.2e} | {cost:.4f} | {share:.1%}",  # sci, fixed, %
        f"{toks:_d} | {255:#x} | {5:03d}",   # _ sep, hex, zero-pad
        f"{when:%Y-%m-%d %H:%M} UTC",        # datetime format spec
        f"{name!r} {model=} {ms=:.0f}",      # repr; self-documenting
        f"{'col':>{12}}",                    # width from a variable
        f"{{literal braces}} {toks // 1000}k",
    ]
    # endregion
    return rows


# region: table
def print_table(rows: list[tuple[str, int, float]]) -> str:
    w = max(len(r[0]) for r in rows)   # width from data
    head = f"{'model':<{w}}  {'tokens':>8}  {'usd':>8}"
    lines = [head, "-" * len(head)]
    lines += [f"{m:<{w}}  {t:>8,}  {c:>8.4f}"
              for m, t, c in rows]
    return "\n".join(lines)
# endregion


# region: empty
def safe_usage(payload: dict | None) -> tuple[int, int]:
    if not payload:                        # None or {}
        return (0, 0)
    usage = payload.get("usage") or {}     # key missing OR null
    return (usage.get("prompt_tokens") or 0,
            usage.get("completion_tokens") or 0)


def first_text(items: list[str] | None, default: str = "") -> str:
    # `if items:` is False for None AND []: one check covers both
    return items[0].strip() if items else default


def is_blank(s: str | None) -> bool:
    return s is None or not s.strip()      # "", "   ", "\n" -> True
# endregion


# region: tryblocks
log = logging.getLogger("app")


def timed_call(fn, *args):
    t0 = time.perf_counter()               # monotonic, for durations
    try:
        result = fn(*args)
    except (TimeoutError, ConnectionError) as e:
        log.warning("transient failure: %s", e)   # expected: handle
        return None
    except Exception:
        log.exception("unexpected failure")       # logs traceback
        raise                                     # never swallow bugs
    else:
        log.info("ok")                     # runs only if no exception
        return result
    finally:
        dt = time.perf_counter() - t0      # ALWAYS runs: metrics, close
        log.debug("took %.3f s", dt)
# endregion


def _tests() -> None:
    r = fstring_demo()
    assert r[0] == "gpt-x     |    1234.6 ms|", r[0]
    assert r[1] == "  gpt-x   |   1,234,567|", r[1]
    assert r[2] == "4.32e-03 | 0.0043 | 45.7%", r[2]
    assert r[3] == "1_234_567 | 0xff | 005", r[3]
    assert r[4] == "2026-01-09 14:05 UTC"
    assert r[5] == "\"o'neil\" model='gpt-x' ms=1235", r[5]
    assert r[6] == "         col"
    assert r[7] == "{literal braces} 1234k"
    t = print_table([("small", 1200, 0.0012), ("large-model", 98000, 1.5)])
    assert t.splitlines()[2] == "small           1,200    0.0012", t
    assert safe_usage(None) == (0, 0)
    assert safe_usage({"usage": None}) == (0, 0)
    assert safe_usage({"usage": {"prompt_tokens": 5}}) == (5, 0)
    assert first_text(None) == "" and first_text([" a "]) == "a"
    assert is_blank("  \n") and is_blank(None) and not is_blank("x")
    assert timed_call(lambda: 3) == 3

    def boom():
        raise TimeoutError("slow")
    assert timed_call(boom) is None
    try:
        timed_call(lambda: 1 / 0)
    except ZeroDivisionError:
        pass
    else:
        raise AssertionError


if __name__ == "__main__":
    logging.basicConfig(level=logging.CRITICAL)
    _tests()
    print("c04 ok")
    print("\n".join(fstring_demo()))
    print(print_table([("small", 1200, 0.0012), ("large-model", 98000, 1.5)]))
