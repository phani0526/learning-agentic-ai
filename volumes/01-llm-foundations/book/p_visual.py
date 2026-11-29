"""Full-page visual overviews, built natively in the booklet's design.
Content follows one prompt, “The best language for AI is …” → “ Python”.
Token IDs are real cl100k_base IDs; shapes use a GPT-2-small-sized model
(|V| 50,000 · d 768 · 12 heads · N 12) so every matrix fits on a page."""

from kit import card, flow, page, ref, row, tbl

# ------------------------------------------------------------------ helpers
EXTRA_CSS = """
.vis .body { font-size: 9.0pt; gap: 0.95em; justify-content: space-between; }
.vis .row { gap: 0.95em; }
.vis .col { gap: 0.95em; }
.vis p { margin-bottom: .4em; }
.vis table { font-size: .93em; }
.vis th { font-size: .9em; }
.vis td.k, .vis td.kw { font-size: .88em; }
.vis code { font-size: .9em; }
.vis pre { font-size: .86em; }
.vis .flow { gap: .45em; margin: .35em 0; }
.vis .flow .bx { padding: .35em .6em; border-radius: .6em; }
.vis .flow .bx b { font-size: .95em; }
.vis .flow .bx span { font-size: .82em; }
.vis .flow .ar { font-size: 1.1em; }
.vis .note { font-size: .92em; }
.vis .ref { font-size: 1em; }
.vis .ill { font-size: .8em; }
.lead { font-size: 1.063em; color:#334155; border-left: 0.431em solid var(--c); background:#fff; padding: 0.574em 0.933em;
        border-radius: 0 0.718em 0.718em 0; }
.lead .go { display:block; margin-top: .2.871em; font-size: 0.911em; color: var(--c); font-weight: 600; }
.vc { background:#fff; border:0.139em solid var(--line); border-radius: 0.933em; padding: 0.861em 1.005em; min-width:0; }
.vc h4 { margin: 0 0 .5em; font-size: 1.05em; color: #1e1b4b; font-weight: 600; }
.vc p { font-size: 0.962em; }
.vc.fill { flex: 1; }
.toks { display:flex; flex-wrap: wrap; gap: 0.431em; margin: 0.359em 0; }
.tk { border: 0.127em solid var(--c); border-radius: 0.502em; background:#fff; text-align:center; padding: .2.153em 0.574em; min-width: 3.947em; }
.tk b { display:block; font-family: JBM, monospace; font-size: 1.013em; color:#1e1b4b; white-space: pre; }
.tk span { display:block; font-family: JBM, monospace; font-size: 0.835em; color: var(--c); }
.tk.hi { background: var(--c); } .tk.hi b, .tk.hi span { color:#fff; }
.vf { display:flex; flex-direction:column; align-items:stretch; gap: .2.153em; }
.vf .bx { border:0.127em solid var(--c); border-radius: 0.574em; background:#fff; text-align:center; padding: 0.359em 0.718em; }
.vf .bx b { display:block; font-size: 0.962em; color:#1e1b4b; }
.vf .bx span { display:block; font-size: 0.823em; color:#475569; font-family: JBM, monospace; }
.vf .bx.hi { background: var(--c); } .vf .bx.hi b, .vf .bx.hi span { color:#fff; }
.vf .bx.add { border-style: dashed; }
.vf .ar { text-align:center; color:#64748b; font-size: 1.013em; line-height: 1; }
.heat { border-collapse: separate; border-spacing: .1.794em; width: auto; margin: 0.359em 0; }
.heat td, .heat th { font-family: JBM, monospace; font-size: 0.848em; text-align:center; padding: .3.230em 0.431em; border: none; min-width: 2.691em; }
.heat th { color:#475569; font-weight: 500; }
.heat td.m { color:#94a3b8; background:#f1f5f9; }
.bars { display:grid; grid-template-columns: auto 1fr auto; gap: .3.230em 0.718em; align-items:center; font-size: 0.937em; margin: 0.359em 0; }
.bars .lb { font-family: JBM, monospace; color:#1e1b4b; white-space: pre; }
.bars .tr { height: 1.220em; background:#f1f5f9; border-radius: .2.871em; overflow:hidden; }
.bars .fl { height: 100%; background: var(--c); }
.bars .v { font-family: JBM, monospace; color: var(--c); font-weight: 600; }
.fx { font-family: JBM, monospace; font-size: 1.013em; text-align:center; background:#f8f9fb; border-radius: 0.502em;
      padding: 0.574em; color:#1e1b4b; margin: 0.359em 0; }
.steps { display:flex; flex-direction:column; gap: 0.359em; }
.step { display:grid; grid-template-columns: 1.794em 1fr; gap: 0.718em; align-items:center; }
.step .n { width: 1.794em; height: 1.794em; border-radius:50%; background: var(--c); color:#fff; font-size: 0.886em; font-weight:700;
           display:flex; align-items:center; justify-content:center; }
.step .t { border:0.127em solid var(--line); border-radius: 0.502em; background:#fff; padding: .2.512em 0.718em; font-size: 0.924em; }
.step .t code { font-size: 0.835em; }
.strip { display:flex; gap: .2.512em; margin: 0.431em 0; }
.strip div { flex:1; height: 2.871em; border-radius: 0.359em; background: var(--c); color:#fff; font-size: 0.835em; font-weight: 700;
             display:flex; align-items:flex-end; justify-content:center; padding-bottom: .2.153em; }
.kv td { font-family: JBM, monospace; font-size: 0.861em; text-align:center; padding: .2.871em .1.435em; border:none; }
.kv td.c { background: color-mix(in srgb, var(--c) 14%, white); color:#1e1b4b; }
.kv td.n { background: var(--c); color:#fff; font-weight:700; }
.kv th { font-family: JBM, monospace; font-size: 0.835em; color:#475569; font-weight:500; text-align:center; border:none; padding: .1.435em; }
.dots { display:flex; gap: .2.512em; flex-wrap: wrap; margin: 0.359em 0; }
.dots i { width: 0.933em; height: 0.933em; border-radius: .1.794em; background: var(--c); display:inline-block; }
.dots i.k { background: #1e1b4b; }
.mapgrid { display:grid; grid-template-columns: repeat(4, 1fr); gap: 0.718em; }
.mp { border: 0.152em solid var(--k); border-radius: 0.789em; background:#fff; padding: 0.574em 0.718em; display:flex; flex-direction:column; gap:.2.153em; min-height: 9.689em; }
.mp .h { display:flex; align-items:center; gap: 0.502em; font-weight: 700; color:#1e1b4b; font-size: 1.013em; }
.mp .h i { font-style:normal; width: 1.651em; height: 1.651em; border-radius: 50%; background: var(--k); color:#fff; font-size: 0.823em;
           display:flex; align-items:center; justify-content:center; flex:none; }
.mp .d { font-size: 0.873em; color:#475569; flex:1; }
.mp .p { font-size: 0.861em; font-weight: 700; color: var(--k); }
.mp .ex { font-family: JBM, monospace; font-size: 0.886em; color:#1e1b4b; background:#f8f9fb; border-radius: 0.359em; padding: .2.153em 0.359em; text-align:center; }
.loopbar { border: 0.152em solid #6d28d9; border-radius: 0.789em; background:#f5f3ff; padding: 0.574em 0.933em; font-size: 0.937em; margin-top: 0.718em; }
.ill { display:inline-block; border: .1.013em dashed #c2410c; color:#c2410c; font-size: 0.785em; font-weight:700; letter-spacing:.1em;
       border-radius: 0.359em; padding: .0.359em 0.431em; }
"""


def vc(title: str, body: str, cls: str = "") -> str:
    return f'<div class="vc {cls}"><h4>{title}</h4>{body}</div>'


def lead(text: str, go: list[tuple[str, str]]) -> str:
    links = " · ".join(f"{lab} {ref(pid)}" for lab, pid in go)
    return f'<div class="lead">{text}<span class="go">Go deeper → {links}</span></div>'


def toks(items, hi=()):
    return '<div class="toks">' + "".join(
        f'<div class="tk{" hi" if i in hi else ""}"><b>{t}</b><span>{n}</span></div>' for i, (t, n) in enumerate(items)) + "</div>"


def vflow(items, hi=(), add=()):
    out = []
    for i, it in enumerate(items):
        if it == "↓":
            out.append('<div class="ar">↓</div>')
            continue
        name, sub = it if isinstance(it, tuple) else (it, "")
        cl = "hi" if i in hi else "add" if i in add else ""
        out.append(f'<div class="bx {cl}"><b>{name}</b>' + (f"<span>{sub}</span>" if sub else "") + "</div>")
    return '<div class="vf">' + "".join(out) + "</div>"


def heat(labels, rows, mask_char="·"):
    h = "<tr><th></th>" + "".join(f"<th>{c}</th>" for c in labels) + "</tr>"
    body = []
    for lab, vals in zip(labels, rows, strict=True):
        cells = []
        for v in vals:
            if v is None:
                cells.append(f'<td class="m">{mask_char}</td>')
            else:
                pct = int(12 + 80 * float(v))
                col = "#fff" if float(v) >= 0.36 else "#1e1b4b"
                txt = f"{float(v):.2f}".lstrip("0") if float(v) < 1 else "1.00"
                cells.append(f'<td style="background:color-mix(in srgb, var(--c) {pct}%, white);color:{col}">{txt}</td>')
        body.append(f"<tr><th>{lab}</th>{''.join(cells)}</tr>")
    return f'<table class="heat">{h}{"".join(body)}</table>'


def bars(items, scale=1.0):
    out = []
    for lab, v, txt in items:
        out.append(f'<span class="lb">{lab}</span><div class="tr"><div class="fl" style="width:{100 * v / scale:.0f}%"></div></div>'
                   f'<span class="v">{txt}</span>')
    return '<div class="bars">' + "".join(out) + "</div>"


def steps(items):
    return '<div class="steps">' + "".join(
        f'<div class="step"><div class="n">{i}</div><div class="t">{t}</div></div>' for i, t in enumerate(items, 1)) + "</div>"


def fx(t):
    return f'<div class="fx">{t}</div>'


ILL = '<span class="ill">ILLUSTRATIVE</span>'
P = ["The", " best", " language", " for", " AI", " is"]
SP = ["The", "␣best", "␣language", "␣for", "␣AI", "␣is"]
IDS = [791, 1888, 4221, 369, 15592, 374]


# ------------------------------------------------------------------ pages
def s1():
    def box(n, k, title, desc, ex, pid):
        num = f"<i>{n}</i>" if n else ""
        return (f'<div class="mp" style="--k:{k}"><div class="h">{num}{title}</div>'
                + (f'<div class="ex">{ex}</div>' if ex else "") + f'<div class="d">{desc}</div>'
                f'<div class="p">p. {{{{p:{pid}}}}}</div></div>')
    B, M, G, V, I = "#0369a1", "#be185d", "#15803d", "#6d28d9", "#4338ca"
    grid = ('<div class="mapgrid">'
            + box("", "#334155", "Your prompt", "raw text goes in", "“The best language<br>for AI is …”", "tok1")
            + box(1, B, "Tokenize", "text → token IDs", "␣AI ␣is · 15592 374", "s2")
            + box(2, B, "Embed", "ID → 768-number vector", "E[15592] → x", "s3")
            + box(3, B, "Position", "add word order", "0 1 2 3 4 5", "s4")
            + box(7, G, "Output", "ID → text, streamed", "Python", "s9")
            + box(6, G, "Decode", "choose one token", "Python ✓ · JS · R", "s9")
            + box(5, G, "Logits", "scores → probabilities", "z → softmax → p", "s8")
            + box(4, M, "Blocks × N", "attention + MLP refine every token with context", "Q · K · V", "s5")
            + "</div>")
    body = (lead("An LLM reads text as <b>tokens</b>, refines them through a stack of <b>transformer blocks</b>, and predicts the most "
                 "likely <b>next token</b>. Then it appends that token and goes again. Follow one prompt, <b>“The best language for "
                 "AI is …”</b>, until the model answers <b>“ Python”</b>. Read the boxes 1 → 7; each links to its page.",
                 [("Inference loop", "infer"), ("Training", "pre")])
            + vc("Bird's-eye view · one forward pass = one new token", grid
                 + '<div class="loopbar"><b>KV cache ↺</b> The new token re-enters at step 2 and runs through the model again; '
                   f"past keys and values are reused, not recomputed. Repeat until an end token. p. {{{{p:s10}}}}</div>")
            + row(vc("Around the model · RAG", flow([("docs", ""), ("search", ""), ("rerank", ""), ("LLM", "")], hi=(3,))
                     + "<p>Finds relevant passages and adds them to your prompt, for fresh or private facts. "
                     + ref("s11") + "</p>"),
                  vc("Around the model · Agents", flow([("LLM", ""), ("tools", ""), ("checks", ""), ("state", "")], hi=(0,))
                     + "<p>An orchestrator runs the tools the LLM asks for and checks every step. " + ref("s12") + "</p>"))
            + row(vc("The maths underneath", "<p><code>a · b</code>, matrix products, <code>softmax(z)</code>, cosine similarity, "
                     f"training vs inference. {ref('s13')}</p>"),
                  vc("Sizes used in the diagrams", tbl([
                      ["|V|", "50,000 vocabulary entries"], ["d", "768 numbers per token vector"],
                      ["heads", "12, each d_k = 64"], ["N", "12 blocks"], ["T", "6 prompt tokens"],
                  ]) + f"<p class='note'>{ILL} marks example numbers, not values from a real model. Token IDs are real "
                       "<code>cl100k_base</code> IDs.</p>"))
            + vc("Where each stage is explained", tbl([
                ["Tokenize", f"p. {{{{p:s2}}}} → BPE {ref('tok1')} · tiktoken {ref('tok2')}"],
                ["Embed · position", f"pp. {{{{p:s3}}}}–{{{{p:s4}}}} → vectors, cosine, RoPE {ref('emb')}"],
                ["Blocks · attention · heads", f"pp. {{{{p:s5}}}}–{{{{p:s7}}}} → attention code {ref('attn')} · blocks {ref('block')}"],
                ["Logits · decoding · KV cache", f"pp. {{{{p:s8}}}}–{{{{p:s10}}}} → sampling {ref('samp')} · KV memory {ref('kv')}"],
            ])))
    return page("s1", 2, "CHAPTER 2 · INSIDE THE MODEL · THE MAP", "Inside a large language model",
                "one prompt, start to finish", body)


def s13():
    body = (lead("Seven ideas carry every diagram in Chapters 2–4. If one of these is shaky, read it here first.",
                 [("Embeddings", "emb"), ("Attention", "attn"), ("Loss", "pre")])
            + row(vc("Vectors & dimensions", fx("x ∈ ℝ^d     X ∈ ℝ^(T×d)")
                     + "<p>A vector is d numbers. A sequence of T tokens is a T × d matrix (here 6 × 768).</p>"),
                  vc("Matrix multiplication", fx("[T×d] · [d×d_k] = [T×d_k]")
                     + "<p>Inner sizes must match. Almost all LLM compute is matrix multiplication.</p>"))
            + row(vc("Dot product", fx("a · b = Σ aᵢbᵢ = ‖a‖‖b‖ cos θ")
                     + "<p>Large when two vectors point the same way: the heart of Q·K matching.</p>"),
                  vc("Softmax", fx("softmax(z)ᵢ = e^zᵢ / Σⱼ e^zⱼ")
                     + "<p>Turns any real scores into probabilities that sum to 1; keeps the ranking.</p>"))
            + row(vc("Cosine similarity", fx("cos(A, B) = A·B / (‖A‖ ‖B‖)  ∈ [−1, 1]")
                     + "<p>Angle only, length ignored. Used to compare embeddings in RAG.</p>"),
                  vc("Attention", fx("softmax(QKᵀ / √d_k + M) · V")
                     + "<p>Cost grows ∝ T² per layer when processing a whole sequence.</p>"))
            + row(vc("Probability distribution", fx("P(x_t+1 | x_≤t)")
                     + "<p>Non-negative values over the vocabulary that sum to 1: the model's output.</p>"),
                  vc("Context window", "<p>The maximum number of tokens (input + output) one sequence can hold: a model-specific "
                     "limit set by training and the positional scheme.</p>"))
            + row(vc("Input vs output tokens", "<p><b>Input</b> = prompt, including system text, RAG context and tool results "
                     "(processed in prefill). <b>Output</b> = generated tokens, one per decode step; usually priced higher.</p>"),
                  vc("Prefill vs decode", "<p><b>Prefill</b>: one parallel pass over the prompt that fills the KV cache. "
                     f"<b>Decode</b>: one token per forward pass, in sequence. {ref('s10')}</p>"))
            + vc("Training vs inference", flow([("Training", ""), ("forward pass", ""), ("loss", ""), ("backprop", ""),
                                                ("optimizer updates weights", "")], hi=(4,))
                 + flow([("Inference", ""), ("forward pass", ""), ("logits", ""), ("decoding", ""), ("tokens · no weight updates", "")],
                        hi=(4,))
                 + "<p>Training scores every position of known text in parallel (gradient descent, e.g. AdamW); inference "
                   "generates one token per pass with frozen weights.</p>"))
    return page("s13", 2, "CHAPTER 2 · INSIDE THE MODEL · THE MATHS", "The maths and computing toolkit",
                "the formulas behind every diagram", body)


def s2():
    sent = toks([(t.replace(" ", "␣"), n) for t, n in zip(
        ["The", " best", " language", " for", " AI", " is", " Python", "."],
        [791, 1888, 4221, 369, 15592, 374, 13325, 13], strict=True)], hi=(6,))
    body = (lead("Text becomes a list of integers before the model sees anything. The running example, tokenized with the real "
                 "<code>cl100k_base</code> tokenizer:", [("BPE", "tok1"), ("tiktoken", "tok2")])
            + vc("From raw text to token IDs", flow([("Raw text", "UTF-8 string"), ("Tokenizer", "BPE / SentencePiece"),
                                                    ("Tokens", "sub-word strings"), ("Token IDs", "integers in [0, |V|)")], hi=(3,))
                 + sent + "<p class='note'>␣ = the leading space is part of the token. The next pages feed the first 6 tokens "
                          "and ask the model for the 7th, ␣Python.</p>")
            + row(vc("What is a token?", "<p>The unit the model reads: a word, a piece of a word, bytes or punctuation. "
                     "Tokens are <b>not necessarily words</b>.</p>"
                     "<p><b>Word-level:</b> <code>unbelievably</code> → one ID, or ⟨UNK⟩ if unseen.</p>"
                     "<p><b>Sub-word:</b> <code>un · believ · ably</code> → reusable pieces.</p>"),
                  vc("BPE · byte-pair encoding", "<p>Start from characters or bytes. Repeatedly merge the most frequent adjacent "
                     "pair into a new vocabulary entry, until the target size is reached.</p>"
                     + fx("l o w e r ␣ l o w e s t<br>merge (l, o) → lo<br>merge (lo, w) → low<br>… until |V| is reached")
                     + "<p class='note'>The learned merges are replayed, in order, to tokenize new text.</p>"))
            + row(vc("SentencePiece", "<p>Trains directly on raw text with no pre-splitting into words; whitespace becomes the "
                     "symbol ▁. It implements BPE or Unigram-LM (used by e.g. Llama 1/2 and T5).</p>"
                     "<p>GPT-2/3/4 use <b>byte-level BPE</b>: any byte string can be encoded, so there is no ⟨UNK⟩ token.</p>"),
                  vc("Vocabulary & ID mapping", "<p>A fixed two-way table, token ⇄ integer, frozen once the tokenizer is trained.</p>"
                     "<p>Sizes vary: GPT-2 50,257 · Llama 2 32,000 · Llama 3 128,256 · cl100k 100,277.</p>"
                     "<p><b>IDs are model-specific.</b> The same word gets different IDs in different tokenizers, so IDs never "
                     "transfer between models.</p>"))
            + row(vc("Special & control tokens", tbl([
                ["⟨BOS⟩", "start of sequence"], ["⟨EOS⟩", "end · stop signal"], ["⟨PAD⟩", "batch filler, masked out"],
                ["role tokens", "chat roles and tools, e.g. <code>&lt;|im_start|&gt;</code>; strings differ per model"]])
                ),
                  vc("Why tokens matter", "<p>Context limits and API pricing are counted in tokens. In English one token is "
                     "roughly ¾ of a word (a rule of thumb; it varies by tokenizer and language).</p>"
                     f"<p>Same sentence in Telugu: ≈9× the tokens on cl100k {ref('tok2')}.</p>"))
            + vc("Try it: same text, two vocabularies", fx("cl100k_base → [791, 1888, 4221, 369, 15592, 374, 13325]<br>"
                                                            "o200k_base  → [976, 1636, 6439, 395, 20837, 382, 26534]")))
    return page("s2", 2, "CHAPTER 2 · TOKENS · OVERVIEW", "Text input and tokenization",
                "real cl100k_base IDs", body)


def s3():
    import random
    rnd = random.Random(7)
    cells = "".join("<tr><th>" + t + "</th>" + "".join(
        f'<td style="background:color-mix(in srgb, var(--c) {rnd.randint(8, 85)}%, white);min-width:4.2mm;padding:.9mm"></td>'
        for _ in range(18)) + "</tr>" for t in SP)
    mat = f'<table class="heat">{cells}</table>'
    body = (lead("A token ID is just a row number. The <b>embedding matrix E</b> turns it into a learned vector of d numbers: "
                 "the first thing the model actually computes with.", [("Embeddings", "emb")])
            + row(vc("Embedding matrix E", fx("E ∈ ℝ^(50,000 × 768)")
                     + "<p>|V| = 50,000 rows (one per token) × d = 768 columns.</p>"
                       "<p><b>50,000 × 768 = 38.4 M</b> learned weights.</p>"),
                  vc("Lookup = take one row", vflow([("Token ID 4221", "“␣language”"), "↓",
                                                     ("Embedding lookup", "row 4221 of E"), "↓",
                                                     ("x = [0.12, −0.48, 0.07, …, 0.31]", "x ∈ ℝ^768")], hi=(2,))
                     + fx("xᵢ = E[idᵢ] ≡ onehot(idᵢ) · E") + f"<p class='note'>{ILL} values.</p>"), cls="w46")
            + vc(f"Whole prompt → matrix X · shape [T × d] = [6 × 768] {ILL}", mat
                 + "<p class='note'>Each row is one token's vector (18 of 768 columns shown); colour = value.</p>")
            + row(vc("What is a vector?", "<p>A list of d numbers: a direction in d-dimensional space. Tokens used in similar "
                     "ways point in similar directions. One coordinate rarely means one concept.</p>"),
                  vc("Embedding dimension", "<p>768 in GPT-2 small; 4,096 in Llama 2 7B; 12,288 in GPT-3 175B.</p>"),
                  vc("Learned, not designed", "<p>E starts random and is trained with the rest of the model. Some models tie it "
                     "to the output head (W_U = Eᵀ).</p>"), cls="c3")
            + vc("Token embedding ≠ contextual hidden state", "<p>E[id] is identical wherever the token appears. Each transformer "
                 "layer mixes in information from earlier tokens, so the hidden states h⁽¹⁾ … h⁽ᴺ⁾ become progressively "
                 "contextual: “bank” in <i>deposited cash at the bank</i> and in <i>sat on the river bank</i> start from the same "
                 "row of E and end as very different vectors.</p>")
            + vc("Not RAG embeddings", "<p>These vectors live <b>inside</b> the LLM, one per token. Document embeddings for search "
                 f"come from a <b>separate embedding model</b>, one vector per chunk {ref('s11')}.</p>"))
    return page("s3", 2, "CHAPTER 2 · EMBEDDINGS · OVERVIEW", "Token embeddings: IDs become vectors",
                "|V| 50,000 · d 768 · T = 6", body)


def s4():
    sent = lambda ws: toks([(w, f"pos {i}") for i, w in enumerate(ws)])  # noqa: E731
    pos = tbl([
        ["Sinusoidal", "added to X, once", "no (fixed formula)", "original Transformer"],
        ["Learned absolute", "added to X, once", "yes (a table)", "GPT-2, BERT"],
        ["RoPE", "rotates Q, K in every layer", "no (fixed angles)", "Llama, Mistral, Qwen, Gemma"],
        ["ALiBi", "distance bias on scores", "no (fixed slopes)", "BLOOM, MPT"],
    ], head=["Method", "Where position enters", "Learned?", "Examples"])
    body = (lead("Attention compares every token with every other, but it has no built-in sense of order. Position has to be "
                 "added, or the model cannot tell who did what to whom.", [("Positions, RoPE", "emb")])
            + vc("The problem", row(sent(["Dog", "bites", "man"]), sent(["Man", "bites", "dog"]))
                 + "<p>Same tokens, opposite meaning. Self-attention on its own is <b>permutation-equivariant</b>: without position "
                   "information, both sentences look like the same set {dog, bites, man}.</p>")
            + vc("The fix", flow([("Token embeddings", "X [T × d]"), ("+ position info", "absolute or relative"),
                                  ("Transformer input", "H₀ [T × d]")], hi=(2,))
                 + "<p>Every token now carries both <b>what</b> it is and <b>where</b> it is.</p>")
            + row(vc("A · Sinusoidal encoding (fixed)", fx("PE(pos, 2i)   = sin(pos / 10000^(2i/d))<br>PE(pos, 2i+1) = cos(pos / 10000^(2i/d))")
                     + "<p>From the original Transformer (2017). A fixed pattern of sine and cosine waves is added to X; nothing "
                       "is learned. Each dimension pair has its own frequency, so every position gets a unique pattern.</p>"),
                  vc("B · Learned absolute positions", fx("P ∈ ℝ^(L_max × d)     H₀ = X + P[0:T]")
                     + "<p>A trained table with one vector per position. Used by GPT-2 (L_max = 1,024) and BERT (512). The model "
                       "can't handle positions past L_max: those rows were never trained.</p>"))
            + vc("C · RoPE · rotary positional embeddings", fx("q′ₘ = R(mθ) qₘ,  k′ₙ = R(nθ) kₙ  ⇒  q′ₘ · k′ₙ depends on (m − n)")
                 + "<p>Not added to X. In every attention layer, each 2-D pair of Q and K is <b>rotated</b> by an angle proportional "
                   "to its position, so scores encode the <b>relative offset</b> between tokens. Used in most decoder-only LLMs "
                   f"(Llama, Mistral, Qwen, Gemma). Tested in code {ref('emb')}.</p>")
            + vc("Four schemes compared", pos)
            + row(vc("Stretching the context window", "<p>RoPE angles can be rescaled (e.g. YaRN) to extend a trained "
                     "window with modest fine-tuning.</p>"),
                  vc("Accepted ≠ well used", f"<p>A 128k window can still recall the middle of a prompt worse than its edges {ref('ctx')}.</p>")))
    return page("s4", 2, "CHAPTER 2 · POSITIONS · OVERVIEW", "Positional information: word order",
                "embeddings + position → input", body)


def s5():
    mask = heat(["The", "best", "lang", "for", "AI", "is"],
                [[1 if j <= i else None for j in range(6)] for i in range(6)], mask_char="−∞")
    mask = mask.replace(">1.00<", ">✓<")
    block = vflow([("Input hidden states H⁽ℓ⁻¹⁾", "[6 × 768]"), "↓", ("RMSNorm / LayerNorm", ""), "↓",
                   ("Masked multi-head self-attention", "details on the next pages"), "↓", ("+ residual", "add the input back"),
                   "↓", ("RMSNorm / LayerNorm", ""), "↓", ("Feed-forward network (MLP)", "d → 4d → d, per token"), "↓",
                   ("+ residual", ""), "↓", ("Output hidden states H⁽ℓ⁾", "[6 × 768] → next block")], hi=(4, 10), add=(6, 12))
    stack = vflow([("H₀ = embeddings + position", ""), "↓", ("Block 1 · MHA → FFN", ""), ("Block 2 · MHA → FFN", ""),
                   ("⋮", ""), ("Block N · MHA → FFN", ""), "↓", ("Final norm → LM head", "")], hi=(7,))
    body = (lead("Every block has the same shape and its own weights. Attention mixes information <b>between</b> tokens; the MLP "
                 "transforms each token <b>on its own</b>; residual adds keep the signal flowing.",
                 [("Blocks", "block"), ("Attention", "attn")])
            + row(vc("One decoder block ℓ (pre-norm)", block
                     + fx("H′ = H + MHA(Norm(H))<br>H_out = H′ + FFN(Norm(H′))")),
                  '<div class="col">' + vc("Stacked blocks", stack
                     + "<p class='note'>N = 12 for GPT-2 small (d 768); N = 32 for Llama 2 7B (d 4,096). Own weights per layer.</p>")
                  + vc("Causal attention mask", mask
                       + "<p class='note'>M_ij = 0 if j ≤ i, else −∞. Rows are queries, columns are keys. Added before softmax "
                         "(e^−∞ = 0), so a token sees only itself and earlier tokens.</p>") + "</div>", cls="w46")
            + row(vc("Residual connections", "<p><code>x + f(x)</code>: each sublayer <b>adds</b> an update to a running "
                     "“residual stream” instead of replacing it, so information and gradients flow through very deep stacks.</p>"),
                  vc("Norm · LayerNorm or RMSNorm", fx("LayerNorm(x) = γ ⊙ (x − μ)/√(σ² + ε) + β<br>RMSNorm(x) = g ⊙ x/√(mean(x²) + ε)")
                     + "<p class='note'>GPT-2 uses LayerNorm; Llama uses the cheaper RMSNorm.</p>"))
            + row(vc("Feed-forward network (MLP)", "<p>Runs on each position separately and holds most of the parameters. "
                     "GPT-2: <code>W₂·GELU(W₁x)</code>. Llama: SwiGLU <code>W₂(SiLU(W₁x) ⊙ W₃x)</code>.</p>"),
                  vc("Hidden states & decoder-only", "<p>Hidden states are the [T × d] activations between blocks, and they are "
                     "contextual. Decoder-only means no encoder and no cross-attention: just N of these blocks.</p>")))
    return page("s5", 3, "CHAPTER 3 · TRANSFORMER · OVERVIEW", "The decoder block, stacked N times",
                "pre-norm · [T × d] in and out", body)


A = [[1.00], [.45, .55], [.10, .52, .38], [.05, .18, .47, .30], [.04, .12, .30, .24, .30], [.03, .24, .38, .04, .27, .04]]


def s6():
    rows = [r + [None] * (6 - len(r)) for r in A]
    body = (lead("Each token asks a question (query), every token advertises what it holds (key), and the answer is a weighted "
                 "mix of their contents (values).", [("Attention + code", "attn")])
            + row(vc("Three learned projections", vflow([("Input hidden states X", "[6 × 768], after norm"), "↓"])
                     + flow([("Q", "[6 × 64]"), ("K", "[6 × 64]"), ("V", "[6 × 64]")])
                     + "<p class='note'>Q = X·W_Q, K = X·W_K, V = X·W_V, with W_Q, W_K, W_V ∈ ℝ^(768×64) per head, learned.</p>"),
                  vc("Scaled dot-product attention", fx("Attention(Q, K, V) = softmax( QKᵀ / √d_k + M ) · V")
                     + f"<p>M = causal mask {ref('s5')}. Textbooks often omit M; decoder-only models always apply it.</p>"))
            + row(vc("Query · what am I looking for?", "<p>The current token's request. “is” looks for what is being described: "
                     "“the best language for AI”.</p><p class='note'><b>Analogy:</b> the search you type into a filing system.</p>"),
                  vc("Key · what do I offer?", "<p>Each token's label, compared with every query by a dot product.</p>"
                     "<p class='note'><b>Analogy:</b> the title on each file's tab.</p>"),
                  vc("Value · what I contribute", "<p>The content actually mixed into the output, in proportion to the attention "
                     "weight.</p><p class='note'><b>Analogy:</b> what's inside the files you open.</p>"), cls="c3")
            + row(vc("Step by step", steps([
                "<b>Q × Kᵀ → raw scores</b> <code>[6×64]·[64×6] = [6×6]</code>",
                "<b>Scale</b>: ÷ √d_k = √64 = 8",
                "<b>Add causal mask</b>: −∞ above the diagonal",
                "<b>Row-wise softmax</b> → weights A; each row sums to 1",
                "<b>A × V</b> → weighted sum of values <code>[6×6]·[6×64] = [6×64]</code>"])),
                  vc(f"Attention weights A {ILL}", heat(["The", "best", "lang", "for", "AI", "is"], rows)
                     + "<p class='note'>Rows are queries, columns are keys; each row sums to 1. Grey cells are masked future tokens.</p>"))
            + row(vc("Why divide by √d_k?", "<p>Dot products of d_k-dim vectors grow with d_k. Large scores make softmax nearly "
                     "one-hot and shrink gradients; scaling keeps them near unit variance.</p>"),
                  vc("Reading the last row", "<p>The query for “is” puts most weight on <b>“language” (.38)</b>, <b>“AI” (.27)</b> "
                     "and <b>“best” (.24)</b>: exactly the context needed to predict “␣Python”.</p>"),
                  vc("Self-attention in one line", "<p>Every token builds its new representation as a <b>weighted mix of earlier "
                     "tokens' values</b>, with weights set by how well its query matches their keys.</p>"), cls="c3")
            + vc("Why long prompts get expensive", "<p>Scores are T × T per head per layer: 36 here, but 8,192² ≈ <b>67 million</b> "
                 f"for an 8k prompt; doubling T quadruples the work. Worked by hand, with tested NumPy {ref('attn')}.</p>"))
    return page("s6", 3, "CHAPTER 3 · ATTENTION · OVERVIEW", "Self-attention with query, key and value",
                "one head · d_k = 64 · T = 6", body)


def s7():
    strip = '<div class="strip">' + "".join(f"<div>h{i}</div>" for i in range(1, 13)) + "</div>"
    body = (lead("One wide attention is split into 12 narrow ones that run in parallel, each free to learn a different kind "
                 "of relation; their outputs are stitched back together.", [("Heads, GQA", "block")])
            + vc("How the dimensions flow through one attention layer",
                 flow([("X", "[6 × 768] hidden states"), ("× W_Q, W_K, W_V", "each [768 × 768]"), ("Q, K, V", "[6 × 768] each")])
                 + strip + "<p class='note' style='text-align:center'>split into 12 heads, each [6 × 64] · each runs attention on "
                           "its own, in parallel</p>"
                 + flow([("Concat", "[6 × 768]"), ("× W_O", "[768 × 768]"), ("Out", "[6 × 768]")], hi=(2,)))
            + row(vc("1 · Project", "<p><code>X[6×768] · W_Q[768×768] → Q[6×768]</code>; same for K and V. W_Q is just 12 "
                     "per-head [768×64] matrices side by side.</p>"),
                  vc("2 · Split", "<p>Reshape Q, K, V → 12 heads × [6×64]. No new maths: the same numbers, regrouped per head.</p>"))
            + row(vc("3 · Attend in parallel", "<p>Per head: <code>softmax(QᵢKᵢᵀ/8 + M)Vᵢ → [6×64]</code>. Each head has its own "
                     f"6×6 weight pattern {ref('s6')}.</p>"),
                  vc("4 · Concat + project", "<p><code>[6×768] · W_O[768×768] → [6×768]</code>. Back to d_model, ready for the "
                     f"residual add {ref('s5')}.</p>"))
            + vc("The formulas", fx("headᵢ = Attention(X·W_Qᵢ, X·W_Kᵢ, X·W_Vᵢ)<br>MHA(X) = Concat(head₁, …, head₁₂) · W_O    (d_k = 768 / 12 = 64)")
                 )
            + row(vc("Why several heads?", "<p>Each head has its own projections, so different heads can track different relations: "
                     "syntax, coreference, nearby position. This is a learned tendency, not a guarantee.</p>"
                     "<p>Splitting 768 into 12 × 64 costs about the same as one full-width head.</p>"),
                  vc("Variants for faster serving", "<p><b>MQA</b> and <b>GQA</b> let several query heads share one key/value head. "
                     "Quality stays close, and the memory needed to cache keys and values during generation drops sharply. "
                     f"Numbers side by side {ref('s10')}.</p>"))
            + row(vc("Parameter count of one attention layer", fx("W_Q, W_K, W_V, W_O: 4 × (768 × 768)<br>= 2,359,296 weights per layer<br>"
                                                                  "× 12 layers ≈ 28.3 M")
                     ),
                  vc("Shapes for one head", tbl([["X", "[6 × 768]"], ["W_Qᵢ, W_Kᵢ, W_Vᵢ", "[768 × 64] each"], ["Qᵢ, Kᵢ, Vᵢ", "[6 × 64]"],
                                                 ["scores, weights", "[6 × 6]"], ["headᵢ output", "[6 × 64]"]]))))
    return page("s7", 3, "CHAPTER 3 · MULTI-HEAD · OVERVIEW", "Multi-head attention: many views in parallel",
                "d 768 = 12 heads × 64", body)


PRED = [(" Python", .75, 11.71), (" JavaScript", .12, 9.88), (" R", .08, 9.47), (" Julia", .05, 9.00)]


def s8():
    rows = tbl([[t.replace(" ", "␣"), f"{z:.2f}", f"{p:.2f}"] for t, p, z in PRED], head=["token", "logit z", "probability p"])
    body = (lead("The last position's hidden state is turned into one score per vocabulary entry, and softmax turns the scores "
                 "into probabilities. This is the model's actual output.", [("Sampling", "samp")])
            + row(vc("From hidden state to probabilities", vflow([("Hidden state h_T", "[1 × 768] at “␣is”"), "↓", ("Final norm", ""),
                                                                  "↓", ("LM head W_U", "[768 × 50,000]"), "↓",
                                                                  ("Logits z", "[1 × 50,000]"), "↓", ("Softmax", ""), "↓",
                                                                  ("Probabilities p", "[1 × 50,000] · Σ = 1")], hi=(10,))),
                  vc(f"Next token after “The best language for AI is” {ILL}",
                     bars([(t.replace(" ", "␣"), p, f"{p:.2f}") for t, p, _ in PRED]) + rows
                     + "<p class='note'>For readability the softmax is shown over these 4 candidates only; the real one spans "
                       "all 50,000 vocabulary entries.</p>"
                     + fx("pᵢ = e^zᵢ / Σⱼ e^zⱼ     next-token model: P(x_t+1 | x_1 … x_t)")), cls="w46")
            + vc("Small gaps, big differences", "<p>Python beats JavaScript by 1.83 in logit, and e^1.83 ≈ 6.2, so Python is about "
                 "<b>6× more likely</b> (0.75 vs 0.12). Softmax turns differences into ratios.</p>")
            + row(vc("What logits are", "<p>Raw, unnormalised scores, one per vocabulary entry, from a single linear layer: "
                     "<code>z = h_T · W_U</code>.</p>"),
                  vc("Logits are not probabilities", "<p>They can be negative, bigger than 1, and they don't sum to 1. Only softmax "
                     "produces a probability distribution.</p>"))
            + row(vc("Softmax conversion", "<p>Exponentiate, then normalise. The ranking is kept, every value lands in (0, 1), "
                     "and they sum to exactly 1.</p>"),
                  vc("Vocabulary-wide", "<p>Every token gets some probability, even implausible ones. That long tail is why "
                     f"decoding filters exist {ref('s9')}.</p>"))
            + row(vc("Next-token prediction", "<p>The training goal: maximise p of the true next token (cross-entropy loss) at "
                     f"every position, all in parallel {ref('pre')}.</p>"),
                  vc("Autoregressive generation", "<p>At inference only the last position's logits matter. The chosen token is "
                     "appended and the model runs again.</p>"))
            + vc("The LM head and log-probabilities", "<p>The LM head alone is 768 × 50,000 = <b>38.4 M</b> weights, often tied to E. "
                 "Many APIs also return <code>logprobs</code> (−ln 0.75 = 0.29): a cheap confidence signal for routing.</p>"))
    return page("s8", 4, "CHAPTER 4 · LOGITS · OVERVIEW", "Logits and next-token prediction",
                "hT · W_U → softmax", body)


def s9():
    temp = tbl([["T 0.5", ".960", ".025", ".011", ".004"], ["T 1.0", ".750", ".120", ".080", ".050"],
                ["T 2.0", ".504", ".202", ".164", ".130"]], head=["", "Python", "JS", "R", "Julia"])
    body = (lead("Decoding turns the probabilities into one chosen token, then back into text. These settings change <b>how a "
                 "token is picked</b>, never the weights or the architecture.", [("Sampling", "samp"), ("Stops, context", "ctx")])
            + row(vc("A · Greedy decoding", "<p>Always take the most likely token: argmax pᵢ. Deterministic; can get repetitive.</p>"
                     + bars([("Python", .75, "pick"), ("JavaScript", .12, ".12"), ("R", .08, ".08"), ("Julia", .05, ".05")])),
                  vc("B · Temperature T", "<p>Rescale logits first: softmax(z / T). T &lt; 1 sharper, T &gt; 1 flatter, T → 0 ≈ greedy.</p>"
                     + temp))
            + row(vc("C · Top-k sampling (k = 2)", "<p>Keep only the k most likely tokens, renormalise, then sample.</p>"
                     + bars([("Python", .862, ".862"), ("JavaScript", .138, ".138"), ("R", 0, "0"), ("Julia", 0, "0")])),
                  vc("D · Top-p / nucleus (p = 0.9)", "<p>Keep the smallest set whose cumulative p ≥ 0.9 (.75, .87, .95 ✓), "
                     "renormalise, sample.</p>"
                     + bars([("Python", .789, ".789"), ("JavaScript", .126, ".126"), ("R", .084, ".084"), ("Julia", 0, "0")])))
            + vc("The decoding pipeline", flow([("Logits z", ""), ("÷ temperature", ""), ("top-k / top-p filter", ""),
                                                ("softmax & sample", ""), ("append, feed back", "")], hi=(3,))
                 + "<p class='note'>Top-k <b>sampling</b> counts tokens; top-k <b>retrieval</b> in RAG counts document chunks. "
                   "Different k.</p>")
            + row(vc("Output & detokenization", vflow([("Selected token ID", "13325 (cl100k)"), "↓",
                                                       ("Detokenizer", "ID → token → bytes → UTF-8"), "↓",
                                                       ("The best language for AI is Python", "")], hi=(4,))
                     + "<p class='note'>Byte-level tokens can split a multi-byte character, so detokenizers buffer bytes until "
                       "they form valid UTF-8.</p>"),
                  vc("The autoregressive loop", steps(["Forward pass on the new token", "Logits → probabilities",
                                                       "Select the next token", "Detokenize & stream",
                                                       "Append, reuse KV cache, repeat"])
                     + "<p><b>Stop when:</b> an end token appears · max new tokens reached · a stop sequence matches · "
                       "(in agents) a tool call ends the turn.</p>"))
            + vc("Which setting when (starting points)", tbl([["Tool calls, extraction", "T 0–0.2, near greedy"],
                                                         ["Chat, Q&amp;A, RAG answers", "T 0.2–0.7, top-p 0.9"],
                                                         ["Brainstorming, writing", f"T 0.8–1.2, top-p 0.95 · more {ref('ctx')}"]])))
    return page("s9", 4, "CHAPTER 4 · DECODING · OVERVIEW", "Decoding the next token, and back to text",
                "Python .75 · JS .12 · R .08 · Julia .05", body)


def s10():
    cols = SP + ["␣Python"]
    kv = ('<table class="kv"><tr><th></th>' + "".join(f"<th>{c}</th>" for c in cols) + "</tr>"
          + "<tr><th>K</th>" + "".join(f'<td class="c">k{i}</td>' for i in range(1, 7)) + '<td class="n">k7 new</td></tr>'
          + "<tr><th>V</th>" + "".join(f'<td class="c">v{i}</td>' for i in range(1, 7)) + '<td class="n">v7 new</td></tr></table>')
    pd = tbl([["Tokens", "whole prompt", "one per step"], ["Maths", "matrix × matrix", "matrix × vector"],
              ["Bottleneck", "compute", "memory bandwidth"], ["Sets", "time to first token", "tokens per second"]],
             head=["", "Prefill", "Decode"])
    share = row(vc("MHA · 1 K/V per query", '<div class="dots">' + "<i></i>" * 32 + "</div><p>32 KV heads → <b>512 KiB/token</b> · baseline</p>"),
                vc("GQA · groups share", '<div class="dots">' + "<i></i>" * 8 + "</div><p>8 KV heads → <b>128 KiB/token</b> (4× less) · Llama 2 70B, Llama 3</p>"),
                vc("MQA · all share one", '<div class="dots"><i></i></div><p>1 KV head → <b>16 KiB/token</b> (32× less) · some quality loss</p>'),
                cls="c3")
    body = (lead("Generation would redo the whole prompt for every new token. The KV cache keeps each past token's keys and "
                 "values, so each step only computes the new token.", [("Prefill/decode", "infer"), ("Cache memory", "kv")])
            + vc("Two phases", flow([("Prompt", "T = 6"), ("PREFILL", "all at once"), ("KV cache", "per layer, head"),
                                     ("DECODE ↺", "1 token / step"), ("Output", "␣Python …")], hi=(1, 3)))
            + row(vc(f"Decode step 7 · one layer, one head {ILL}", kv
                     + "<p>k₁…v₆ were cached during prefill: reused, not recomputed. Only the new token “␣Python” is projected "
                       "(q₇, k₇, v₇), and k₇, v₇ are appended. No mask needed: every cached token is in the past.</p>"
                     + fx("a = softmax(q₇ [k₁ … k₇]ᵀ / √d_k)  ⇒  o₇ = Σⱼ aⱼ vⱼ")),
                  '<div class="col">' + vc("What gets cached", "<p>K and V for every layer, every KV head, every past position of "
                                           "this request. Not weights, not Q.</p>")
                  + vc("Why Q is not cached", "<p>A query is used once, for its own token's output. Future tokens bring new "
                       "queries but must read all past K and V.</p>")
                  + vc("Not memory", "<p>The cache is freed when the request ends and never changes the weights. (Prefix "
                       f"caching can reuse an identical prompt start {ref('kv')}.)</p>") + "</div>", cls="w64")
            + row(vc("Prefill vs decode", pd),
                  vc("KV-cache memory (approximate)", fx("bytes = 2 × layers × kv_heads × d_head<br>× seq_len × batch × bytes/elem")
                     + "<p>Llama-2-7B-like (32 layers, 32 KV heads, d_head 128, fp16): <b>0.5 MiB per token</b>, so 2 GiB for one "
                       "4,096-token sequence. Grows linearly with context and batch.</p>"))
            + vc("Sharing K/V heads · cache size ∝ number of K/V heads", share))
    return page("s10", 4, "CHAPTER 4 · KV CACHE · OVERVIEW", "The KV cache: generating text efficiently",
                "prefill once, decode many", body)


def s12():
    loop = (flow([("User request", "“Book a table”"), ("Orchestrator", "loop · state"), ("LLM", "text or a tool call")], hi=(1,))
            + flow([("Tool call", "name + JSON args"), ("Validate", "schema · permissions"), ("Execute", "async · timeout · retry")])
            + flow([("Tool result", "JSON / text, back to the LLM"), ("No tool call?", "the LLM is done"),
                    ("Final response", "streamed token by token")], hi=(2,)))
    guard = tbl([
        ["Timeouts", "each tool call gets a deadline; a hung API can't stall the loop"],
        ["Retries", "429 / 5xx / timeouts with exponential backoff, for idempotent calls only"],
        ["Error handling", "errors become structured results the LLM can react to"],
        ["Validation repair", "return Pydantic field errors for 1–2 fix attempts"],
        ["Max iterations", "cap tool loops (e.g. 10) plus token, time and cost budgets"],
        ["Permissions", "check scopes and allow-lists; ask a human for destructive actions"],
    ])
    code_ = ('<pre>class GetWeather(BaseModel):\n    city: str\n    unit: Literal["c", "f"] = "c"\n\n'
             '# the LLM emits:\n{"name": "get_weather",\n "arguments": {"city": "Delhi"}}\n\n'
             'args = GetWeather.model_validate(\n    call.arguments)\nresult = await weather_api(args)</pre>')
    body = (lead("The LLM only <b>proposes</b>; the orchestrator, your code, <b>executes</b>. It runs the tools the model asks for, "
                 "checks every step, and loops until the model answers without a tool call.",
                 [("Tool calling", "struct"), ("Injection", "inj")])
            + vc("The agent loop", loop + "<p class='note'>The loop repeats until the LLM answers without a tool call, or a limit "
                                          "(iterations, tokens, time, cost) is hit. Result → context → LLM again.</p>")
            + vc("Production guardrails: the orchestrator enforces these, not the LLM", guard)
            + row(vc("Pydantic + JSON Schema = contract", code_
                     + "<p class='note'>Invalid arguments never reach the tool: the field errors go back to the LLM instead.</p>"),
                  '<div class="col">' + row(vc("Tool calling", "<p>The LLM only emits a structured request; the orchestrator "
                                               "executes it.</p>"),
                                            vc("RAG as a tool", f"<p>Retrieval {ref('s11')} is often a tool the agent decides to call.</p>"))
                  + row(vc("Agent state", "<p>History and tool results live in the orchestrator. The LLM is stateless.</p>"),
                        vc("Async execution", "<p>Independent tool calls run concurrently (TaskGroup / gather) " + ref("py-async1") + ".</p>"))
                  + row(vc("Streaming", "<p>Tokens reach the user as they're decoded, e.g. over server-sent events.</p>"),
                        vc("MCP", "<p>Model Context Protocol: an open standard for calling tools on external servers.</p>"))
                  + "</div>"))
    return page("s12", 6, "CHAPTER 6 · AGENTS · OVERVIEW", "Agentic AI: the LLM inside a system",
                "the LLM proposes · the orchestrator executes", body)


def s11():
    idx = (flow([("Documents", "PDF, HTML, wiki"), ("Chunking", "512 tokens, 64 overlap"), ("Embedding model", "separate encoder")])
           + flow([("Dense vectors", "1 per chunk · 768-d"), ("Vector database", "vector + text + metadata")], hi=(1,)))
    q1 = flow([("User query", "“refund policy?”"), ("Dense search", "embed · cosine · ANN"), ("Sparse search", "BM25 · exact terms, IDs"),
               ("Fusion", "merge lists (RRF)")], hi=(3,))
    q2 = (flow([("Reranking", "cross-encoder"), ("Top-k chunks", "k = 5"), ("Build the prompt", "chunks + question")])
          + flow([("LLM", f"pp. {{{{p:s2}}}}–{{{{p:s10}}}}"), ("Grounded response", "cites sources")], hi=(1,)))
    emb = tbl([["From", "the LLM's E", "own embedding model"], ["Unit", "per token", "per chunk"], ["Use", "model input", "search"]],
              head=["", "Token", "Document"])
    body = (lead("RAG puts fresh or private knowledge into the context at question time: find the relevant passages, add them "
                 "to the prompt, and ask the model to answer from them.", [("Road to RAG", "rag"), ("Cosine", "emb")])
            + vc("Indexing · offline, ahead of time", idx)
            + vc("Query · online, per request · hybrid retrieval in parallel", q1 + q2)
            + vc("Why hybrid + rerank", "<p>BM25 catches exact terms (error codes, SKUs, names) that embeddings blur; dense search "
                 "catches paraphrases. A slower but more precise cross-encoder then rescores only the few dozen fused candidates.</p>")
            + row(vc("Document vs token embeddings", emb),
                  vc("Cosine similarity", fx("A·B / (‖A‖ ‖B‖)") + "<p>From −1 to 1; measures angle, ignores length.</p>"),
                  vc("Chunking & overlap", "<p>Split documents into pieces; overlap keeps boundary sentences intact in at "
                     "least one chunk.</p>"), cls="c3")
            + row(vc("Vector databases", "<p>Store vectors with text and metadata; approximate indexes (HNSW, IVF) find neighbours "
                     "fast. E.g. FAISS, pgvector, Qdrant.</p>"),
                  vc("Semantic retrieval", "<p>Matches meaning, not exact words: “car” ≈ “automobile”.</p>"),
                  vc("Metadata", "<p>Source, title, page, date, permissions: filter results, enforce access control, "
                     "cite sources.</p>"), cls="c3")
            + vc("Why RAG", "<p>Gives the LLM fresh or private knowledge without retraining. Reduces, but doesn't eliminate, "
                 f"hallucination. Top-k <b>retrieval</b> counts chunks; top-k <b>sampling</b> counts tokens {ref('s9')}.</p>"))
    return page("s11", 6, "CHAPTER 6 · RAG · OVERVIEW", "RAG: retrieval-augmented generation",
                "find relevant text, add it to the prompt", body)


def pages():
    out = [s1(), s13(), s2(), s3(), s4(), s5(), s6(), s7(), s8(), s9(), s10(), s12(), s11()]
    for p in out:
        p["cls"] = "vis"
    return out
