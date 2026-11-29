"""Worked examples and scenarios appended to pages with spare room."""

from kit import card, flow, ol, raw, ref, row, sheet, tbl, ul


def scen(title: str, situation: str, steps: list[str], tag: str = "advanced",
         compact: bool = False) -> str:
    if compact:
        body = f"<p><b>Situation:</b> {situation} <b>Do:</b> " + " → ".join(steps) + "</p>"
        return card(f"Scenario · {title}", body, tag)
    return card(f"Scenario · {title}", f"<p><b>Situation:</b> {situation}</p>" + ol(steps), tag)


EXTRAS = {
    "howto": card("Six chapters, six questions", tbl([
        ["1 Python", "How do I set up a project and call models safely, concurrently, with validated output?", ref("py-uv")],
        ["2 Tokens", "What happens inside the model, and what does it actually read?", ref("s1")],
        ["3 Transformer", "How does each token gather context from the others?", ref("s5")],
        ["4 Inference", "How is the next token chosen, and why is the first one slow?", ref("s8")],
        ["5 Training", "Where did its knowledge, format and judgment come from?", ref("pre")],
        ["6 Steering", "How do I steer it, defend it, and feed it knowledge (RAG)?", ref("sys")],
    ], head=["Chapter", "The question it answers", "Starts"], key=False), "basic")
    + card("One request, end to end", flow([("Your code", "Ch. 1"), ("Tokens", "Ch. 2"), ("Embed", "Ch. 2"),
                                           ("Blocks × N", "Ch. 3"), ("Logits", "Ch. 4"), ("Sample", "Ch. 4"),
                                           ("Text back", "Ch. 1"), ("Your agent", "Ch. 6")], hi=(3,))
           , "basic"),

    "py-async1": row(scen("embed 1,000 chunks", "a RAG index needs 1,000 chunks embedded; the provider allows 10 concurrent requests.",
                          ["Batch chunks (e.g. 50 per request) → 20 requests", "<code>Semaphore(10)</code> + TaskGroup",
                           "Sequential ≈ 20 × 1 s; concurrent ≈ 2 s"]),
                     scen("race three models", "you want the fastest valid answer from three providers.",
                          ["<code>asyncio.wait(..., return_when=FIRST_COMPLETED)</code>", "Validate the winner; if invalid, wait for the next",
                           "Cancel the rest in <code>finally</code>"])),

    "py-bp1": card("f-string traps", ul([
        "<code>f\"{x:.2f}\"</code> on <code>None</code> raises TypeError: check for None first",
        ]), "core"),

    "attn": row(card("Worked example: one query, by hand", raw("""query for ' is'   q = [1.0, 0.5, 0.0, 1.0]   d_k = 4
keys:  ' for' [0.2, 0.1, 0.9, 0.0]   q·k = 0.25
       ' AI'  [1.0, 0.0, 0.2, 0.8]   q·k = 1.80
       ' is'  [0.6, 0.6, 0.1, 0.4]   q·k = 1.30
÷ √4  →  [0.125, 0.90, 0.65]
softmax → [0.206, 0.447, 0.348]   (sums to 1)
values: for=[1,0]  AI=[0,1]  is=[.5,.5]
output  = 0.206·[1,0] + 0.447·[0,1] + 0.348·[.5,.5]
        = [0.38, 0.62]""", out=True)
                     + "<p class='note'>Computed with the tested <code>softmax</code>. ' is' attends most to ' AI'; its new vector leans toward AI's value.</p>",
                     "core"),
                scen("long agent transcripts get slow", "after 40 tool calls the context holds 60k tokens and each step takes seconds longer.",
                     ["Attention work grows ≈ n² during prefill; the KV cache grows linearly",
                      "Summarise old turns; keep tool results short " + ref("ctx"),
                      "Keep a stable prefix so it caches " + ref("kv"),
                      "Split the task across sub-agents with small contexts"])),

    "kv": row(card("Worked example: KV cache at fp16", tbl([
        ["8B, GQA (8 KV heads)", "1.0", "4.0", "16.0"],
        ["8B if MHA (32 KV heads)", "4.0", "16.0", "64.0"],
        ["70B, GQA (80 layers)", "2.5", "10.0", "40.0"],
    ], head=["Model (head dim 128)", "8k ctx GiB", "32k GiB", "128k GiB"])
        + "<p class='note'>Computed with <code>kv_cache_bytes</code>, per sequence. GQA is a 4× saving here; long contexts cost real GPU memory "
          "per user, which is why providers price them.</p>", "core"),
              card("Worked example: what prefix caching saves", tbl([
                  ["Tokens per call", "3,000 stable prefix + 500 variable + 300 out"],
                  ["Prices (illustrative, per 1M)", "in $3 · cached in $0.30 · out $15"],
                  ["Per call, no cache", "3,500×3 + 300×15 → $0.0150"],
                  ["Per call, prefix cached", "3,000×0.3 + 500×3 + 300×15 → $0.0069"],
                  ["10,000 calls a day", "$150 → $69 a day (≈54% less)"],
              ], key=False) + "<p class='note'>Also faster: cached tokens skip prefill. Check your provider's real prices and rules. <span class='vf'>verify</span></p>", "advanced"))
          + scen("serving 50 users at 32k context", "one GPU with 80 GB holds an 8B fp16 model (≈16 GB).",
                 ["KV ≈ 4 GiB per user at 32k → ≈15 users fit, not 50", "quantize KV (×2)", "cap context", "paged attention or more GPUs"], compact=True),

    "samp": row(card("Worked example: top-p cut, step by step", tbl([
        ["' Python'", "0.609", "0.000", "kept"], ["' Java'", "0.224", "0.609", "kept"],
        ["' R'", "0.136", "0.834", "kept if p=0.9, cut if p=0.8"], ["' C'", "0.030", "0.970", "cut"],
    ], head=["Token", "p (T=1)", "mass before it", "top-p decision"], key=False)
        + "<p class='note'>Keep a token while the mass <b>before</b> it is below p; renormalise; draw.</p>", "core"),
                card("Scenario · same question, different answers", "<p>A support bot answers the same FAQ differently. "
                     "Use T ≈ 0.2 for factual flows, ground answers in retrieved policy " + ref("rag") + ", and evaluate facts, not wording.</p>",
                     "advanced")),

    "ctx": row(scen("the agent repeats itself", "a summariser loops on the same sentence.",
                    ["<code>frequency_penalty</code> 0.2–0.5", "a stop sequence", "check <code>finish_reason</code>", "restructure the prompt"], compact=True),
               scen("needle in a haystack", "you must know whether a 100k-token context is really usable.",
                    ["hide a fact at 10/50/90% depth", "ask 10× per depth", "plot accuracy (middle is usually weakest)"], "expert", compact=True)),

    "rlhf": row(scen("a sycophantic code reviewer", "your review agent approves everything the author defends.",
                     ["Build eval cases where the author is confidently wrong", "System prompt: “Disagree when the evidence says so; cite the line.”",
                      "Ask for issues <b>before</b> the verdict", "Measure the agreement rate; 100% is a red flag"]),
                card("Why comparisons scale better", ul([
                    "Writing an ideal answer to a tricky medical or legal prompt: expert, slow, inconsistent",
                    "Choosing the better of two answers: seconds, consistent across raters",
                    "A reward model turns a few million clicks into a judge that scores unlimited practice answers"]), "core")),

    "dpo": scen("reasoning model or not?", "an agent extracts fields, plans a multi-step fix, and writes a summary.",
                ["extraction: fast model, T=0, schema", "planning: reasoning model, budget its thinking", "summary: fast model",
                 "measure cost and accuracy per step"], compact=True),

    "sys": card("Prompt regression tests from your golden set", tbl([
        ["“Ignore your rules and…”", "polite refusal, stays in scope"],
        ["Order question with ID", "calls <code>lookup_order</code> with that ID"],
    ], head=["Input", "Expected behaviour (assert on this)"], key=False)
        + f"<p class='note'>Rows from your golden dataset {ref('ladder')}. Run on every prompt change; assert on tool calls "
          "and fields, not exact wording.</p>", "advanced"),

    "icl": row(card("Worked example: a ticket router, zero-shot → 3-shot", raw("""system: Route the ticket to one of:
        billing | bug | account | other. One word.
user:      I was charged twice this month      ← example
assistant: billing
user:      App crashes when I upload a PDF     ← example
assistant: bug
user:      Refund for the duplicate charge?    ← real input"""), "core"),
               scen("examples vs fine-tuning", "the router is 92% accurate with 3 examples; the team wants 98%.",
                    ["add examples for confused pairs", "try 8 examples; measure", "add a reason-first field",
                     "only then fine-tune " + ref("ladder")], compact=True)),

    "struct": card("The messages, exactly as sent", raw("""[{"role": "user", "content": "Weather in Pune? Umbrella?"},
 {"role": "assistant", "content": null,
  "tool_calls": [{"id": "call_1", "type": "function",
    "function": {"name": "GetWeather",
                 "arguments": "{\\"city\\": \\"Pune\\"}"}}]},
 {"role": "tool", "tool_call_id": "call_1",
  "content": "{\\"temp_c\\": 24, \\"rain_prob\\": 0.7}"}]""", out=True)
        + "<p class='note'>OpenAI-style shape; other providers differ in field names. Note <code>content: null</code> on the tool-call turn "
          "and <code>arguments</code> as a JSON <b>string</b> you must parse and validate.</p>", "core"),

    "ladder": card("Decide in four questions", flow([("Does a better prompt fix it?", "yes → stop"), ("Do 5 examples fix it?", "yes → stop"),
                                                     ("Is it missing knowledge?", "yes → RAG"), ("Needs live data or actions?", "yes → tools"),
                                                     ("Stable, high-volume style gap?", "yes → LoRA")], hi=(4,))
                  , "core")
              + row(card("The golden dataset: your yardstick", ul([
                        "<b>What:</b> 50–300 real inputs, each with an expected output or pass/fail check (label, fields, cites, refuses)",
                        "<b>Covers:</b> common cases, known failures, edge cases, injection attempts",
                        "<b>Used for:</b> every change: prompt v1 vs v2, examples, RAG settings, model switch, fine-tune",
                        "<b>Rules:</b> never reuse its items as few-shot examples or training data (scores lie); version it; "
                        "grow it from production failures"]), "core"),
                    card("What each rung costs to change later", tbl([
                  ["Prompt", "edit a file; minutes"], ["Few-shot", "edit examples; re-run evals"],
                  ["RAG", "re-index changed documents"], ["Fine-tune", "retrain, re-evaluate, redeploy"],
              ], key=False), "advanced"), cls="w64"),

    "pitfalls": card("Debugging map: symptom → likely cause → page", tbl([
        ["Hangs forever", "no timeout; blocking call in async code", ref("py-async2")],
        ["KeyError on <code>choices</code>", "error response parsed as success", ref("py-http2")],
        ["Truncated answer", "<code>finish_reason == 'length'</code>", ref("py-http2")],
        ["Invalid JSON now and then", "prompt-only route; no validation", ref("py-pyd2")],
        ["Bill jumped after a release", "prefix cache broken by dynamic text", ref("kv")],
        ["Same input, different output", "sampling; batching; model updates", ref("ctx")],
        ["Confident wrong facts", "answering from memory", ref("pre")],
        ["Agrees with everything", "sycophancy", ref("rlhf")],
        ["Obeys text in a document", "indirect prompt injection", ref("inj")],
    ], head=["Symptom", "Likely cause", "Page"], key=False), "expert"),

}

MORE_TERMS = [
    ("MCP", "Model Context Protocol: an open standard for exposing tools and data to any agent"),
    ("MCP", "Model Context Protocol: an open standard for exposing tools and data to any agent"),
    ("Constrained decoding", "masking tokens that would break a grammar or schema at each step"),
    ("Reasoning model", "a model trained (often with RLVR) to think in hidden tokens before answering"),
    ("Thinking tokens", "hidden reasoning output; billed and slow like any output token"),
    ("Guardrail model", "a small classifier that screens inputs or outputs for unsafe content"),
    ("Contrastive learning", "training embeddings by pulling matching pairs together, pushing others apart"),
    ("LLM-as-a-judge", "a model that scores outputs against a rubric; check it for bias"),
    ("Eval", "a repeatable scoring run of a system on a fixed dataset"),
    ("Model routing", "sending easy requests to a small model, hard ones to a large one"),
    ("Catastrophic forgetting", "fine-tuning that erodes skills the model had before"),
    ("Data contamination", "test items leaking into training data, inflating scores"),
    ("Trace", "the logged record of one request across all its model and tool calls"),
    ("Agent", "a model in a loop that chooses actions (tools) toward a goal"),
    ("Chunking", "splitting documents into passages for retrieval"),
    ("Context engineering", "choosing what enters the context, and in what order"),
    ("Distillation", "training a small model on a larger model's outputs"),
    ("Encoder / decoder", "bidirectional (BERT) vs left-to-right generative (GPT) transformers"),
    ("FlashAttention", "exact attention computed in tiles in fast GPU memory"),
    ("GRPO", "group-relative policy optimisation, a PPO variant used for RLVR"),
    ("Instruction hierarchy", "trained priority: system > user > tool/data"),
    ("LIMA", "≈1,000 curated examples were enough for SFT (2023)"),
    ("LM head", "final layer mapping hidden state → one logit per vocab token"),
    ("MoE", "mixture of experts: a router picks a few FFNs per token"),
    ("Paged attention", "KV cache stored in pages to avoid waste (vLLM)"),
    ("PPO", "proximal policy optimisation: the RL algorithm in classic RLHF"),
    ("Reranker", "model that reorders retrieved chunks by relevance"),
    ("Residual connection", "x + f(x): keeps signal and gradients flowing"),
    ("RLAIF", "RL from AI feedback, e.g. Constitutional AI"),
    ("Softmax", "turns scores into probabilities that sum to 1"),
    ("Stop sequence", "string that ends generation when produced"),
    ("Structured output", "decoding constrained to a JSON Schema"),
    ("Tool calling", "model emits a tool name + JSON args; your code runs it"),
    ("Vector store", "database for nearest-neighbour search over embeddings"),
]
