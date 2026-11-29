from kit import card, code, col, flow, mm, ol, page, raw, ref, row, tbl, ul

V = " <span class='vf'>verify</span>"


# ------------------------------------------------------------------ Chapter 1: end to end
def e2e1():
    body = (mm("one program that uses every idea in this chapter: settings, a shared client, a rate limiter, retries, "
               "streaming, validation with repair and logging. Three pages: setup, the call, a real run with tests.")
            + row(card("Settings and the output contract", code("c14_client.py", "settings"), "core", tested=True),
                  card("Run it for real", ul([
                      "Install Ollama, then <code>ollama pull qwen3:4b</code>",
                      "<code>APP_BASE_URL=http://localhost:11434/v1</code> (the default)",
                      "Any OpenAI-compatible server works: set <code>APP_BASE_URL</code>, <code>APP_MODEL</code>, <code>APP_API_KEY</code>",
]), "basic"), cls="w64")
            + row(card("A token-bucket rate limiter", code("c14_client.py", "bucket"), "core", tested=True),
                  card("Why a bucket", "<p>Retries react to 429s after the fact; a bucket <b>prevents</b> them by spacing "
                       "requests to the provider's rate. <code>burst</code> allows a short spike, <code>rate</code> sets the "
                       "long-run pace.</p><p class='note'>Tested: 5 calls at 20/s with burst 1 take ≥ 0.2 s.</p>", "core"), cls="w64")
            + row(card("One shared client, bounded concurrency", code("c14_client.py", "client_init"), "core", tested=True),
                  card("What each piece protects you from", tbl([
                      ["Settings", "hard-coded keys " + ref("py-pyd2")],
                      ["Shared client", "a handshake per call " + ref("py-http1")],
                      ["Semaphore", "too many in flight " + ref("py-async1")],
                      ["Token bucket", "rate limits (429)"],
                  ]), "basic"), cls="w64"))
    return page("py-e2e1", 1, "CHAPTER 1 · PYTHON · END TO END · 1 OF 3", "A real LLM client: setup",
                "settings · rate limit · shared client", body)


def e2e2():
    body = (card("Streaming with retries, TTFT and usage (a method of LLMClient)", code("c14_client.py", "stream"), "advanced", tested=True)
            + row(card("Validate, repair once (a method of LLMClient)", code("c14_client.py", "ticket"), "core", tested=True),
                  card("Real models add noise: clean first", code("c14_client.py", "clean")
                       + "<p class='note'>Some servers inline reasoning as <code>&lt;think&gt;</code> text or wrap JSON in "
                         "Markdown fences. Ollama puts thinking in a separate field" + V + ", but clean anyway.</p>",
                       "core", tested=True), cls="w55"))
    return page("py-e2e2", 1, "CHAPTER 1 · PYTHON · END TO END · 2 OF 3", "A real LLM client: the call",
                "stream · retry · validate", body)


def e2e3():
    run = raw("""WARNING status=429 retry_in=0.0s
INFO {"event": "llm_call", "ttft_s": 0.053, "total_s": 0.085,
      "attempts": 1, "prompt_tokens": 42, "completion_tokens": 4}
INFO {"event": "llm_call", "ttft_s": 0.052, "total_s": 0.114,
      "attempts": 2, "prompt_tokens": 42, "completion_tokens": 12}
INFO {"event": "llm_call", "ttft_s": 0.053, "total_s": 0.114,
      "attempts": 1, "prompt_tokens": 42, "completion_tokens": 11}
{"label":"billing","summary":"Double charge"}
{"label":"bug","summary":"PDF upload crash"}""", out=True)
    pyt = raw("""$ pytest -q test_c14_client.py
.....                         [100%]
5 passed in 1.66s""", out=True)
    body = (row(card("Run many requests concurrently", code("c14_client.py", "main")
                     + "<p class='note'><code>finally</code> closes the client even when a task fails.</p>", "core", tested=True),
                card("The test suite", pyt + ul([
                    "valid ticket on first try",
                    "503 then success (retry)",
                    "connection refused then success",
                    "token bucket pacing",
                    "end to end over HTTP"]), "core", tested=True), cls="w64")
            + row(card("A real run, over real HTTP", run, "advanced", tested=True),
                  card("How to read it", "<p>The server streams SSE, answers the first request with 429 and returns one "
                       "invalid reply. So: one retry (<code>attempts: 2</code>), one 4-token invalid answer repaired by a third "
                       "call, TTFT ≈ 0.05 s, usage logged per call. Ship these JSON lines to your log store " + ref("choose")
                       + ".</p>", "basic"), cls="w64")
            + card("Testing LLM code with pytest: no network, no model, no cost", code("test_c14_client.py", "pytest_mock")
                   + "<p class='note'><code>httpx.MockTransport</code> fakes the provider, so tests are fast and deterministic. Keep "
                     f"real-model checks for the nightly golden-set run {ref('evals')}.</p>", "advanced", tested=True))
    return page("py-e2e3", 1, "CHAPTER 1 · PYTHON · END TO END · 3 OF 3", "A real LLM client: run and test",
                "concurrency · logs · pytest", body)


# ------------------------------------------------------------------ Chapter 5: reasoning & multimodal
def reason():
    when = tbl([
        ["Multi-step maths, code, planning, tricky tool sequences", "<span class='ok'>yes</span>", "accuracy gain is largest here"],
        ["Extraction, classification, short answers", "<span class='no'>no</span>", "pays for thinking it doesn't need"],
        ["Latency-critical chat turns", "<span class='no'>usually no</span>", "thinking delays the first visible token"],
        ["Agent planner step; fast model executes", "<span class='ok'>yes</span>", "think once, act cheaply many times"],
        ["Judging or grading other outputs", "<span class='ok'>often</span>", "careful comparison benefits from thinking " + ref("evals")],
        ["High-volume routing or tagging", "<span class='no'>no</span>", "a small model is cheaper and fast enough"],
    ], head=["Task", "Reasoning model?", "Why"], key=False)
    prompt = tbl([
        ["“Think step by step”", "built in; adding it rarely helps and can hurt"],
        ["Few-shot worked reasoning", "often unnecessary; give the goal, constraints and success criteria"],
        ["Temperature tweaks", "may be fixed or ignored by the provider"],
        ["Effort / thinking budget", "the real knob: low for easy, high for hard (names differ by provider)"],
        ["Reading the thinking", "often hidden or summarised; don't depend on its exact form"],
    ], head=["Habit from chat models", "With reasoning models"])
    body = (mm("RLVR produced models that <b>think before answering</b> " + ref("dpo") + ": they generate a long hidden chain of "
               "reasoning tokens, then the answer. That buys accuracy on hard problems and costs output tokens, money and time.")
            + row(card("Thinking tokens are output tokens", code("c17_reasoning.py", "cost")
                       + raw("$0.0075 vs $0.0675 · 5.2s vs 71.9s", out=True)
                       + "<p class='note'>Same question; 4,000 hidden thinking tokens make it 9× the price and far slower. "
                         "Illustrative prices and speeds; check your provider. <span class='vf'>verify</span></p>", "core", tested=True),
                  card("When to use one", when, "core"), cls="w64")
            + row(card("Prompting them differently", prompt, "advanced"),
                  card("Budgets in an agent", ul([
                      "Names differ: <code>reasoning_effort</code> (OpenAI-style, also Ollama), thinking budgets elsewhere <span class='vf'>verify</span>",
                      "Set <code>max_tokens</code> high enough for thinking <b>plus</b> the answer, or the answer is cut off",
                      "Log thinking tokens separately in <code>usage</code> to see where cost goes " + ref("choose"),
                      "Cap effort per step; route only hard steps to the reasoning model",
                      "Stream: show progress while it thinks",
                      "Set a wall-clock timeout per step; fall back to a fast model when it expires",
                      "Never feed hidden thinking back as instructions; keep only the final answer"]), "advanced"))
            + card("Scenario · the planner and the workers", "<p>A travel agent must book flights, hotel and a car within a "
                   "budget. A reasoning model writes the plan once (which tools, in what order, what to check); a fast, cheap model "
                   "runs each tool step. Result: the accuracy of the reasoning model where it matters, at a fraction of the cost "
                   "and latency of using it for every step. Compare both setups on the golden set " + ref("evals") + ".</p>", "basic")
            + row(card("Beyond text: multimodal input", "<p>Images (and audio) become tokens too: a vision encoder cuts an "
                       "image into patches and turns each into an embedding the LLM attends to, like word tokens. A single image "
                       "can cost hundreds to a few thousand tokens depending on resolution, so it counts against the context "
                       f"window and the bill like text {ref('tok2')}.</p>", "basic"),
                  card("Interview check", ul([
                      "Why are reasoning models slower and pricier on the same question?",
                      "Which agent steps deserve a reasoning model?",
                      "Why does “think step by step” matter less for them?",
                      "How does an image become something a transformer can attend to?"]), "expert")))
    return page("reason", 5, "CHAPTER 5 · TRAINING · IN PRACTICE", "Reasoning and multimodal models",
                "thinking tokens · budgets · images as tokens", body)


# ------------------------------------------------------------------ Chapter 6: constrained decoding, memory
def constrain():
    body = (mm("“strict” structured output is not the model being careful. At every step the server <b>masks out</b> tokens "
               "that would break the schema, then samples from what is left " + ref("samp") + ". Tool definitions reach the "
               "model the same way everything does: as text in the chat template " + ref("sft") + ".")
            + row(card("A toy constrained decoder", code("c15_constrained.py", "vocab") + code("c15_constrained.py", "mask")
                       + raw("unconstrained: hellohellohellohellohello\nconstrained:   billing", out=True), "core", tested=True),
                  col(card("How real systems do it", ul([
                      "The JSON Schema is compiled into a grammar or state machine",
                      "Each step, the state machine lists which tokens are legal; the rest get −∞",
                      "Libraries: Outlines, XGrammar, llguidance <span class='vf'>verify</span>; providers run the same idea behind a “strict” flag",
                      "Cost: a little decode overhead; schemas may need to be compiled first"]), "core"),
                      card("What it does not guarantee", ul([
                          "Shape, not truth: a valid label can still be the wrong label",
                          "Forced into a format, a model can produce worse content than if left free",
                          f"So: still validate business rules and evaluate {ref('evals')}"]), "advanced")), cls="w64")
            + row(card("How tool definitions reach the model", code("c15_constrained.py", "tools_tpl")
                       + "<p class='note'>Illustrative template; each model family has its own. Tool schemas sit in the system "
                         "part, so they cost tokens on every call and belong in the cached prefix " + ref("kv") + ".</p>",
                       "advanced", tested=True),
                  card("Tool-calling options you will meet", tbl([
                      ["tool_choice: auto", "model decides: answer or call"],
                      ["tool_choice: required", "must call some tool"],
                      ["tool_choice: a named tool", "must call that one (forced extraction)"],
                      ["tool_choice: none", "tools visible, calls disabled"],
                      ["parallel tool calls", "several calls in one turn: run them concurrently " + ref("py-async1")],
                  ]) + "<p class='note'>OpenAI-style names; other providers use similar options.</p>", "core"), cls="w64"))
    return page("constrain", 6, "CHAPTER 6 · STEERING · UNDER THE HOOD", "Inside strict JSON and tool calls",
                "constrained decoding · tool templates", body)


def mcp_page():
    prims = tbl([
        ["Tools", "functions the model may call", "<code>get_order(order_id)</code>"],
        ["Resources", "data the app can read into context", "<code>policy://refunds</code>"],
        ["Prompts", "reusable templates the user picks", "“summarise this ticket”"],
    ], head=["Server offers", "What it is", "Example"])
    body = (mm("tool calling " + ref("struct") + " needs every app to rewrite every tool. The <b>Model Context Protocol</b> "
               "standardises the plug: a server exposes tools and data once; any MCP-capable agent can use them. The model "
               "never sees MCP: your client turns MCP tools into ordinary tool schemas.")
            + row(card("A server in a dozen lines", code("c18_mcp.py", "server")
                       + "<p class='note'>The tool's JSON Schema is generated from the type hints and the docstring becomes "
                         "its description: write it for the model.</p>", "core", tested=True),
                  col(card("What a server can offer", prims, "basic"),
                      card("How it travels", ul([
                          "JSON-RPC 2.0 messages: <code>tools/list</code>, <code>tools/call</code>, <code>resources/read</code>",
                          "<b>stdio</b>: the client launches the server as a subprocess (local tools)",
                          "<b>Streamable HTTP</b>: a remote server at one URL, behind normal auth",
                          "The 2026-07-28 revision made the core stateless: each request carries its version and "
                          "capabilities, so any instance behind a load balancer can answer" + V]), "core")), cls="w64")
            + row(card("A client: MCP tools → your agent loop", code("c18_mcp.py", "client")
                       + raw("""['get_order']
['order_id']
False {"status": "shipped", "eta": "2026-12-02"}""", out=True)
                       + "<p class='note'>Real run: the client spawned the server over stdio. Feed <code>to_openai_tool</code> "
                         "output to the model, and send each tool call to <code>client.call_tool</code> inside the agent loop "
                         + ref("rag") + ". Tested in-process too: missing arguments come back as <code>is_error</code>.</p>",
                       "advanced", tested=True),
                  col(card("Security: an MCP server is code and text you did not write", ul([
                      "Tool descriptions and results reach the model: both can carry injections " + ref("inj"),
                      "Install servers like dependencies: pin versions, review, least privilege",
                      "Keep approvals for actions in <b>your</b> client, not the server " + ref("inj"),
                      "Remote servers: OAuth, and scope tokens per server",
                      "Several servers can expose the same tool name: prefix names per server",
                      "Many servers = many tool schemas in every prompt: load only what the task needs " + ref("ctx")]), "advanced"),
                      card("Interview check", ul([
                          "What problem does MCP solve that function calling alone does not?",
                          "Tools vs resources vs prompts?",
                          "Why can a malicious MCP server attack your agent?"]), "expert")), cls="w64"))
    return page("mcp", 6, "CHAPTER 6 · STEERING · TOOLS AT SCALE", "MCP: one tool server, any agent",
                "server · client · transports · risks", body)


def memory():
    kinds = tbl([
        ["Working context", "the messages sent this call", "the budget below"],
        ["Conversation summary", "older turns compressed into a note", "<code>fit_history</code>"],
        ["Scratchpad / state", "plan, step results, IDs, kept by your code", "a Pydantic model in the orchestrator"],
        ["Long-term memory", "facts about the user or past sessions", "a store you <b>retrieve</b> from: RAG over memory"],
    ], head=["Kind", "What it holds", "Where it lives"])
    body = (mm("the model is stateless; “memory” is what your code chooses to resend " + ref("infer") + ". Long agent runs "
               "outgrow the context window, so you budget it: keep the stable prefix, keep recent turns verbatim, summarise "
               "the rest, and shorten tool results.")
            + row(card("Fit a conversation into a token budget", code("c16_memory.py", "fit")
                       + "<p class='note'>Tested on 60 messages with a 1,500-token budget: the system prompt stays first, the newest "
                         "turns are kept, the dropped ones become one summary note, and the total fits.</p>", "core", tested=True),
                  card("Rules that keep agents sane", ul([
                      "System prompt and tools first and unchanged: the cache keeps working " + ref("kv"),
                      "Never split a tool call from its result",
                      "Summarise with a cheap model; keep IDs, numbers and decisions verbatim",
                      "Put state in code, not in prose the model must re-read",
                      "Re-run the golden set when you change the memory policy " + ref("evals")]), "advanced"), cls="w64")
            + row(card("Shorten tool results", code("c16_memory.py", "shorten"), "core", tested=True),
                  card("Scenario · the forgetful support agent", "<p>After 40 turns the agent forgets the order number given at "
                       "the start. Fix: store <code>order_id</code> in the orchestrator's state and inject it every turn; let the "
                       "summary drop chit-chat, not identifiers.</p>", "basic"), cls="w64")
            + row(card("Four kinds of memory", kinds, "core"),
                  card("Long-term memory is retrieval", "<p>Facts that must survive across sessions (the user's plan, past "
                       "tickets, preferences) go to a store; each turn you <b>retrieve</b> the few that matter and put them in the "
                       "context. That is RAG with your own notes as the corpus " + ref("rag") + ". Write rules matter as much as "
                       "read rules: save only confirmed facts, with a source and a date.</p>", "advanced"), cls="w64")
            + row(card("Interview check", ul([
                      "How do you keep a long agent conversation inside the context window?",
                      "What belongs in summaries and what in structured state?",
                      "Why can trimming history break prompt caching, and how do you avoid it?"]), "expert")))
    return page("memory", 6, "CHAPTER 6 · STEERING · MEMORY", "Memory and context across many turns",
                "budget · summarise · state", body)


# ------------------------------------------------------------------ answers appendix
ANS = [
    ("Python plumbing", [
        ("gather vs TaskGroup on failure", "gather raises the first error but leaves siblings running (unless "
         "return_exceptions); TaskGroup cancels the siblings and raises an ExceptionGroup.", "py-async2"),
        ("Which errors to retry; why jitter", "408/409/429/5xx and network errors, with exponential backoff and Retry-After. "
         "Never 400/401/403/422. Jitter stops many clients retrying in lockstep.", "py-http1"),
        ("Why validate at runtime", "Type hints are static; model output arrives at runtime and can be wrong. Validation "
         "turns bad output into precise errors you can repair or reject.", "py-pyd2"),
        ("Reading a completion safely", "Check status, non-empty choices, finish_reason (length, content_filter, "
         "tool_calls) and content that may be None or blank.", "py-http2"),
    ]),
    ("Tokens & embeddings", [
        ("Why sub-words", "Words explode the vocabulary and fail on new words; characters make sequences too long. "
         "Sub-words keep both small, with no unknown tokens.", "tok1"),
        ("Counting letters", "The model sees tokens like str·aw·berry, not letters; give it a tool or code.", "tok2"),
        ("Why Hindi costs more", "Tokenizers trained mostly on English split other scripts into more tokens; newer "
         "vocabularies help. Budget per language.", "tok2"),
        ("Token vs sentence embeddings", "Token embeddings are the LLM's input layer, one per token; sentence embeddings "
         "come from a separate model, one per text. RAG uses the second.", "emb"),
        ("Position and RoPE", "Attention ignores order; RoPE rotates Q and K so scores depend on relative distance.", "emb"),
    ]),
    ("Transformer", [
        ("Q, K, V in plain words", "Query: what I need. Key: what I offer. Value: what I pass on if chosen.", "attn"),
        ("Why ÷ √d_k", "Dot products grow with dimension; scaling keeps softmax from going one-hot and gradients alive.", "attn"),
        ("Why O(n²)", "Every token scores every earlier token: an n × n matrix per head per layer.", "attn"),
        ("GQA", "Query heads share fewer K/V heads: a much smaller KV cache for little quality loss.", "block"),
        ("FFN vs attention", "Attention mixes across tokens; the FFN transforms each token and holds most parameters.", "block"),
    ]),
    ("Inference", [
        ("Prefill vs decode", "Prefill processes the prompt in parallel: compute-bound, sets TTFT. Decode adds one token "
         "per pass, reloading weights and KV: memory-bound, sets tokens/s.", "infer"),
        ("KV cache size", "2 × layers × kv_heads × head_dim × tokens × bytes; 32 · 8 · 128 at 32k fp16 ≈ 4 GiB.", "kv"),
        ("Edit at the start kills caching", "Caches match the prefix from token 0; every later K/V depends on earlier "
         "tokens, so one change invalidates the rest.", "kv"),
        ("Temperature, top-p, min-p", "T reshapes the distribution; top-p keeps the smallest set reaching p; min-p keeps "
         "tokens above a fraction of the top one.", "samp"),
        ("Why T = 0 varies", "Batching changes floating-point sums, MoE routing differs, models get updated.", "ctx"),
        ("When more context doesn't help", "When the middle gets lost, cost and latency rise, and better retrieval would "
         "do more.", "ctx"),
    ]),
    ("Training", [
        ("Base model to assistant", "Pretraining (knowledge) → SFT (format) → RLHF/DPO (judgment) → RLVR (reasoning). "
         "Same architecture; only data and loss change.", "dpo"),
        ("Why hallucinate", "The loss rewards plausible continuation and never “I don't know”.", "pre"),
        ("What SFT changes; LIMA", "Format and turn-taking, not knowledge; ≈1,000 excellent examples can be enough.", "sft"),
        ("Comparisons; reward hacking", "Judging beats writing at scale. The policy then games the proxy: sycophancy, "
         "verbosity, confident tone.", "rlhf"),
        ("RLHF vs DPO vs RLVR", "RLHF: reward model + PPO. DPO: direct loss on preference pairs. RLVR: rewards from "
         "automatic checkers.", "dpo"),
        ("When a reasoning model", "Multi-step maths, code, planning; not extraction or latency-critical turns.", "reason"),
    ]),
    ("Steering, safety, shipping", [
        ("Hierarchy is not security", "It is a trained habit over one token stream; text can still pose as instructions.", "sys"),
        ("How ICL works", "Attention copies the pattern of the examples inside one forward pass; weights don't change.", "icl"),
        ("Tool-call round trip", "Tools as schemas → model returns name + JSON args → validate → run → send result → "
         "call the model again.", "struct"),
        ("Why MCP", "Write a tool server once, use it from any agent; the client maps MCP tools to tool schemas.", "mcp"),
        ("How strict JSON works", "Constrained decoding masks tokens that would break the schema at each step.", "constrain"),
        ("Long conversations", "Stable prefix, recent turns verbatim, summary of the rest, state in code.", "memory"),
        ("Why injection works; email agent", "One stream + trained helpfulness. Least privilege, allow-lists, human "
         "approval for sending, break the lethal trifecta.", "inj"),
        ("Fine-tune vs RAG; LoRA", "RAG for facts, fine-tuning for stable behaviour at volume. LoRA trains small "
         "adapters, not all weights.", "ladder"),
        ("Golden dataset", "Real inputs with expected results, versioned, never used as examples or training data.", "ladder"),
        ("Free-text evals; judge bias", "Rubric-based LLM judge with position swap, a different model family, and "
         "human calibration.", "evals"),
        ("Cut cost 10×; what to log", "Route to small models, cache, batch, shorter outputs. Log IDs, prompt version, "
         "model, tokens, latency, cost, outcome.", "choose"),
    ]),
]

ANS_CSS = """
.ans { columns: 2; column-gap: 4mm; }
.ans .grp { break-inside: avoid-column; margin-bottom: 2mm; }
.ans h4 { margin: 0 0 1mm; font-size: 8.4pt; color: #1e1b4b; border-bottom: 1pt solid #c7cbe8; padding-bottom: .6mm; }
.ans .qa { break-inside: avoid; margin: 0 0 1.4mm; font-size: 7.2pt; }
.ans .qa b { display:block; font-size: 7.3pt; color:#1e1b4b; }
"""


def answers(part: int):
    groups = ANS[:3] if part == 1 else ANS[3:]
    html = '<div class="ans">'
    for title, items in groups:
        html += f'<div class="grp"><h4>{title}</h4>'
        for q, a, pid in items:
            html += f'<div class="qa"><b>{q}</b>{a} {ref(pid)}</div>'
        html += "</div>"
    html += "</div>"
    body = card("Short model answers: say them aloud, then read the page for depth", html, "expert", "fill")
    return page(f"answers{part}", None, "SUMMARY · ANSWER KEY", f"Interview answers, part {part} of 2",
                "two lines each · page links for depth", body, num="✓")


EXTRA_CSS = ANS_CSS + """
span.vf { display:inline !important; width:auto !important; margin:0 !important; float:none !important;
  font-size:.74em !important; font-weight:700; color:#92400e !important; background:#fef3c7 !important;
  border:.5pt solid #f59e0b; border-radius:1mm; padding:0 .8mm !important; white-space:nowrap; }
"""


def pages():
    return [e2e1(), e2e2(), e2e3(), reason(), constrain(), mcp_page(), memory(), answers(1), answers(2)]
