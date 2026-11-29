"""A local OpenAI-compatible stub server used to test c14_client over real HTTP.
First request answers 429 (Retry-After: 0); the next ones stream SSE chunks.
The second message is answered with invalid JSON once, to exercise repair."""

import asyncio
import json

from aiohttp import web

STATE = {"calls": 0, "bad_once": True}


def reply_for(messages: list[dict]) -> str:
    text = messages[-1]["content"].lower()
    if text.startswith("invalid"):
        return json.dumps({"label": "bug", "summary": "PDF upload crash"})
    if "charged" in text:
        return json.dumps({"label": "billing", "summary": "Double charge"})
    if STATE["bad_once"]:
        STATE["bad_once"] = False
        return '{"label": "crash"}'                  # invalid on purpose
    return json.dumps({"label": "bug", "summary": "PDF upload crash"})


async def chat(request: web.Request) -> web.StreamResponse:
    STATE["calls"] += 1
    if STATE["calls"] == 1:
        return web.Response(status=429, headers={"Retry-After": "0"})
    body = await request.json()
    text = reply_for(body["messages"])
    resp = web.StreamResponse(headers={"Content-Type": "text/event-stream"})
    await resp.prepare(request)
    await asyncio.sleep(0.05)                        # pretend prefill
    for i in range(0, len(text), 8):
        chunk = {"choices": [{"delta": {"content": text[i:i + 8]}}]}
        await resp.write(f"data: {json.dumps(chunk)}\n\n".encode())
        await asyncio.sleep(0.01)                    # pretend decode
    usage = {"choices": [], "usage": {"prompt_tokens": 42,
                                      "completion_tokens": len(text) // 4}}
    await resp.write(f"data: {json.dumps(usage)}\n\n".encode())
    await resp.write(b"data: [DONE]\n\n")
    return resp


async def start(port: int = 8765) -> web.AppRunner:
    app = web.Application()
    app.router.add_post("/v1/chat/completions", chat)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "127.0.0.1", port).start()
    return runner
