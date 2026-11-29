from kit import card, code, col, flow, mm, ol, page, raw, ref, row, sheet, tbl, ul

V = "Python 3.12+ · asyncio"


def tl(rows):
    """rows: list of (label, [(start%, width%, text)])"""
    out = []
    for label, bars in rows:
        bs = "".join(f'<div class="bar" style="left:{s}%;width:{w}%">{t}</div>' for s, w, t in bars)
        out.append(f'<div style="display:grid;grid-template-columns:30mm 1fr 14mm;gap:2mm;align-items:center">'
                   f'<span class="mini"><b>{label[0]}</b></span><div class="timeline">{bs}</div>'
                   f'<span style="font-family:JBM;font-size:7pt;color:#0f766e">{label[1]}</span></div>')
    return "".join(out)


def uvpage():
    cmds = tbl([
        ["uv init app --python 3.12", "new project: pyproject, .python-version, git, .gitignore"],
        ["uv add httpx pydantic", "add a dependency; updates pyproject.toml and uv.lock"],
        ["uv add --dev pytest ruff", "dev-only dependency group"],
        ["uv remove httpx", "remove a dependency"],
        ["uv run main.py", "run inside the project venv; syncs first if needed"],
        ["uv sync", "make .venv match the lockfile exactly"],
        ["uv sync --locked", "CI: fail if uv.lock is out of date"],
        ["uv lock --upgrade-package httpx", "upgrade one package on purpose"],
        ["uv tree", "show the dependency tree"],
        ["uv python install 3.12", "download and manage Python versions"],
        ["uvx ruff check .", "run a tool once without installing it"],
        ["uv pip install …", "pip-compatible escape hatch"],
    ], head=["Command", "What it does"])
    session = raw("""$ uv init llm-app --python 3.12
Initialized project `llm-app`
$ cd llm-app
$ uv add httpx pydantic pydantic-settings
 + httpx==0.29.0  + pydantic==2.14.4  ...
$ uv add --dev pytest ruff
$ uv run main.py
Hello from llm-app!
$ uv run pytest -q
1 passed in 0.00s
$ uv run ruff check .
All checks passed!""", out=True)
    pyproject = raw("""[project]
name = "llm-app"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
    "httpx>=0.29.0",
    "pydantic>=2.14.4",
    "pydantic-settings>=2.16.3",
]

[dependency-groups]
dev = [
    "pytest>=9.2.0",
    "ruff>=0.17.6",
]""")
    script = raw("""# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "httpx>=0.29.0",
# ]
# ///
import httpx

print(httpx.__version__)""")
    layout = raw("""llm-app/
├── pyproject.toml    deps + tool config
├── uv.lock           exact versions: commit it
├── .python-version   3.12
├── .env              secrets: never commit
├── src/llm_app/
│   ├── settings.py   Pydantic Settings
│   ├── client.py     one shared httpx.AsyncClient
│   └── models.py     Pydantic contracts
└── tests/            MockTransport + fake-LLM tests""", out=True)
    body = (mm("<b>uv</b> is one fast tool (written in Rust) that replaces pip, pip-tools, virtualenv, pyenv and pipx. "
               "You declare dependencies in <code>pyproject.toml</code>; <code>uv.lock</code> pins every exact version, so your "
               "laptop, a teammate's machine and CI run <b>the same environment</b>. The session, files and script marked tested were run.")
            + row(card("A new LLM project in six commands", session, "basic", tested=True),
                  card("pyproject.toml after those commands", pyproject
                       + "<p class='note'>Real file (descriptive fields trimmed). <code>uv add</code> writes it for you; "
                         "the exact versions live in <code>uv.lock</code>.</p>", "basic", tested=True))
            + row(card("Everyday commands", cmds, "core"),
                  card("Single-file scripts with inline dependencies", script
                       + raw("""$ uv add --script fetch.py httpx
$ uv run fetch.py
0.29.0""", out=True)
                       + "<p class='note'>PEP 723 metadata at the top of the file: uv builds a throwaway environment. "
                         "Ideal for demos, notebooks-as-scripts and the experiments in this booklet.</p>", "core", tested=True), cls="w64")
            + row(card("A layout for LLM apps", layout, "core"),
                  card("Habits that prevent “works on my machine”", ul([
                      "<b>Commit</b> <code>uv.lock</code> and <code>.python-version</code>; never commit <code>.venv</code> or <code>.env</code>",
                      "Use <code>uv run …</code> instead of activating the venv by hand",
                      "CI runs <code>uv sync --locked</code>, then tests: a stale lock fails the build",
                      "Do not <code>pip install</code> into the project venv: use <code>uv add</code>",
                      "Upgrade deliberately (<code>uv lock --upgrade-package</code>) and re-run your evals",
                      f"Secrets come from <code>.env</code> through Pydantic Settings {ref('py-pyd2')}"]), "advanced")))
    return page("py-uv", 1, "CHAPTER 1 · PYTHON · UV", "Projects and environments with uv", "uv 0.11 · tested", body)


def async1():
    timeline = tl([
        (("Sequential: await one after another", "≈ 3.0 s"), [(0, 32, "call A · waiting"), (33, 32, "call B · waiting"), (66, 32, "call C · waiting")]),
        (("Concurrent: gather / TaskGroup", "≈ 1.0 s"), [(0, 32, "call A"), (1.5, 32, "call B"), (3, 32, "call C")]),
    ])
    vocab = tbl([
        ["event loop", "runs ready tasks one at a time on one thread"],
        ["coroutine", "object returned by calling <code>async def f()</code>; does nothing until awaited or scheduled"],
        ["await", "pause here, let the loop run others, resume with the result"],
        ["Task", "a coroutine scheduled to run concurrently; holds result / error / cancel state"],
        ["awaitable", "anything you can await: coroutine, Task, Future"],
        ["structured", "<code>TaskGroup</code>: children cannot outlive the block that started them"],
    ])
    body = (card("Why async? An LLM call is 99% waiting", timeline
                 + "<p><b>Concurrency, not parallelism.</b> One thread switches between tasks at each <code>await</code>. "
                   "Huge win for I/O-bound work (model APIs, databases, web); no help for CPU-bound Python. "
                   "Agents fire many calls at once: several tools, several models, many documents to embed.</p>", "basic")
            + row(card("Vocabulary", vocab, "basic"),
                  card("How the event loop runs", flow([("READY QUEUE", "T2 · T3 · T4"), ("RUNNING", "one task at a time")], hi=(1,))
                       + flow([("DONE", "→ result"), ("WAITING ON I/O", "sockets, timers")])
                       + "<p>A task switch can happen <b>only at an await</b>. When its I/O finishes, the task goes back to the ready "
                         "queue. A blocking call (<code>time.sleep</code>, <code>requests.get</code>) freezes <b>every</b> task.</p>", "basic"))
            + row(card("The guarded call: bound, time-limit, return errors as data", code("c01_asyncio.py", "guarded"),
                       "core", tested=True, cls="fill"),
                  col(card("Your first concurrent program", code("c01_asyncio.py", "first")
                       + "<p class='note'><code>asyncio.run(main())</code> once, at the entry point. In Jupyter a loop already runs: use <code>await main()</code>.</p>",
                       "basic", tested=True),
                  card("Why this shape works for agents", ul([
                "<b>Semaphore(5)</b> keeps you under provider rate limits however many tasks you create.",
                "<b>asyncio.timeout</b> turns a hung connection into a normal result instead of a frozen agent.",
                "<b>Expected</b> failures (timeouts, 429s) are caught <i>inside</i> each task and returned as a result object; "
                "<b>unexpected</b> bugs still escape, and TaskGroup cancels the siblings so nothing leaks.",
                ]), "core", "fill")), cls="w64"))
    return page("py-async1", 1, "CHAPTER 1 · PYTHON · ASYNCIO · PART 1 OF 2", "Concurrent model calls", V, body)


def async2():
    choose = tbl([
        ["await f()", "one thing; you need the result before the next step"],
        ["gather(*aws)", "all results in input order; first error raises but <b>siblings keep running</b>"],
        ["gather(..., return_exceptions=True)", "errors returned as values: check every item"],
        ["TaskGroup", "<b>default for new code</b>: one failure cancels the rest, raises ExceptionGroup (<code>except*</code>)"],
        ["as_completed", "handle results in finish order: stream partial answers to a user"],
        ["wait(FIRST_COMPLETED)", "race: take the first good answer, cancel the losers"],
        ["Semaphore(n)", "cap in-flight calls (rate limits, GPU slots)"],
        ["timeout(s)", "deadline for a block; raises TimeoutError"],
        ["to_thread(fn)", "run blocking or CPU-light sync code without freezing the loop"],
    ], head=["Use", "When"], wrapkey=True)
    body = (row(card("Results in finish order", code("c01_asyncio.py", "as_completed")
                     + "<p class='note'>Tested: delays a=0.3 s, b=0.05 s, c=0.15 s print in order b, c, a.</p>", "core", tested=True),
                card("Blocking code inside async code", code("c01_asyncio.py", "to_thread")
                     + "<p class='note'>CPU-heavy work (tokenising megabytes, local models) belongs in a process pool or a worker service.</p>",
                     "core", tested=True))
            + row(card("Cancellation and cleanup: <code>finally</code> always runs", code("c01_asyncio.py", "cleanup")
                       + "<p class='note'>Tested: the 0.08 s deadline cuts the stream after one token; the log reads "
                         "<code>['closed', 'timed out']</code>. Close sockets and files in <code>finally</code>, never after the loop.</p>",
                       "advanced", tested=True),
                  card("Pitfalls", ol([
                "<code>time.sleep()</code> / <code>requests</code> inside <code>async def</code>: the whole agent stalls.",
                "Catching <code>BaseException</code> or <code>CancelledError</code> and not re-raising: timeouts stop working.",
                "<code>create_task()</code> without keeping a reference: the task can be garbage-collected mid-flight.",
                "Plain <code>except</code> around a TaskGroup: errors arrive wrapped in an ExceptionGroup, so use <code>except*</code>.",
                "State changed across an <code>await</code> (check, then await, then use): a race even on one thread.",
                ]), "advanced"), cls="w64")
            + row(card("Pick the right tool", choose, "core"),
                  card("Interview check", ul([
                      "What happens to sibling tasks when one fails under <code>gather</code> vs <code>TaskGroup</code>?",
                      "Why must <code>CancelledError</code> always propagate?",
                      "How can a race condition happen in single-threaded asyncio?",
                      "You call 3 models and want the fastest valid answer. Which primitive, and how do you stop the others?",
                      ]), "expert"), cls="w64"))
    return page("py-async2", 1, "CHAPTER 1 · PYTHON · ASYNCIO · PART 2 OF 2", "Ordering, cancellation, choosing", V, body)


def http1():
    triage = tbl([
        ["400 · 422", "bad request / schema", "<span class='no'>never</span>", "fix the payload; log the body"],
        ["401 · 403 · 404", "auth / permission / wrong model ID", "<span class='no'>never</span>", "check key, org access, model name"],
        ["408 · 409 · 429", "timeout / conflict / rate limit", "<span class='ok'>yes</span>", "honour <code>Retry-After</code>; slow down"],
        ["500–504", "provider error / overload", "<span class='ok'>yes</span>", "backoff + jitter; consider fallback model"],
        ["ConnectError · ReadTimeout", "network", "<span class='ok'>yes</span>", "idempotent requests only"],
    ], head=["Status", "Meaning", "Retry?", "Action"], wrapkey=True)
    timeouts = tbl([
        ["connect", "TCP + TLS handshake", "5 s"],
        ["read", "gap between received bytes (not total time)", "60 s+ for long generations"],
        ["write", "sending the request body", "10 s"],
        ["pool", "waiting for a free pooled connection", "5 s"],
    ], head=["Timeout", "Covers", "Typical"])
    body = (card("One request, end to end", flow([("Your code", "await client.post"), ("Pool", "reuse a warm connection"),
                                                   ("TLS + HTTP/1.1 or 2", "headers + JSON body"), ("Provider", "queue → prefill → decode"),
                                                   ("Response", "status · headers · JSON / SSE")], hi=(1,))
                   + "<p class='note'>Every SDK (OpenAI, Anthropic, Gemini, LiteLLM) is this HTTP call underneath: a <b>POST of JSON</b> "
                     "with messages and sampling knobs. Latency ≈ connection (once, if pooled) + queue + <b>prefill</b> (input length) + <b>output tokens × time per token</b> "
                     f"{ref('infer', 'why')}. {sheet(10)}</p>", "basic")
            + row(card("A shared client, configured once", code("c02_httpx.py", "client")
                       + "<p class='note'>One <code>AsyncClient</code> per process. A new client per call pays the TCP+TLS handshake every time "
                         "and you end up timing handshakes, not the model.</p>", "basic", tested=True),
                  card("Timeouts are four numbers", timeouts
                       + "<p class='note'>httpx defaults to 5 s for all four: too short for long generations.</p>", "core"), cls="w64")
            + row(card("Retry with backoff, jitter and Retry-After", code("c02_httpx.py", "retry")
                       + "<p class='note'>Tested with <code>httpx.MockTransport</code>: two 503s then 200 → succeeds on attempt 3; "
                         "a 401 raises after exactly one call.</p>", "advanced", tested=True),
                  card("Status triage: retry only what can succeed later", triage
                       + "<p class='note'>Always send <code>max_tokens</code>; read token counts from <code>usage</code>; "
                         "never log auth headers.</p>", "core"), cls="w64"))
    return page("py-http1", 1, "CHAPTER 1 · PYTHON · HTTPX · PART 1 OF 2", "Talking to model APIs", "httpx 0.28+ · tested on 0.29", body)


def http2():
    sse = raw("""data: {"choices":[{"delta":{"role":"assistant"}}]}

data: {"choices":[{"delta":{"content":"Pyt"}}]}

data: {"choices":[{"delta":{"content":"hon"}}]}

: keep-alive comment

data: {"choices":[],"usage":{"total_tokens":11}}

data: [DONE]""", out=True)
    finish = tbl([
        ["stop", "natural end or a stop sequence", "use the text"],
        ["length", "hit <code>max_tokens</code>", "truncated! raise the limit or ask to continue"],
        ["tool_calls", "model wants a tool", "content is often <b>None</b>: run the tool"],
        ["content_filter", "provider blocked output", "treat as failure; log and fall back"],
    ], head=["finish_reason", "Meaning", "Your code must…"])
    body = (row(card("Server-Sent Events: what streaming looks like on the wire", sse
                     + "<p class='note'>Each event is a <code>data:</code> line followed by a blank line. Lines starting with "
                       "<code>:</code> are comments (keep-alives). OpenAI-compatible APIs end with <code>[DONE]</code>; others "
                       "use typed events (<code>event: message_delta</code>).</p>", "basic"),
                card("Parse the stream defensively", code("c02_httpx.py", "sse")
                     + "<p class='note'>Tested on the exact stream at left, including the empty-choices usage chunk → <code>'Hello'</code>.</p>",
                     "core", tested=True), cls="w46")
            + row(card("Never trust a response to be non-empty", code("c02_httpx.py", "extract"), "core", tested=True),
                  col(card("finish_reason decides what you do next", finish, "core"),
                      card("Measure what users feel", ul([
                          "<b>TTFT</b> (time to first token) = start → first non-empty delta. Driven by queue + prefill.",
                          "<b>Tokens/s</b> after the first token. Driven by decode speed.",
                          f"Streaming does not make the model faster; it makes the wait <b>visible</b>. {ref('infer')}"]), "advanced")), cls="w64")
            + row(card("Pitfalls", ol([
                "Reading <code>resp.json()['choices']</code> before <code>raise_for_status()</code>: a 402 becomes a confusing KeyError.",
                "Assuming <code>message.content</code> is a string: it is <code>None</code> on tool calls and some refusals.",
                "Parsing a stream chunk by chunk with <code>split('\\n')</code>: one line can span two network chunks.",
                ]), "advanced"),
                  card("Interview check", ul([
                      "Walk through everything between <code>client.post()</code> and the first token on screen.",
                      "Which errors do you retry, and why add jitter?",
                      "Why does a streaming UI feel faster when total time is the same?",
                      "Your stream sometimes ends without <code>[DONE]</code>. How do you make the parser robust?"]), "expert")))
    return page("py-http2", 1, "CHAPTER 1 · PYTHON · HTTPX · PART 2 OF 2", "Streaming and safe responses", "SSE · finish_reason · TTFT", body)


def pyd1():
    lax = tbl([
        ['"42" → int', "<span class='ok'>✓ 42</span>", "<span class='no'>✗</span>"],
        ['3.0 → int', "<span class='ok'>✓ 3</span>", "<span class='no'>✗</span>"],
        ['3.5 → int', "<span class='no'>✗ fraction</span>", "<span class='no'>✗</span>"],
        ['"yes" → bool', "<span class='ok'>✓ True</span>", "<span class='no'>✗</span>"],
        ['123 → str', "<span class='no'>✗ no auto-str</span>", "<span class='no'>✗</span>"],
    ], head=["input → type", "lax (default)", "strict=True"])
    fields = tbl([
        ["Literal['a','b']", "fixed choices; becomes an <code>enum</code> in the JSON Schema"],
        ["X | None = None", "optional: needs a default to be omittable"],
        ["Field(ge=0, le=1)", "number limits"],
        ["Field(min_length=…)", "strings and lists"],
        ["description=…", "goes into the JSON Schema <b>the model reads</b>: write it for the model"],
        ["default_factory=list", "fresh list per instance"],
        ["SecretStr", "hides keys in repr and logs"],
    ])
    body = (mm("describe the shape of your data once with type hints. Pydantic turns messy input (including model output) into typed "
               "objects, rejects bad data with precise errors, and exports <b>JSON Schema</b>: the exact format structured-output "
               "and function-calling APIs consume.")
            + card("What Pydantic does", flow([("Raw input", "dict / JSON string"), ("before", "validators"), ("core types", "convert (Rust)"),
                                              ("after", "validators"), ("Model ✓", "typed object")], hi=(2,))
                   + flow([("ValidationError", "every failing field at once, with location and message")], warn=(0,)), "basic")
            + row(card("A model for LLM output", code("c03_pydantic.py", "model")
                       + "<p class='note'>Tested: <code>[' DB','db','Ops']</code> → <code>['db','ops']</code>; "
                         "<code>model_json_schema()</code> lists priority as an enum.</p>", "basic", tested=True),
                  col(card("Lax vs strict", lax + "<p class='note'>Decide deliberately: lax hides model mistakes like <code>\"true\"</code>.</p>", "basic"),
                      card("Field options worth knowing", fields, "core")), cls="w64")
            + row(card("Messages and tool calls: discriminated unions", code("c03_pydantic.py", "union")
                       + "<p class='note'>The <code>kind</code> tag picks the class directly: O(1), and errors name the right subtype.</p>",
                       "core", tested=True),
                  card("Cross-field rules", code("c03_pydantic.py", "crossfield")
                       + "<p class='note'><code>mode='after'</code> runs on the typed object. Raise <code>ValueError</code>; Pydantic wraps it.</p>",
                       "core", tested=True)))
    return page("py-pyd1", 1, "CHAPTER 1 · PYTHON · PYDANTIC · PART 1 OF 2", "Contracts for model output", "Pydantic 2.x · tested on 2.13", body)


def pyd2():
    routes = tbl([
        ["1 · Prompt only", "“Reply as JSON with keys …”", "any model", "often invalid; always validate"],
        ["2 · JSON mode", "<code>response_format={'type':'json_object'}</code>", "most APIs", "valid JSON, any shape"],
        ["3 · Schema (strict)", "<code>json_schema</code> from <code>model_json_schema()</code>", "newer APIs", "shape enforced by decoding"],
        ["4 · Tool calling", "schema as a tool's <code>parameters</code>", "most APIs", "best for agents; args still validated"],
    ], head=["Route", "How", "Support", "Guarantee"])
    body = (card("Four routes to structured output", routes
                     + f"<p class='note'>Even with route 3, <b>validate</b>: business rules (dates in order, IDs that exist) are not in the schema. "
                       f"Tool-calling details {ref('struct')}.</p>", "core")
            + row(card("Settings from the environment", code("c03_pydantic.py", "settings")
                     + "<p class='note'>Fails at start-up if <code>APP_API_KEY</code> is missing: far better than a 401 at 3 a.m. "
                       "Model IDs, keys and endpoints never live in code.</p>", "core", tested=True),
                  card("Cost of a schema", ul([
                          "Schemas are sent as prompt tokens on <b>every</b> call: keep descriptions short and useful.",
                          "Validation is O(payload size), microseconds: put it on every boundary.",
                          "Cap repair attempts (2–3) and log failures: a model that cannot comply needs a better prompt, not more retries."]),
                           "advanced"))
            + row(card("Validate, then repair: the loop every agent uses", code("c03_pydantic.py", "repair"), "advanced", tested=True),
                  card("What the test proves", "<p>The fake model first returns "
                           "<code>{\"priority\": \"urgent\", \"confidence\": 2}</code>. The loop sends back:</p>"
                           + raw("Invalid JSON (priority: Input should be 'low',\n'medium' or 'high'; confidence: Input should\nbe less than or equal to 1). Reply again.", out=True)
                           + "<p>The second reply validates. Errors are <b>structured</b> (<code>loc</code>, <code>msg</code>), "
                             "so the model gets a precise fix list, not “try again”.</p>", "advanced"), cls="w64")
            + row(card("Pitfalls", ol([
                "Passing <code>dict</code> around instead of a model: errors surface three functions later as KeyError.",
                "Mixing v1 (<code>.dict()</code>, <code>parse_obj</code>) and v2 (<code>model_dump</code>, <code>model_validate</code>).",
                "<code>json.loads</code> then <code>model_validate</code>: use <code>model_validate_json</code> (one pass, faster).",
                "Trusting a strict schema to enforce meaning: it enforces shape only.",
                "Unbounded <code>str</code> fields: add <code>max_length</code> so a runaway answer fails fast."]), "advanced"),
                  card("Interview check", ul([
                      "Why validate model output at runtime when you already have type hints?",
                      "JSON mode vs strict schema vs tool calling: what does each guarantee?",
                      "Design a repair loop. When do you stop retrying?",
                      "How does Pydantic connect to function calling? (<code>model_json_schema()</code> → tool <code>parameters</code>)"]),
                       "expert")))
    return page("py-pyd2", 1, "CHAPTER 1 · PYTHON · PYDANTIC · PART 2 OF 2", "Structured output and repair", "Pydantic 2.x · pydantic-settings", body)


def bp1():
    spec = tbl([
        ["{x:<10}", "left-align in 10 chars", "{x:>10}", "right-align"],
        ["{x:^10}", "centre", "{x:*^10}", "centre, pad with *"],
        ["{n:,}", "1,234,567", "{n:_}", "1_234_567"],
        ["{f:.2f}", "fixed 2 dp", "{f:10.1f}", "width 10, 1 dp"],
        ["{p:.1%}", "0.4567 → 45.7%", "{f:.2e}", "scientific"],
        ["{i:05d}", "zero-pad to 5", "{i:#x}", "hex 0xff"],
        ["{d:%Y-%m-%d}", "datetime format", "{s!r}", "repr: shows quotes, \\n"],
        ["{x=}", "x=… (debug)", "{x:>{w}}", "width from a variable"],
    ], head=["Spec", "Result", "Spec", "Result"])
    falsy = tbl([
        ["None", "False", "missing / null"],
        ['"" and "  "', "False / <b>True</b>", "blank text is truthy: use <code>.strip()</code>"],
        ["[] {}", "False", "empty list / dict"],
        ["0 and 0.0", "False", "valid numbers that are falsy!"],
    ], head=["Value", "bool()", "Note"])
    body = (row(card("f-strings: format spec cheat sheet", spec
                     + "<p class='note'>Pattern: <code>{value!conversion:fill align sign width , .precision type}</code>.</p>", "basic"),
                card("Every line below was asserted", code("c04_practices.py", "fstrings"), "basic", tested=True), cls="w46")
            + row(card("Real output", raw("""gpt-x     |    1234.6 ms|
  gpt-x   |   1,234,567|
4.32e-03 | 0.0043 | 45.7%
1_234_567 | 0xff | 005
2026-01-09 14:05 UTC
"o'neil" model='gpt-x' ms=1235
         col
{literal braces} 1234k""", out=True), "basic"),
                  card("Aligned tables from data widths", code("c04_practices.py", "table")
                       + raw("""model          tokens       usd
-------------------------------
small           1,200    0.0012
large-model    98,000    1.5000""", out=True), "core", tested=True))
            + row(card("Null and empty checks on API data", code("c04_practices.py", "empty")
                       + "<p class='note'><code>payload.get('usage') or {}</code> covers both a <b>missing key</b> and an explicit "
                         "<code>null</code>; <code>.get('usage', {})</code> does not cover null.</p>", "core", tested=True),
                  col(card("Truthiness traps", falsy
                           + "<p class='note'>Check <code>if x is None</code> when 0 or \"\" are valid values; "
                             "use <code>if not items</code> only when empty means “nothing to do”.</p>", "core"),
                      card("Logging: let the logger format", raw('# lazy: formats only if INFO is enabled\nlog.info("call %s took %.2fs", model, dt)\n# eager: builds the string even when INFO is off\nlog.info(f"call {model} took {dt:.2f}s")'),
                           "core")), cls="w64"))
    return page("py-bp1", 1, "CHAPTER 1 · PYTHON · BEST PRACTICES · PART 1 OF 2", "Formatting and empty data", "f-strings · None · empty", body)


def bp2():
    flowchart = flow([("try", "the risky call"), ("except", "expected errors only"), ("else", "success path"), ("finally", "always: close, metrics")], hi=(3,))
    rules = tbl([
        ["Secrets", "env vars / secret manager via Settings; <code>SecretStr</code>; never in code, logs or prompts"],
        ["Timeouts", "on every network call and every <code>await</code> that can hang"],
        ["max_tokens", "always set; it bounds cost, latency and runaway loops"],
        ["Retries", "only transient errors; exponential backoff + jitter; cap attempts"],
        ["Idempotency", "retry only operations safe to repeat; use idempotency keys for writes"],
        ["Validation", "Pydantic at every boundary: API in, model out, tool args"],
        ["Clients", "one shared <code>AsyncClient</code>; closed on shutdown (<code>async with</code>)"],
        ["Loops", "every agent loop has a step limit and a cost budget"],
        ["Logging", "structured, with request ID, model, tokens, latency; no keys, no raw PII"],
        ["Tests", "<code>httpx.MockTransport</code> / fake LLMs for unit tests; real models in nightly evals"],
        ["Determinism", "temperature 0 is not a guarantee: assert on structure, not exact text"],
    ])
    dodont = tbl([
        ["<code>async with httpx.AsyncClient()</code> at start-up", "<code>httpx.post()</code> inside a loop"],
        ["<code>asyncio.timeout(30)</code>", "waiting forever on a stream"],
        ["<code>TaskGroup</code> + Semaphore", "<code>[await f(x) for x in xs]</code> for independent calls"],
        ["<code>except* RateLimitError</code>", "<code>except Exception: pass</code>"],
        ["<code>model_validate_json(raw)</code>", "<code>eval(raw)</code> or regex-parsing JSON"],
        ["<code>enc.encode(t, disallowed_special=())</code>", "letting user text inject special tokens"],
    ], head=["Do", "Instead of"], key=False)
    body = (row(card("try / except / else / finally", flowchart + code("c04_practices.py", "tryblocks")
                     + "<p class='note'>Tested: a TimeoutError returns <code>None</code>; a ZeroDivisionError is logged <b>and re-raised</b>; "
                       "<code>finally</code> records the duration in every case.</p>", "core", tested=True),
                card("When to use which block", ul([
                    "<b>except</b>: only the errors you can handle <i>here</i>. Narrow types first.",
                    "<b>else</b>: code that should run only on success, kept out of the <code>try</code> so its own errors are not mis-caught.",
                    "<b>finally</b>: release resources, record metrics, close streams. Runs on return, exception and cancellation.",
                    "<b>raise … from e</b>: wrap a low-level error in a domain error, keeping the cause.",
                    "<b>Context managers</b> (<code>with</code>, <code>async with</code>) are <code>finally</code> you cannot forget.",
                    "Never <code>return</code> inside <code>finally</code>: it silently swallows the exception."]), "core"), cls="w64")
            + row(card("Production golden rules", rules, "advanced"),
                  card("Do this, not that", dodont, "advanced"))
            + card("Checklist before you ship an LLM call", '<div class="grid2">' + "".join(
                f"<div>☐ {x}</div>" for x in [
                    "timeout set (connect + read)", "max_tokens set", "retries only on 408/429/5xx", "Retry-After honoured",
                    "empty / None content handled", "finish_reason checked", "output validated with Pydantic", "repair loop capped",
                    "usage tokens logged", "no secrets in logs", "step limit on loops", "unit test with a mocked transport"]) + "</div>", "expert"))
    return page("py-bp2", 1, "CHAPTER 1 · PYTHON · BEST PRACTICES · PART 2 OF 2", "Errors and production habits", "try · finally · golden rules", body)


def pages():
    return [uvpage(), async1(), async2(), http1(), http2(), pyd1(), pyd2(), bp1(), bp2()]
