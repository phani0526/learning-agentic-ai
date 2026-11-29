"""pytest suite for the end-to-end client: real HTTP to a local stub, plus
fast unit tests with httpx.MockTransport. Run: pytest -q test_c14_client.py"""

import asyncio
import json
import logging
import os
import time

import httpx
import pytest

import c14_client as app
import c14_stub as stub


# region: pytest_mock
@pytest.fixture
def settings(monkeypatch):
    monkeypatch.setenv("APP_BASE_URL", "https://api.test/v1")
    monkeypatch.setenv("APP_RPS", "100")
    return app.Settings()


def sse(text: str) -> httpx.Response:
    lines = [f"data: {json.dumps({'choices': [{'delta': {'content': text}}]})}",
             "data: [DONE]"]
    return httpx.Response(200, text="\n\n".join(lines) + "\n\n")


async def test_valid_ticket(settings):
    reply = '{"label": "billing", "summary": "double charge"}'
    client = app.LLMClient(settings, httpx.MockTransport(lambda r: sse(reply)))
    t = await client.ticket("charged twice")
    await client.aclose()
    assert t.label == "billing"


async def test_retries_then_succeeds(settings):
    calls = {"n": 0}

    def handler(request):
        calls["n"] += 1
        if calls["n"] == 1:
            return httpx.Response(503, headers={"retry-after": "0"})
        return sse('{"label": "bug", "summary": "crash"}')

    client = app.LLMClient(settings, httpx.MockTransport(handler))
    t = await client.ticket("crash")
    await client.aclose()
    assert t.label == "bug" and calls["n"] == 2
# endregion


async def test_token_bucket_paces_requests():
    bucket = app.TokenBucket(rate=20, burst=1)
    t0 = time.perf_counter()
    for _ in range(5):
        await bucket.acquire()
    assert time.perf_counter() - t0 >= 4 / 20 * 0.9


async def test_end_to_end_over_real_http(monkeypatch, caplog):
    monkeypatch.setenv("APP_BASE_URL", "http://127.0.0.1:8765/v1")
    runner = await stub.start(8765)
    try:
        with caplog.at_level(logging.INFO, logger="llm"):
            tickets = await app.main(["I was charged twice this month",
                                      "The app crashes when I upload a PDF"])
    finally:
        await runner.cleanup()
    assert [t.label for t in tickets] == ["billing", "bug"]
    calls = [json.loads(r.message) for r in caplog.records
             if r.message.startswith("{")]
    assert any(c["attempts"] == 2 for c in calls)        # 429 then success
    assert all(c["ttft_s"] > 0 and "prompt_tokens" in c for c in calls)
    assert len(calls) == 3                               # one repair call
    os.environ.pop("APP_BASE_URL", None)


if __name__ == "__main__":
    asyncio.run(test_token_bucket_paces_requests())


async def test_connection_error_is_retried(settings):
    calls = {"n": 0}

    def handler(request):
        calls["n"] += 1
        if calls["n"] == 1:
            raise httpx.ConnectError("refused", request=request)
        return sse('{"label": "account", "summary": "email change"}')

    client = app.LLMClient(settings, httpx.MockTransport(handler))
    t = await client.ticket("change my email")
    await client.aclose()
    assert t.label == "account" and calls["n"] == 2


def test_clean_reply_handles_real_model_noise():
    noisy = '<think>user was billed twice...</think>\n```json\n{"label": "billing", "summary": "x"}\n```'
    assert app.Ticket.model_validate_json(app.clean_reply(noisy)).label == "billing"
    assert app.clean_reply("<think>never closed") == ""


async def test_missing_usage_is_tolerated(settings):
    def handler(request):
        body = 'data: {"choices":[{"delta":{"content":"{\\"label\\":\\"bug\\",\\"summary\\":\\"s\\"}"}}]}\n\ndata: [DONE]\n\n'
        return httpx.Response(200, text=body)

    client = app.LLMClient(settings, httpx.MockTransport(handler))
    t = await client.ticket("crash")
    await client.aclose()
    assert t.label == "bug"
