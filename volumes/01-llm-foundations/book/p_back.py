from kit import CHAPTERS, LOGO, card, page, ref, row, tbl, ul


def pitfalls():
    def box(n, items):
        name, c, _, _ = CHAPTERS[n]
        lis = "".join(f'<li><span class="no">✗</span> {a}<br><span class="ok">✓</span> {b}</li>' for a, b in items)
        return card(f"{n} · {name}", f'<ul class="pf">{lis}</ul>')
    body = (row(box(1, [("A new client or event loop per request", "one shared AsyncClient, one loop, closed at shutdown"),
                        ("No timeout, no max_tokens", "both on every call"),
                        ("Retrying 4xx, swallowing CancelledError", "retry 408/429/5xx with jitter; always re-raise cancel"),
                        ("Trusting content to be a non-empty string", "check choices, finish_reason, None and blanks")]),
                box(2, [("Counting characters for budgets", "count with the model's own tokenizer"),
                        ("Letting user text produce special tokens", "<code>disallowed_special=()</code>"),
                        ("Comparing vectors from two embedding models", "one model per index; re-embed on change"),
                        ("Assuming non-English costs the same", "measure; budget per language")]))
            + row(box(3, [("Thinking attention sees the future", "causal mask: only earlier tokens"),
                          ("Ignoring O(n²) cost", "shorter, curated context"),
                          ("Treating heads as interpretable rules", "they are learned, overlapping features")]),
                  box(4, [("Dynamic text at the top of the prompt", "stable prefix first: caching works"),
                          ("Expecting T=0 to be identical every time", "seed, pinned versions, structural tests"),
                          ("Raising temperature for “creativity” in tool calls", "T ≤ 0.2 + schemas for actions"),
                          ("Dumping whole documents in context", "retrieve a few relevant chunks")]))
            + row(box(5, [("Asking the model for facts from memory", "the model reasons; tools and retrieval supply facts"),
                          ("More SFT data to fix judgment", "preferences (RLHF/DPO) teach judgment"),
                          ("Trusting sycophantic agreement", "design prompts and evals that reward honest pushback")]),
                  box(6, [("System prompt treated as a security boundary", "code-level checks, least privilege, approvals"),
                          ("Fine-tuning to add facts", "RAG for facts; fine-tune for stable behaviour"),
                          ("Unbounded agent loops", "step limit + cost budget + logging"),
                          ("Trusting retrieved text", "wrap it, validate actions, keep the trifecta broken")]))
            + card("The golden rules in one line each", '<div class="grid2">' + "".join(f"<div><b>{i + 1}.</b> {t}</div>" for i, t in enumerate([
                "An LLM is a stateless function: you control only context and sampling.",
                "Validate everything that crosses a boundary.",
                "Timeouts, max_tokens and step limits on everything.",
                "Count tokens with the right tokenizer.",
                "Output tokens drive latency and cost.",
                "Stable prefix first; variable content last.",
                "The model is the reasoner, not the database.",
                "Cheapest rung first: prompt → few-shot → RAG → fine-tune.",
                "Every piece of retrieved text is untrusted.",
                "Test on structure and behaviour, not exact strings."])) + "</div>", "expert"))
    return page("pitfalls", None, "CHAPTERS 1–6 · SUMMARY", "Pitfalls and golden rules", "✗ instead of ✓", body, num="!")


def cheat():
    t = tbl([
        ["asyncio", "switch only at await; TaskGroup + Semaphore + timeout; never swallow CancelledError", "py-async1"],
        ["httpx", "one client; 4 timeouts; retry 408/429/5xx with jitter; SSE: data: lines until [DONE]", "py-http1"],
        ["Pydantic", "validate at edges; model_validate_json; discriminated unions; schema → tools", "py-pyd1"],
        ["LLM client", "settings · shared client · token bucket · retry · stream · repair once · mock tests", "py-e2e1"],
        ["f-strings", "{x:>10} {n:,} {p:.1%} {f:.2e} {d:%Y-%m-%d} {x=} {s!r}", "py-bp1"],
        ["Empty data", "payload.get('k') or {}; if not items; s is None or not s.strip()", "py-bp1"],
        ["Tokens", "byte-level BPE; ≈4 chars/token in English; non-English costs more", "tok1"],
        ["Embeddings", "row lookup; cosine = a·b / |a||b|; token vs sentence embeddings", "emb"],
        ["Position", "attention is order-blind; RoPE rotates Q and K: relative distance", "emb"],
        ["Attention", "softmax(QKᵀ/√d_k + M)·V; O(n²) in length; causal mask", "attn"],
        ["Block", "x + Attn(Norm x); x + FFN(Norm x); × N; GQA shares K/V", "block"],
        ["Inference", "prefill = TTFT, compute-bound; decode = tokens/s, memory-bound", "infer"],
        ["KV cache", "2 · L · kv_heads · d_head · seq · bytes; 8B fp16 ≈ 128 KiB/token", "kv"],
        ["Prompt cache", "prefix match from token 0: stable first, variable last", "kv"],
        ["Sampling", "T sharpens/flattens; top-p adapts; min-p robust; T=0 not guaranteed identical", "samp"],
        ["Context", "a budget: system + tools + history + docs + reserved output", "ctx"],
        ["Pretraining", "next-token CE on ≈15T tokens; knowledge; hallucination built in", "pre"],
        ["SFT", "CE on answer tokens only; format; chat template = one stream; LIMA", "sft"],
        ["RLHF", "rankings → reward model → PPO with KL leash; watch reward hacking", "rlhf"],
        ["DPO · RLVR", "DPO: no RM/RL loop. RLVR: checkable rewards → reasoning models", "dpo"],
        ["Reasoning", "thinking = output tokens; use for hard multi-step; budget effort; no CoT prompt", "reason"],
        ["System prompt", "role · rules · tools · guardrails · format; hierarchy is trained, not enforced", "sys"],
        ["ICL", "examples teach format and label set; weights unchanged", "icl"],
        ["Tool calling", "schema in, name + JSON args out; validate, run, return result", "struct"],
        ["Strict JSON", "constrained decoding masks illegal tokens; shape, not truth", "constrain"],
        ["Memory", "stable prefix · recent turns · summary · state in code · retrieve long-term", "memory"],
        ["Injection", "one token stream; break the lethal trifecta; code-level checks win", "inj"],
        ["Adaptation", "prompt → few-shot → RAG → tools → fine-tune (LoRA)", "ladder"],
        ["Golden set", "real inputs + expected results; score every change; never train on it", "ladder"],
        ["Evals", "metric per job; report by tag; LLM judge with position swap", "evals"],
        ["Ship", "pick on your evals; route, cache, batch; log every call; guard PII", "choose"],
        ["MCP", "one server, any agent: tools · resources · prompts over JSON-RPC; stdio or HTTP", "mcp"],
        ["RAG", "chunk → embed → retrieve → prompt with citations; chunks are untrusted", "rag"],
    ], head=["Topic", "Remember this", "Page"])
    import re
    t = re.sub(r"<td>([\w-]+)</td></tr>", lambda m: f"<td>{ref(m.group(1))}</td></tr>", t)
    body = card("Everything on one page", t, "expert", "fill")
    return page("cheat", None, "SUMMARY", "One-page cheat sheet", "tear out · pin up", body, num="≡")


def qbank():
    groups = [
        ("Python plumbing", [("What happens to sibling tasks when one fails in gather vs TaskGroup?", "py-async2"),
                             ("Which HTTP errors do you retry, and why jitter?", "py-http1"),
                             ("Why validate model output at runtime?", "py-pyd2"),
                             ("How do you safely read text out of a chat completion?", "py-http2")]),
        ("Tokens and embeddings", [("Why sub-word tokens?", "tok1"), ("Why can't an LLM count letters reliably?", "tok2"),
                                   ("Why does the same text cost more in Hindi?", "tok2"),
                                   ("Token vs sentence embeddings: which does RAG use?", "emb"),
                                   ("Why is positional information needed? What does RoPE add?", "emb")]),
        ("Transformer", [("Explain Q, K, V in plain words.", "attn"), ("Why divide by √d_k?", "attn"),
                         ("Why is attention O(n²)?", "attn"), ("What is GQA and why is it everywhere?", "block"),
                         ("What does the FFN do that attention can't?", "block")]),
        ("Inference", [("Prefill vs decode: which is compute-bound, which memory-bound?", "infer"),
                       ("Compute the KV cache for a given model and context.", "kv"),
                       ("Why does editing the start of a prompt kill caching?", "kv"),
                       ("Temperature vs top-p vs min-p.", "samp"), ("Why can T=0 still vary?", "ctx"),
                       ("When does a bigger context window not help?", "ctx")]),
        ("Training", [("How does a base model become a chat assistant?", "dpo"), ("Why do LLMs hallucinate?", "pre"),
                      ("What does SFT change, and what not? What did LIMA show?", "sft"),
                      ("Why comparisons instead of more SFT? What is reward hacking?", "rlhf"),
                      ("RLHF vs DPO vs RLVR.", "dpo"),
                      ("When is a reasoning model worth its cost?", "reason")]),
        ("Steering, safety, RAG", [("Why is the instruction hierarchy not a security boundary?", "sys"),
                                   ("How does in-context learning work without weight updates?", "icl"),
                                   ("Walk through a tool-calling round trip.", "struct"),
                                   ("How does strict JSON mode guarantee the shape?", "constrain"),
                                   ("How do you keep a long conversation in the window?", "memory"),
                                   ("Why does prompt injection work? Design defences for an email agent.", "inj"),
                                   ("When fine-tune vs RAG? What is LoRA?", "ladder"),
                                   ("What is a golden dataset, and how do you keep it honest?", "ladder"),
                                   ("How do you evaluate free-text answers? Biases of LLM judges?", "evals"),
                                   ("How would you cut LLM cost 10×? What do you log per call?", "choose"),
                                   ("What does RAG fix and what doesn't it fix?", "rag")]),
    ]
    cards = []
    for title, qs in groups:
        cards.append(card(title, '<ol class="t">' + "".join(f"<li>{q} {ref(p)}</li>" for q, p in qs) + "</ol>", "expert"))
    design = card("System-design warm-ups", ul([
        "An LLM gateway with fallback models, rate limits and cost tracking",
        "A support agent with RAG over a help centre and safe escalation",
        "Cut LLM cost 10× without losing quality (caching, routing, smaller models, shorter outputs)",
        "An email-reading assistant that cannot be hijacked by an incoming message"]), "expert")
    body = (row(cards[0], cards[1]) + row(cards[2], cards[3]) + row(cards[4], cards[5])
            + row(design, card("How to practise", ul([
                "Answer aloud in 2 minutes, no notes; then check the model answers " + ref("answers1") + " and the page.",
                "Draw it: attention, the KV cache, the RLHF loop, the RAG pipeline.",
                "Run the matching tested listing and change one thing.",
                "Explain each trade-off with a number."]), "basic")))
    return page("qbank", None, "SUMMARY", "Interview question bank", "each question → the page that answers it", body, num="?")


def gloss():
    terms = [
        ("Alignment", "post-training that teaches preferences and judgment (RLHF, DPO, RLAIF)"),
        ("Autoregressive", "generating one token at a time, each conditioned on the previous ones"),
        ("Base model", "pretrained only; continues documents"),
        ("BPE", "byte-pair encoding: sub-word tokenizer built by merging frequent pairs"),
        ("Causal mask", "blocks attention to future tokens"),
        ("Chat template", "rules that flatten messages into one token stream with role markers"),
        ("Context window", "maximum tokens (input + output) per call"),
        ("Cosine similarity", "a·b / (|a||b|): angle-based similarity of vectors"),
        ("Cross-entropy", "−ln P(true token): the next-token loss"),
        ("DPO", "direct preference optimisation: preference tuning without RM or RL"),
        ("Embedding", "learned vector for a token, or for a whole text (embedding models)"),
        ("Few-shot / ICL", "learning a task from examples in the prompt; no weight change"),
        ("Golden dataset", "fixed, versioned set of real inputs with expected results; scores every change"),
        ("GQA", "grouped-query attention: query heads share K/V heads"),
        ("Hallucination", "fluent but unsupported or false output"),
        ("KL penalty", "keeps an RL-tuned policy near its reference model"),
        ("KV cache", "stored keys and values of past tokens, reused each decode step"),
        ("Logits", "raw scores, one per vocabulary token, before softmax"),
        ("LoRA", "fine-tuning small low-rank adapter matrices instead of all weights"),
        ("Perplexity", "e^loss: effective number of choices per step"),
        ("Prefill / Decode", "process the prompt in one pass / generate one token per pass"),
        ("Prompt caching", "provider reuse of a cached prompt prefix at lower price"),
        ("Prompt injection", "untrusted text that the model follows as instructions"),
        ("Quantization", "storing weights (or KV) in fewer bits"),
        ("RAG", "retrieval-augmented generation: put retrieved documents in the context"),
        ("Reward hacking", "optimising the proxy reward instead of the real goal"),
        ("Reward model", "model trained on rankings to score answers"),
        ("RLHF", "RL from human feedback: rankings → reward model → PPO"),
        ("RLVR", "RL with verifiable rewards (tests, maths answers)"),
        ("RoPE", "rotary position embedding: rotate Q, K by position"),
        ("SFT", "supervised fine-tuning on instruction → response pairs"),
        ("SSE", "server-sent events: the streaming format of LLM APIs"),
        ("Sycophancy", "telling users what they want to hear"),
        ("System prompt", "developer instructions placed first in the context"),
        ("Temperature", "divides logits before softmax: sharpness of sampling"),
        ("Token", "unit of text the model reads and writes"),
        ("Top-p / Top-k / min-p", "ways to cut the unlikely tail before sampling"),
        ("TTFT / TPOT", "time to first token / time per output token"),
    ]
    from p_extras import MORE_TERMS
    terms = sorted(terms + MORE_TERMS, key=lambda t: t[0].lower())
    half = (len(terms) + 1) // 2
    t1 = tbl([[a, b] for a, b in terms[:half]], wrapkey=True)
    t2 = tbl([[a, b] for a, b in terms[half:]], wrapkey=True)
    a1, a2 = terms[0][0][0], terms[half - 1][0][0]
    b1, b2 = terms[half][0][0], terms[-1][0][0]
    body = row(card(f"{a1} – {a2}", t1, None, "fill"), card(f"{b1} – {b2}", t2, None, "fill"))
    p = page("gloss", None, "SUMMARY", "Glossary", f"{len(terms)} terms", body, num="Aa")
    p["cls"] = "dense"
    return p


def notes():
    tries = [
        ("Tokens", "Run <code>c05_tokens.py</code> on a paragraph in your language. Tokens per word?", "tok2"),
        ("Caching", "Change one word at the start of a 2,000-token system prompt; watch cached tokens in <code>usage</code>.", "kv"),
        ("Sampling", "Sample one prompt 20× at T = 0, 0.7, 1.2. Count distinct answers.", "samp"),
        ("Training", "Send the day-trading message to a base and a chat model. Compare format and judgment.", "pre"),
        ("ICL", "Build a 3-shot classifier; flip one example's label. Did accuracy drop?", "icl"),
        ("Context", "Hide a fact at 10%, 50%, 90% depth in a long prompt and ask for it.", "ctx"),
    ]
    builds = [
        ("Fallback model", "When the main model fails twice, <code>LLMClient</code> retries on a second, cheaper model.",
         "a MockTransport test where model A returns 503 and model B answers", "py-e2e2"),
        ("Real model", "Run <code>c14_client.py</code> against Ollama or any provider.",
         "both tickets validate; a log line shows real usage and TTFT", "py-e2e1"),
        ("Two-field grammar", "Extend the toy decoder so it emits <code>label,priority</code> from two allowed sets.",
         "unconstrained output fails, constrained output always parses", "constrain"),
        ("MCP tool", "Add <code>cancel_order</code> to the MCP server and route it through the approval gate.",
         "the agent loop cannot cancel without an approval in the test", "mcp"),
        ("Memory policy", "Make <code>fit_history</code> keep any message that contains an order ID.",
         "after 60 turns the ID is still in the context", "memory"),
        ("Golden set", "Write 20 golden tickets with tags; run the harness on two prompts.",
         "per-tag table; the better prompt wins on no tag by less than 5 points", "evals"),
    ]
    tri = '<ol class="t">' + "".join(f"<li><b>{t}.</b> {d} {ref(p)}</li>" for t, d, p in tries) + "</ol>"
    bld = tbl([[f"<b>{t}</b>", d + " " + ref(p), done] for t, d, done, p in builds],
              head=["Build", "Task", "Done when"], key=False)
    design = ul([
        "An LLM gateway: fallback models, rate limits, cost tracking per team",
        "A support agent: RAG over a help centre, MCP tools, safe escalation to a human",
        "Cut LLM cost 10× without losing quality on the golden set",
        "An email assistant that cannot be hijacked by an incoming message " + ref("inj")])
    body = (card("Build exercises: every one has a test that proves it is done", bld, "advanced")
            + row(card("Quick experiments (10 minutes each)", tri, "basic"),
                  card("System-design warm-ups", design
                       + "<p class='note'>Answer aloud in five minutes: draw the boxes, name the failure modes, say how you "
                         f"would evaluate it. Model answers to the interview questions: {ref('answers1')}.</p>", "expert"))
            + '<div class="card fill" style="display:flex;flex-direction:column"><h3><span>Your notes</span></h3>'
              '<div style="flex:1;background:repeating-linear-gradient(#fff 0 6.6mm,#e2e8f0 6.6mm 6.9mm);'
              'border-radius:2mm;border:1pt solid #e2e8f0"></div></div>')
    return page("notes", None, "PRACTICE", "Exercises: build, break, measure", "small tasks with tests · design warm-ups", body, num="✎")


BACK_CSS = """
.back { background:#f8f9fb; display:flex; flex-direction:column; align-items:center; padding-top: 52mm; text-align:center; }
.back img { height: 34mm; }
.back .n { font-size: 26pt; font-weight:700; color:#1e1b4b; margin-top: 6mm; }
.back .n i { font-style:normal; color:#4338ca; }
.back .s { font-size: 12pt; font-weight:600; color:#4338ca; }
.back .bt { margin-top: 8mm; font-size: 14pt; font-weight: 700; color:#1e1b4b; }
.back .chs { display:flex; gap:1.6mm; justify-content:center; margin: 7mm 0 6mm; flex-wrap:wrap; }
.back .chs span { color:#fff; font-weight:600; font-size: 8pt; border-radius: 3mm; padding: .7mm 2.6mm; }
.back .blurb { max-width: 130mm; font-size: 10pt; color:#334155; line-height:1.5; }
.back .links { display:flex; gap: 4mm; margin-top: 9mm; }
.back .lk { border:1pt solid #d6d9e0; background:#fff; border-radius: 2.4mm; padding: 3mm 5mm; text-align:left; width: 80mm; }
.back .lk b { font-size: 7.5pt; letter-spacing:.14em; color:#4338ca; }
.back .lk div { font-family: JBM, monospace; font-size: 9pt; color:#1e1b4b; margin-top:1mm; }
.back .refs { position:absolute; bottom: 12mm; left: 16mm; right: 16mm; border-top:.6pt solid #d6d9e0; padding-top: 3mm;
              font-size: 7.3pt; color:#475569; line-height:1.5; }
ul.pf { list-style:none; padding:0; margin:0; }
ul.pf li { margin: 0 0 1.4mm; font-size: 7.4pt; }
"""


def back() -> dict:
    chs = "".join(f'<span style="background:{c}">{n} {name}</span>' for n, (name, c, _, _) in CHAPTERS.items())
    html = f"""<section id="pg-back" class="page back"><img src="{LOGO}" alt="phani ai journey logo"><div class="n">phani <i>ai</i> journey</div>
<div class="s">Learning with AI</div><div class="bt">LLM Foundations for Agent Builders</div><div class="chs">{chs}</div>
<div class="blurb">One model, six chapters: from the gradient step that sets the weights to the prompt injection that
hijacks them. Built while learning, with AI as a co-pilot, and laid out as a booklet to keep on the desk.
Share it freely with anyone starting out in agentic AI.</div>
<div class="links"><a class="lk" href="https://github.com/phani0526/learning-agentic-ai"><b>GITHUB</b><div>github.com/phani0526/<br>learning-agentic-ai</div></a>
<a class="lk" href="https://www.youtube.com/@phani-ai-journey"><b>YOUTUBE</b><div>youtube.com/<br>@phani-ai-journey</div></a></div>
<div class="refs"><b>Further reading:</b> Vaswani et al., <i>Attention Is All You Need</i> (2017) · Brown et al., <i>Language Models are
Few-Shot Learners</i> (2020) · Ouyang et al., <i>InstructGPT</i> (2022) · Bai et al., <i>Constitutional AI</i> (2022) · Min et al.,
<i>Rethinking the Role of Demonstrations</i> (2022) · Zhou et al., <i>LIMA</i> (2023) · Rafailov et al., <i>DPO</i> (2023) · Liu et al.,
<i>Lost in the Middle</i> (2023) · DeepSeek-R1 (2025) · Hu et al., <i>LoRA</i> (2021) · Lewis et al., <i>RAG</i> (2020) · OWASP Top 10 for LLM
Applications · Karpathy, <i>Deep Dive into LLMs</i> (video) · Hugging Face, <i>Illustrating RLHF</i> and chat-template docs ·
N. Lambert, <i>The RLHF Book</i>.<br>Docs: <a href="https://docs.python.org/3/library/asyncio.html">docs.python.org/3/library/asyncio</a> · <a href="https://www.python-httpx.org">python-httpx.org</a> · <a href="https://docs.pydantic.dev">docs.pydantic.dev</a> · <a href="https://github.com/openai/tiktoken">github.com/openai/tiktoken</a> · <a href="https://docs.astral.sh/uv/">docs.astral.sh/uv</a></div></section>"""
    return {"id": "back", "html": html}


EXTRA_CSS = BACK_CSS


def pages():
    return [pitfalls(), cheat(), gloss(), notes(), back()]
