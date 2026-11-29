"""asyncio patterns for LLM calls. Tested: python c01_asyncio.py"""

import asyncio
import time
from dataclasses import dataclass


# region: first
async def fetch(n: int) -> str:
    await asyncio.sleep(0.1)   # non-blocking
    return f"result {n}"


async def first_main() -> list[str]:
    a = await fetch(1)         # alone: 0.1 s
    b, c = await asyncio.gather(
        fetch(2), fetch(3))    # both: ~0.1 s
    return [a, b, c]
# endregion


# region: guarded
@dataclass(frozen=True)
class CallResult:
    model: str
    ok: bool
    text: str = ""
    error: str = ""


async def call_model(model: str, sem: asyncio.Semaphore,
                     delay: float) -> CallResult:
    async with sem:                       # at most N in flight
        try:
            async with asyncio.timeout(0.5):   # never wait forever
                await asyncio.sleep(delay)     # stand-in for HTTP
                return CallResult(model, True, text=f"{model}: ok")
        except TimeoutError:
            return CallResult(model, False, error="timeout")
        # CancelledError is NOT caught: it must propagate


async def race(delays: dict[str, float]) -> list[CallResult]:
    sem = asyncio.Semaphore(5)
    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(call_model(m, sem, d))
                 for m, d in delays.items()]
    return [t.result() for t in tasks]    # input order kept
# endregion


# region: as_completed
async def first_answers(delays: dict[str, float]):
    sem = asyncio.Semaphore(5)
    coros = [call_model(m, sem, d)
             for m, d in delays.items()]
    order = []
    for fut in asyncio.as_completed(coros):
        res = await fut           # finish order
        order.append(res.model)   # show the user now
    return order
# endregion


# region: to_thread
def count_words_blocking(text: str) -> int:
    time.sleep(0.05)              # blocking work
    return len(text.split())


async def handler(text: str) -> int:
    # run it in a worker thread: loop stays free
    return await asyncio.to_thread(
        count_words_blocking, text)
# endregion


# region: cleanup
async def stream_tokens(log: list[str]):
    try:
        for tok in ["Hel", "lo", " world"]:
            await asyncio.sleep(0.05)
            yield tok
    finally:
        log.append("closed")      # runs on normal end AND on cancel


async def consume_with_deadline(log: list[str]) -> list[str]:
    got: list[str] = []

    async def reader() -> None:
        async for t in stream_tokens(log):
            got.append(t)

    try:
        async with asyncio.timeout(0.08):
            await reader()
    except TimeoutError:
        log.append("timed out")
    return got
# endregion


async def _tests() -> None:
    assert await first_main() == ["result 1", "result 2", "result 3"]
    res = await race({"fast": 0.05, "slow": 0.9, "mid": 0.2})
    assert [r.ok for r in res] == [True, False, True]
    assert res[1].error == "timeout"
    order = await first_answers({"a": 0.3, "b": 0.05, "c": 0.15})
    assert order[:2] == ["b", "c"], order
    t0 = time.perf_counter()
    counts = await asyncio.gather(*(handler("a b c") for _ in range(5)))
    assert counts == [3] * 5 and time.perf_counter() - t0 < 0.2
    log: list[str] = []
    got = await consume_with_deadline(log)
    assert got == ["Hel"] and log == ["closed", "timed out"], (got, log)


if __name__ == "__main__":
    asyncio.run(_tests())
    print("c01 ok")
