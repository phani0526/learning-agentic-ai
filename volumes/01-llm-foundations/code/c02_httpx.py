"""httpx patterns for model APIs. Tested offline with httpx.MockTransport."""

import asyncio
import json
import random
from collections.abc import AsyncIterator

import httpx

# region: client
def make_client(base_url: str, api_key: str,
                transport: httpx.AsyncBaseTransport | None = None
                ) -> httpx.AsyncClient:
    return httpx.AsyncClient(
        base_url=base_url,
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=httpx.Timeout(connect=5, read=60, write=10, pool=5),
        limits=httpx.Limits(max_connections=20,
                            max_keepalive_connections=10),
        transport=transport,
    )   # create ONCE at start-up, close at shutdown
# endregion


# region: retry
RETRYABLE = {408, 409, 429, 500, 502, 503, 504}


async def post_with_retry(client: httpx.AsyncClient, url: str,
                          body: dict, attempts: int = 4,
                          base: float = 0.5) -> httpx.Response:
    for i in range(attempts):
        try:
            resp = await client.post(url, json=body)
        except (httpx.ConnectError, httpx.ReadTimeout):
            if i == attempts - 1:
                raise                      # out of attempts
        else:
            if resp.status_code not in RETRYABLE:
                resp.raise_for_status()    # 400/401/403/422: our bug
                return resp
            if i == attempts - 1:
                resp.raise_for_status()
            ra = resp.headers.get("retry-after")
            if ra and ra.isdigit():        # server knows best
                await asyncio.sleep(float(ra))
                continue
        # exponential backoff with full jitter
        await asyncio.sleep(random.uniform(0, base * 2 ** i))
    raise RuntimeError("unreachable")
# endregion


# region: sse
async def stream_chat(client: httpx.AsyncClient, url: str,
                      body: dict) -> AsyncIterator[str]:
    async with client.stream("POST", url,
                             json={**body, "stream": True}) as resp:
        resp.raise_for_status()
        async for line in resp.aiter_lines():
            if not line.startswith("data:"):
                continue                       # blank lines, ": ping"
            data = line.removeprefix("data:").strip()
            if data == "[DONE]":
                break
            chunk = json.loads(data)
            choices = chunk.get("choices") or []   # may be empty
            if not choices:
                continue                       # e.g. a usage-only chunk
            delta = choices[0].get("delta") or {}
            if text := delta.get("content"):   # None or "" -> skip
                yield text
# endregion


# region: extract
class EmptyResponseError(RuntimeError):
    """Model returned nothing usable."""


def extract_text(payload: dict) -> str:
    choices = payload.get("choices") or []
    if not choices:
        raise EmptyResponseError("no choices in response")
    choice = choices[0]
    reason = choice.get("finish_reason")
    msg = choice.get("message") or {}
    if msg.get("tool_calls"):
        raise ValueError("tool call, not text: route to tool handler")
    text = (msg.get("content") or "").strip()  # content can be None
    if reason == "length":
        raise EmptyResponseError("truncated: raise max_tokens")
    if reason == "content_filter":
        raise EmptyResponseError("blocked by provider filter")
    if not text:
        raise EmptyResponseError(f"empty content ({reason=})")
    return text
# endregion


# ---------------------------------------------------------------- tests
def _sse_handler(request: httpx.Request) -> httpx.Response:
    lines = [
        ": keep-alive",
        'data: {"choices":[{"delta":{"role":"assistant"}}]}',
        'data: {"choices":[{"delta":{"content":"Hel"}}]}',
        "",
        'data: {"choices":[{"delta":{"content":"lo"}}]}',
        'data: {"choices":[],"usage":{"total_tokens":7}}',
        "data: [DONE]",
    ]
    return httpx.Response(200, text="\n".join(lines) + "\n",
                          headers={"content-type": "text/event-stream"})


async def _tests() -> None:
    async with make_client("https://api.test/v1", "sk-test",
                           httpx.MockTransport(_sse_handler)) as c:
        parts = [p async for p in stream_chat(c, "/chat/completions",
                                              {"model": "m"})]
        assert "".join(parts) == "Hello", parts

    calls = {"n": 0}

    def flaky(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        if calls["n"] < 3:
            return httpx.Response(503)
        return httpx.Response(200, json={"choices": [
            {"finish_reason": "stop", "message": {"content": " hi "}}]})

    async with make_client("https://api.test/v1", "k",
                           httpx.MockTransport(flaky)) as c:
        r = await post_with_retry(c, "/chat/completions", {}, base=0.01)
        assert extract_text(r.json()) == "hi" and calls["n"] == 3

    def bad(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(401)

    calls["n"] = 0
    async with make_client("https://api.test/v1", "k",
                           httpx.MockTransport(bad)) as c:
        try:
            await post_with_retry(c, "/x", {}, base=0.01)
        except httpx.HTTPStatusError as e:
            assert e.response.status_code == 401 and calls["n"] == 1
        else:
            raise AssertionError("401 must raise without retry")

    for p, err in [({}, "no choices"),
                   ({"choices": [{"finish_reason": "length",
                                  "message": {"content": "abc"}}]},
                    "truncated"),
                   ({"choices": [{"finish_reason": "stop",
                                  "message": {"content": None}}]},
                    "empty")]:
        try:
            extract_text(p)
        except EmptyResponseError as e:
            assert err in str(e), e
        else:
            raise AssertionError(p)


if __name__ == "__main__":
    asyncio.run(_tests())
    print("c02 ok")
