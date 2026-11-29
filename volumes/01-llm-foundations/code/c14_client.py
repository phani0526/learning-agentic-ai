"""End to end: settings, one shared client, rate limit, retries, streaming,
TTFT, usage logging, Pydantic validation with one repair, concurrency.

Run for real against any OpenAI-compatible server, e.g. Ollama:
    APP_BASE_URL=http://localhost:11434/v1 APP_MODEL=qwen3:4b python c14_client.py
Tested here against a local stub server (c14_stub.py) over real HTTP."""

import asyncio
import json
import logging
import re
import time
from typing import Literal

import httpx
from pydantic import BaseModel, Field, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

log = logging.getLogger("llm")


# region: settings
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APP_", env_file=".env",
                                      extra="ignore")
    base_url: str = "http://localhost:11434/v1"   # Ollama default
    model: str = "qwen3:4b"
    api_key: str = "unused-for-ollama"
    max_concurrency: int = 4
    rps: float = 5.0                              # requests per second


class Ticket(BaseModel):
    label: Literal["billing", "bug", "account", "other"]
    summary: str = Field(max_length=120)


PROMPT = ('Classify the message. Reply only with JSON: '
          '{"label": billing|bug|account|other, "summary": str}')
# endregion


# region: bucket
class TokenBucket:                       # `rate` per second, `burst` at once
    def __init__(self, rate: float, burst: int = 1) -> None:
        self.rate, self.capacity = rate, float(burst)
        self.tokens, self.last = float(burst), time.monotonic()
        self._lock = asyncio.Lock()

    async def acquire(self) -> None:
        async with self._lock:
            while True:
                now = time.monotonic()
                self.tokens = min(self.capacity,
                                  self.tokens + (now - self.last) * self.rate)
                self.last = now
                if self.tokens >= 1:
                    self.tokens -= 1
                    return
                await asyncio.sleep((1 - self.tokens) / self.rate)
# endregion


# region: clean
THINK = re.compile(r"<think>.*?(</think>|$)", re.S)
FENCE = re.compile(r"^```[a-z]*\s*|\s*```$")


def clean_reply(raw: str) -> str:
    """Drop <think> blocks and ``` fences."""
    return FENCE.sub("", THINK.sub("", raw).strip())
# endregion


# region: client_init
class LLMClient:
    def __init__(self, s: Settings, transport=None) -> None:
        self.s = s
        self.http = httpx.AsyncClient(
            base_url=s.base_url, transport=transport,
            headers={"Authorization": f"Bearer {s.api_key}"},
            timeout=httpx.Timeout(connect=5, read=60, write=10, pool=5))
        self.sem = asyncio.Semaphore(s.max_concurrency)
        self.bucket = TokenBucket(s.rps, burst=s.max_concurrency)

    async def aclose(self) -> None:
        await self.http.aclose()
# endregion

# region: stream
    async def _stream(self, messages: list[dict]) -> tuple[str, dict]:
        body = {"model": self.s.model, "messages": messages,
                "stream": True, "max_tokens": 200, "temperature": 0,
                "stream_options": {"include_usage": True}}
        for attempt in range(4):
            await self.bucket.acquire()
            t0, ttft, parts, usage = time.perf_counter(), None, [], {}
            try:
                req = self.http.build_request("POST", "/chat/completions",
                                              json=body)
                r = await self.http.send(req, stream=True)
            except (httpx.ConnectError, httpx.ReadTimeout) as e:
                log.warning("net=%s retry", type(e).__name__)
                await asyncio.sleep(2 ** attempt)
                continue
            try:
                if r.status_code in (429, 500, 502, 503, 504):
                    wait = float(r.headers.get("retry-after", 2 ** attempt))
                    log.warning("status=%s retry_in=%.1fs", r.status_code, wait)
                    await asyncio.sleep(wait)
                    continue
                r.raise_for_status()
                async for line in r.aiter_lines():
                    if not line.startswith("data:"):
                        continue
                    data = line.removeprefix("data:").strip()
                    if data == "[DONE]":
                        break
                    chunk = json.loads(data)
                    usage = chunk.get("usage") or usage
                    for ch in chunk.get("choices") or []:
                        if piece := (ch.get("delta") or {}).get("content"):
                            ttft = ttft or time.perf_counter() - t0
                            parts.append(piece)
            finally:
                await r.aclose()                     # release the connection
            stats = {"ttft_s": round(ttft or 0, 3),
                     "total_s": round(time.perf_counter() - t0, 3),
                     "attempts": attempt + 1, **usage}
            return "".join(parts), stats
        raise RuntimeError("gave up after retries")
# endregion

# region: ticket
    async def ticket(self, text: str) -> Ticket:
        msgs = [{"role": "system", "content": PROMPT},
                {"role": "user", "content": text}]
        async with self.sem:
            for _ in range(2):                       # one repair attempt
                raw, stats = await self._stream(msgs)
                log.info(json.dumps({"event": "llm_call", **stats}))
                try:
                    return Ticket.model_validate_json(clean_reply(raw))
                except ValidationError as e:
                    fix = f"Invalid: {e.errors()[0]['msg']}. JSON only."
                    msgs += [{"role": "assistant", "content": raw},
                             {"role": "user", "content": fix}]
        raise ValueError("no valid ticket")
# endregion


# region: main
async def main(inputs: list[str], transport=None) -> list[Ticket]:
    client = LLMClient(Settings(), transport)
    try:
        async with asyncio.TaskGroup() as tg:
            tasks = [tg.create_task(client.ticket(t)) for t in inputs]
        return [t.result() for t in tasks]
    finally:
        await client.aclose()                        # always close
# endregion


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    for t in asyncio.run(main(["I was charged twice this month",
                               "The app crashes when I upload a PDF"])):
        print(t.model_dump_json())
