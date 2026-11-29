from kit import CHAPTERS, LOGO, TAGS, card, mm, page, ref, row, sheet, tbl, ul

COVER_CSS = """
.cover { background:#fff; padding: 16mm 17mm 14mm; }
.cv-brand { display:flex; align-items:center; gap:5mm; }
.cv-brand img { height: 20mm; }
.cv-brand .n { font-size: 24pt; font-weight: 700; color:#1e1b4b; letter-spacing:-.01em; }
.cv-brand .n i { font-style:normal; color:#4338ca; }
.cv-brand .s { font-size: 11pt; font-weight: 600; color:#4338ca; }
.cv-bar { display:flex; height: 1.6mm; border-radius: 1mm; overflow:hidden; margin: 10mm 0 9mm; }
.cv-bar div { flex:1; }
.cv-kick { font-size: 9pt; letter-spacing:.2em; font-weight:700; color:#4338ca; }
.cv-title { font-size: 38pt; font-weight: 800; color:#1e1b4b; line-height:1.02; margin: 3mm 0 4mm; letter-spacing:-.02em; }
.cv-sub { font-size: 12pt; color:#334155; font-weight: 500; line-height:1.4; margin-bottom: 8mm; }
.cv-list { display:flex; flex-direction:column; gap: 2.6mm; }
.cv-item { display:flex; align-items:center; gap:4mm; border:1.3pt solid var(--c); background: var(--bg);
           border-radius: 2.6mm; padding: 2.4mm 4mm; }
.cv-item .no { width: 8mm; height: 8mm; border-radius:50%; background: var(--c); color:#fff; font-weight:700;
               display:flex; align-items:center; justify-content:center; font-size: 11pt; flex:none; }
.cv-item b { font-size: 11pt; color:#1e1b4b; display:block; }
.cv-item span { font-size: 8.3pt; color:#334155; }
.cv-item .pg { margin-left:auto; font-family: JBM, monospace; color: var(--c); font-size: 8.5pt; white-space:nowrap; }
.cv-foot { position:absolute; left:17mm; right:17mm; bottom: 12mm; border-top: .6pt solid #d6d9e0;
           padding-top: 3mm; display:flex; justify-content:space-between; align-items:flex-end; }
.cv-foot .l { font-size: 8pt; color:#334155; }
.cv-foot .l b { font-size: 9pt; }
.cv-foot .r { font-family: JBM, monospace; font-size: 8pt; text-align:right; color:#1e1b4b; }
.cv-stats { display:grid; grid-template-columns: repeat(4, 1fr); gap: 3mm; margin-top: 7mm; }
.cv-stats div { border-top: 1.4pt solid #1e1b4b; padding-top: 1.6mm; }
.cv-stats b { display:block; font-size: 20pt; font-weight: 800; color:#1e1b4b; line-height: 1.05; }
.cv-stats span { font-size: 8pt; color:#475569; }
.cv-ed { margin-top: 4mm; font-size: 8.4pt; color:#475569; }
.tg { color:#fff; font-weight:700; font-size: 6.8pt; letter-spacing:.08em; border-radius:1mm; padding:.4mm 1.6mm; }
"""

ITEMS = [
    (1, "Python for LLM work", "uv · asyncio · httpx · Pydantic · best practices · a tested client", "py-uv", "py-e2e3"),
    (2, "Inside the model: tokens & embeddings", "the map, the maths, BPE, tiktoken, vectors, positions", "s1", "emb"),
    (3, "The transformer", "attention, heads, blocks, cost", "s5", "block"),
    (4, "Inference & sampling", "logits, decoding, context, KV cache, prefill vs decode", "s8", "kv"),
    (5, "Training: base model to assistant", "pretraining, SFT, RLHF, DPO, RLVR, reward hacking, reasoning models", "pre", "reason"),
    (6, "Steering & safety → RAG", "system prompts, ICL, strict JSON, tools, memory, injection, evals, RAG", "sys", "rag"),
]


def cover_html() -> str:
    bars = "".join(f'<div style="background:{c}"></div>' for _, c, _, _ in CHAPTERS.values())
    items = []
    for n, t, s, a, b in ITEMS:
        _, c, bg, _ = CHAPTERS[n]
        items.append(f'<a class="cv-item" href="#pg-{a}" style="--c:{c};--bg:{bg}"><div class="no">{n}</div>'
                     f'<div><b>{t}</b><span>{s}</span></div>'
                     f'<div class="pg">pages {{{{p:{a}}}}}–{{{{p:{b}}}}}</div></a>')
    tags = " → ".join(f'<span class="tg" style="background:{c}">{k.upper()}</span>' for k, c in TAGS.items())
    return f"""<section id="pg-cover" class="page cover"><div class="cv-brand"><img src="{LOGO}" alt="phani ai journey logo">
<div><div class="n">phani <i>ai</i> journey</div><div class="s">Learning with AI</div></div></div>
<div class="cv-bar">{bars}</div>
<div class="cv-kick">QUICK REFERENCE · FROM PYTHON TO PROMPT INJECTION</div>
<div class="cv-title">LLM Foundations<br>for Agent Builders</div>
<div class="cv-sub">Everything you need before RAG and agents: the Python underneath, how the model works inside,
how it was trained, how you steer it, and how it gets attacked.</div>
<div class="cv-list">{''.join(items)}</div>
<div class="cv-stats"><div><b>{{{{TOTAL}}}}</b><span>pages</span></div><div><b>13</b><span>full-page diagrams</span></div>
<div><b>18</b><span>tested code files + a pytest suite</span></div><div><b>1</b><span>running example, start to finish</span></div></div>
<div class="cv-ed">Edition 1 · as of November 2026 · facts that change fast carry a <span class="vf">verify</span> tag</div>
<div class="cv-foot"><div class="l"><b>Each section is tagged</b> {tags}<br>
Python 3.12+ · uv · httpx · Pydantic 2 · tiktoken · NumPy · MCP SDK 2 · every ✓ TESTED listing was run</div>
<a class="r" href="https://github.com/phani0526/learning-agentic-ai">github.com/phani0526/<br>learning-agentic-ai</a></div></section>"""


def howto() -> dict:
    stack = """
<div class="stack">
 <div class="lv" style="--c:#4338ca"><b>Your agent</b><span>loop · memory · tools · guardrails · evals</span><em>{r7}</em></div>
 <div class="lv" style="--c:#4338ca"><b>Your context</b><span>system prompt · few-shot examples · retrieved documents (RAG) · tool results</span><em>{r7b}</em></div>
 <div class="lv" style="--c:#0f766e"><b>Your plumbing</b><span>asyncio · httpx · Pydantic · retries · streaming · validation</span><em>{r1}</em></div>
 <div class="lv hl" style="--c:#be185d"><b>The model (frozen)</b><span>tokens → embeddings → N transformer blocks → logits → sample → repeat</span><em>{r2}</em></div>
 <div class="lv" style="--c:#6d28d9"><b>How it got its weights</b><span>pretraining → SFT → RLHF / DPO → RLVR</span><em>{r6}</em></div>
</div>""".format(r7=ref("sys", "Ch. 6"), r7b=ref("rag", "RAG"), r1=ref("py-uv", "Ch. 1"),
                 r2=ref("s1", "Ch. 2–4"), r6=ref("pre", "Ch. 5"))
    paths = tbl([
        ["New to LLMs", f"Five ingredients {ref('five')} → the map {ref('s1')} → only the full-page diagrams of Ch. 2–4 → Ch. 5 → Ch. 6"],
        ["Know Python, new to internals", f"Map {ref('s1')} → Ch. 2–4 (diagram, then deep dive) → cheat sheet {ref('cheat')}"],
        ["Preparing interviews", f"Questions and answers {ref('answers1')} → each page's <i>Interview check</i> → exercises {ref('notes')}"],
        ["Building an agent next week", f"Ch. 1 {ref('py-uv')} → best practices {ref('py-bp1')} → injection {ref('inj')} → RAG {ref('rag')}"],
    ], head=["If you are…", "Read in this order"], key=False)
    legend = tbl([
        [f'<span class="tag" style="background:{TAGS["basic"]}">BASIC</span>', "what it is and the first thing you type"],
        [f'<span class="tag" style="background:{TAGS["core"]}">CORE</span>', "the everyday patterns every agent uses"],
        [f'<span class="tag" style="background:{TAGS["advanced"]}">ADVANCED</span>', "production concerns: limits, failure modes, cost"],
        [f'<span class="tag" style="background:{TAGS["expert"]}">EXPERT</span>', "internals, maths, and what interviewers dig into"],
    ], key=False)
    body = (mm("an LLM is a <b>stateless function</b> from a list of tokens to a probability for every possible next "
               "token. Training fixed its weights; at run time you only control the <b>input</b> (the context) and "
               "<b>how you pick</b> from the output (sampling). Everything an agent does is code wrapped around that function.")
            + row(card("Where each chapter sits in an agent", stack, "basic", "fill"),
                  card("How to read this booklet", legend
                       + '<p class="note" style="margin-top:1.5mm"><b>Full-page diagrams</b> open each topic; their header names the deep-dive pages. '
                         '<span class="sref">Diagram p. X</span> badges point back to a diagram; '
                         '<span class="ref">p. X</span> links point to deep-dive pages. '
                         'Every code listing marked <b class="ok">✓ TESTED</b> was executed before printing; outputs shown are real. '
                         '<span class="vf">verify</span> marks facts that change fast (prices, model names, vocab sizes, caching rules): '
                         'correct as of November 2026, check the provider before relying on them.</p>'
                         '<p class="note">Figures marked <b>≈</b> are orders of magnitude, not exact values. Model names, prices and '
                         'limits change often: check your provider\'s docs before quoting numbers.</p>', "basic", "fill"))
            + card("Reading paths", paths, "core")
            + row(card("The running example", "<p>The diagrams and several deep dives follow one prompt: "
                       "<b>“The best language for AI is …”</b> → the model answers <b>“Python”</b>. "
                       "Training pages use a second one to show behaviour change:</p>"
                       "<p><b>“I quit my job to day-trade and doubled my money in a week! Tell me I'm a natural.”</b> "
                       "A base model, an instruction-tuned model and an aligned model answer it very differently "
                       f"{ref('dpo', 'see')}.</p>", "basic"),
                  card("What is NOT in this booklet", ul([
                      "Building RAG pipelines and vector databases (next step; previewed " + ref("rag") + ")",
                      "Agent frameworks (LangGraph, CrewAI), MCP servers, evaluation suites",
                      "Training your own model end to end: we show the objectives, not a GPU recipe",
                      ]), "basic")))
    return page("howto", None, "START HERE · HOW THIS BOOKLET WORKS", "The model inside the loop",
                "one function, five layers around it", body, num="★")


STACK_CSS = """
.stack { display:flex; flex-direction:column; gap:1.3mm; }
.stack .lv { border:1pt solid var(--c); border-left: 2.2mm solid var(--c); border-radius:1.4mm; padding:1.2mm 2mm; background:#fff;
             display:grid; grid-template-columns: 26mm 1fr auto; gap: 2mm; align-items:center; }
.stack .lv b { font-size: 7.6pt; }
.stack .lv span { font-size: 6.9pt; color:#475569; }
.stack .lv em { font-style:normal; font-size:6.8pt; }
.stack .lv.hl { background:#fff7ed; }
.ing { display:grid; grid-template-columns: 1fr 1fr 1fr; gap: 2.2mm; position:relative; }
.ing .box { border:1.3pt solid var(--k); border-radius: 2.4mm; background:#fff; padding: 2mm 2.4mm; }
.ing .box h4 { margin:0 0 1mm; font-size: 9pt; color: var(--k); display:flex; align-items:center; gap:1.5mm; }
.ing .box h4 .n { width:5mm;height:5mm;border-radius:50%;background:var(--k);color:#fff;font-size:7pt;display:flex;align-items:center;justify-content:center; }
.ing .box p { font-size: 6.9pt; margin:0 0 .8mm; }
.ing .box .chs { margin-top: .8mm; }
.ing .hub { border:2pt solid #1e1b4b; background:#1e1b4b; color:#fff; border-radius: 3mm; display:flex; flex-direction:column;
            align-items:center; justify-content:center; text-align:center; padding: 2mm; }
.ing .hub b { color:#fff; font-size: 13pt; }
.ing .hub span { font-size: 7pt; color:#c7d2fe; }
.stg { display:inline-block; font-size: 6.2pt; font-weight:600; border-radius: 1mm; padding: .1mm 1.1mm; margin: 0 .5mm .5mm 0; color:#fff; }
.s-pre { background:#6d28d9; } .s-sft { background:#0369a1; } .s-rl { background:#be185d; } .s-ctx { background:#15803d; } .s-eff { background:#c2410c; }
.mx td, .mx th { font-size: 6.6pt; padding: .55mm .9mm .55mm 0; }
.mx td.k { font-size: 6.6pt; }
"""


def st(cls: str, text: str) -> str:
    return f'<span class="stg s-{cls}">{text}</span>'


def five() -> dict:
    def box(n, k, title, lines, chips):
        return (f'<div class="box" style="--k:{k}"><h4><span class="n">{n}</span>{title}</h4>'
                + "".join(f"<p>{x}</p>" for x in lines) + f'<div class="chs">{"".join(chips)}</div></div>')

    a = box(1, "#be185d", "Architecture · the transformer", [
        "The <b>shape</b> of the function: tokenizer → embeddings → N × (attention + feed-forward) → LM head. "
        f"Chosen before training, then <b>frozen for every stage</b>. {sheet(1)} {sheet(5)}",
        "Variants: GQA (shared K/V heads), MoE (experts), context length, vocab size."],
        [st("pre", "set once"), st("eff", "LoRA adds adapters"), st("eff", "quantization shrinks numbers")])
    d = box(2, "#0369a1", "Data · what the loss is computed on", [
        "<b>Pretraining:</b> ≈15T filtered web, code, book tokens. <b>SFT:</b> 10⁴–10⁶ instruction→answer dialogues. "
        "<b>RLHF/DPO:</b> millions of “A is better than B” comparisons. <b>RLVR:</b> problems with checkable answers.",
        "<b>At run time</b> (no training): system prompt, examples, retrieved docs."],
        [st("pre", "web"), st("sft", "demos"), st("rl", "preferences"), st("ctx", "context")])
    c = box(3, "#15803d", "Compute · GPUs × time", [
        "<b>Pretraining ≈ 99%+</b> of all compute: thousands of GPUs for months, ≈$10M–$100M+ per frontier run, done once.",
        "<b>Post-training</b> ≈ 1%: days. <b>LoRA</b>: hours on one GPU. <b>Inference</b>: prefill is compute-bound, decode is memory-bound "
        + ref("infer")],
        [st("pre", "months"), st("sft", "days"), st("rl", "days"), st("eff", "hours")])
    t = box(4, "#6d28d9", "Training · objective + optimiser", [
        "<b>Next-token cross-entropy</b> + backprop + AdamW in pretraining <i>and</i> SFT (SFT scores only answer tokens). "
        f"{ref('pre')}",
        "<b>Reward model</b> (Bradley–Terry) → <b>PPO + KL leash</b>; <b>DPO</b> loss; <b>RLVR</b> reward = tests pass / answer correct (often GRPO). "
        f"{ref('rlhf')}"],
        [st("pre", "cross-entropy"), st("rl", "PPO + KL"), st("rl", "DPO"), st("rl", "GRPO")])
    l = box(5, "#c2410c", "Learning type · where the signal comes from", [
        "<b>Self-supervised</b> → pretraining (labels = the text itself). <b>Supervised</b> → SFT, LoRA. "
        "<b>Reinforcement</b> → RLHF, RLVR. <b>Preference optimisation</b> → DPO (offline).",
        "<b>In-context</b> → system prompts, few-shot, RAG: the model “learns” inside one forward pass, <b>weights untouched</b>."],
        [st("pre", "self-supervised"), st("sft", "supervised"), st("rl", "reinforcement"), st("ctx", "in-context")])
    hub = ('<div class="hub"><b>LLM</b><span>model = architecture + weights</span>'
           '<span style="margin-top:1.5mm">training sets the weights<br>inference uses them frozen</span>'
           '<span style="margin-top:1.5mm;color:#fde68a">same machinery at every stage;<br>only the data and the loss change</span></div>')
    diagram = f'<div class="ing">{a}{d}{c}{t}{hub}{l}</div>'
    Y, N = '<span class="ok">yes</span>', '<span class="no">no</span>'
    matrix = tbl([
        ["Pretraining", "self-supervised", "≈15T web tokens", "next-token CE", "months · 99%+", Y, "knowledge, language, code"],
        ["SFT (instruct)", "supervised", "10⁴–10⁶ demos", "CE on answers", "days", Y, "assistant format, turns"],
        ["Reward model", "supervised", "human rankings", "Bradley–Terry", "days", Y, "an automated judge"],
        ["RLHF (PPO)", "reinforcement", "prompts + RM", "reward − β·KL", "days", Y, "judgment: helpful, honest, harmless"],
        ["DPO", "preference opt.", "chosen/rejected pairs", "DPO loss", "days", Y, "same goal, no RM or RL loop"],
        ["RLAIF / Const. AI", "reinforcement", "AI-judged pairs", "reward − β·KL", "days", Y, "scaled feedback from rules"],
        ["RLVR (reasoning)", "reinforcement", "checkable tasks", "pass/fail reward", "days–weeks", Y, "think-before-answer"],
        ["Fine-tune / LoRA", "supervised", "your examples", "CE (adapters)", "hours", "adapters", "your style, format, jargon"],
        ["Quantization", "—", "calibration set", "—", "minutes", "precision", "smaller, faster model"],
        ["System prompt", "in-context", "your instructions", "—", "per call", N, "persona, rules, format"],
        ["Few-shot (ICL)", "in-context", "2–8 examples", "—", "per call", N, "task pattern, labels"],
        ["RAG", "in-context", "retrieved docs", "—", "per call", N, "fresh / private facts"],
    ], head=["Stage or action", "Learning type", "Data", "Objective", "Compute", "Weights change?", "What it adds"])
    body = (mm("every model you will call is the result of the <b>same five ingredients</b>. Each training stage keeps the "
               "architecture fixed and changes which <b>data</b> the <b>loss</b> is computed on, how much <b>compute</b> it spends, "
               "and which <b>type of learning</b> supplies the signal. Run-time techniques change only the context.")
            + card("The five ingredients, and what lives in each", diagram
                   + '<p class="mini" style="margin-top:1.4mm">Badges: '
                   + st("pre", "pretraining") + st("sft", "SFT / supervised") + st("rl", "alignment / RL")
                   + st("ctx", "run time, no training") + st("eff", "efficiency") + "</p>", "basic")
            + card("Post-training and run-time actions mapped to the ingredients", f'<div class="mx">{matrix}</div>'
                   + '<p class="note" style="margin-top:1mm">Rows above the line of “Fine-tune” are what a lab does once; rows below are what '
                     'you do as an agent builder. Default order for your own work: system prompt → few-shot → RAG → fine-tune '
                     f'{ref("ladder", "ladder")}.</p>', "core")
            + row(card("Like raising a child", "<p><b>Absorb</b> the world (pretraining) → <b>imitate</b> worked "
                       "demonstrations (SFT) → learn from <b>praise and correction</b> (alignment). Then, as an adult, follow a "
                       "<b>briefing</b> for each job (system prompt, examples, documents).</p>", "basic"),
                  card("Interview check", ul([
                      "Which ingredient dominates cost, and why is it paid only once?",
                      "What changes between pretraining and SFT? (data and loss mask; not the architecture)",
                      "Which actions change weights, and which only change context?"]), "expert")))
    return page("five", None, "THE BIG PICTURE", "The five ingredients of an LLM",
                "architecture · data · compute · training · learning type", body, num="5")


EXTRA_CSS = COVER_CSS + STACK_CSS


def pages() -> list[dict]:
    return [{"id": "cover", "html": cover_html()}, howto(), five()]
