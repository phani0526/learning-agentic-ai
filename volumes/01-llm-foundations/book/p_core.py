from kit import card, code, col, flow, mm, ol, page, raw, ref, row, sheet, see, tbl, ul


# ============================================================ CHAPTER 2
def tok1():
    why = tbl([
        ["characters", "≈100 symbols, never unknown", "sequences 4× longer: slow, expensive attention"],
        ["whole words", "short sequences", "vocabulary explodes; typos and new words are unknown"],
        ["<b>sub-words</b>", "common words = 1 token, rare words = pieces", "the sweet spot every LLM uses"],
    ], head=["Unit", "Upside", "Downside"], key=False)
    special = tbl([
        ["&lt;|endoftext|&gt;", "end of a document (GPT family)"],
        ["&lt;|im_start|&gt; &lt;|im_end|&gt;", "role boundaries in ChatML chat templates " + ref("sft")],
        ["&lt;s&gt; &lt;/s&gt; · BOS/EOS", "begin / end of sequence (Llama, Mistral…)"],
        ["PAD", "fills short sequences in a training batch"],
        ["tool / image markers", "model-specific: tool calls, images, thinking blocks"],
    ])
    families = tbl([
        ["Byte-level BPE", "GPT-2/3/4, GPT-4o, Llama 3", "tiktoken, HF tokenizers"],
        ["SentencePiece (BPE or Unigram)", "Llama 2, T5, Gemma, Mistral", "sentencepiece"],
        ["WordPiece", "BERT-style encoders", "HF tokenizers"],
    ], head=["Algorithm", "Used by", "Library"], key=False)
    vocab = tbl([
        ["gpt2", "50,257", "GPT-2, GPT-3"],
        ["cl100k_base", "100,277", "GPT-3.5 / GPT-4 era, text-embedding-3"],
        ["o200k_base", "200,019", "GPT-4o and newer <span class='vf'>verify</span>"],
        ["Llama 3", "≈128,000", "Meta Llama 3.x (tiktoken-based BPE) <span class='vf'>verify</span>"],
    ], head=["Vocabulary", "Size", "Used by"])
    body = (mm("the model never sees characters or words, only <b>integer token IDs</b> from a fixed vocabulary. Context limits, "
               "pricing, latency and many odd failures (spelling, arithmetic, non-English cost) are tokenizer effects, not "
               f"model stupidity. {sheet(2)}")
            + row(card("Why sub-words?", why, "basic"),
                  card("BPE training in five steps", ol([
                      "Start from the 256 byte values: any UTF-8 text is representable, so there is <b>no unknown token</b>.",
                      "Pre-split text with a regex (words, numbers in groups of ≤3, punctuation, spaces attach to the next word).",
                      "Count every adjacent pair of symbols across the corpus.",
                      "Merge the most frequent pair into a new symbol; record the merge rule.",
                      "Repeat until the vocabulary reaches its target size (50k–200k)."])
                       + "<p class='note'>Encoding new text replays the merge rules in the order they were learned.</p>", "basic"))
            + row(card("A toy BPE trainer", code("c05_tokens.py", "bpe")
                       + raw("[(b'l', b'o'), (b'lo', b'w'), (b' ', b'low')]", out=True)
                       + "<p class='note'>Real output. Merge 1 joins the most frequent pair <code>l+o</code>; merge 2 builds "
                         "<code>low</code>; merge 3 attaches the leading space, which is why <code>' low'</code> and <code>'low'</code> "
                         "become different tokens. Cost: O(merges × n) here; real trainers use heaps and run in Rust.</p>",
                       "core", tested=True),
                  col(card("Special tokens", special
                           + "<p class='note'>Added outside BPE. They mark documents, roles and tools, so user text must never be "
                             f"allowed to produce them {ref('tok2')}.</p>", "core"),
                      card("Vocabulary sizes", vocab
                           + "<p class='note'>Bigger vocabulary → fewer tokens per text (cheaper, longer effective context) "
                             "but a bigger embedding table and LM head.</p>", "advanced")), cls="w64")
            + row(card("Tokenizer families", families, "advanced"),
                  card("Interview check", ul([
                      "Why sub-words rather than words or characters?",
                      "Why does byte-level BPE never produce an unknown token?",
                      "Why do the same words cost different amounts on two providers?",
                      "Why is a model's tokenizer tied to the model forever?"]), "expert")))
    return page("tok1", 2, "CHAPTER 2 · TOKENS · PART 1 OF 2", "Tokenization and BPE", "byte-level BPE · special tokens", body)


def tok2():
    effects = tbl([
        ["'strawberry'", "3 tokens: <code>str · aw · berry</code>", "the model never sees letters: counting r's is hard"],
        ["' strawberry'", "1 token (leading space)", "space changes the token: matters for classifiers"],
        ["'12345678'", "3 tokens: <code>123 · 456 · 78</code>", "digits chunked by 3: arithmetic is unreliable → give it a tool"],
        ["'1,234,567.89'", "7 tokens", "formatted numbers cost more"],
        ["4-space code indent", "<code>'   '</code> + <code>' return'</code>", "code and whitespace are token-hungry"],
        ["a URL", "8 tokens for <code>https://example.com/a?b=c</code>", "long IDs and URLs eat the context budget"],
    ], head=["Input (cl100k)", "Tokens", "Consequence"])
    body = (row(card("Explore any text, token by token", code("c05_tokens.py", "explore")
                     + raw("""   3404  'Token'
   2065  'ization'
   4536  ' isn'
    956  "'t"
  11204  ' magic'
      0  '!'""", out=True), "basic", tested=True),
                col(card("The running example", raw("""The best language for AI is Python
cl100k: 791 1888 4221 369 15592 374 13325
o200k : 976 1636 6439 395 20837 382 26534""", out=True)
                         + "<p>7 tokens in both, but <b>different IDs</b>: IDs mean nothing outside their own vocabulary. "
                           f"Note the leading spaces: <code>' best'</code>, <code>' Python'</code>. {sheet(2)}</p>", "basic"),
                    card("Rules of thumb (English)", ul([
                        "1 token ≈ 4 characters ≈ ¾ of a word; 100 tokens ≈ 75 words",
                        "1 page of prose ≈ 500 tokens; code and JSON cost more",
                        "Always count with the <b>model's own</b> tokenizer before budgeting",
                        "Chat formatting adds a few tokens per message (role markers)"]), "basic", "fill")), cls="w64")
            + row(card("Same meaning, different price", code("c05_tokens.py", "compare")
                       + raw("""English  chars= 37  cl100k=  7  o200k=  7
Hindi    chars= 28  cl100k= 28  o200k=  8
Telugu   chars= 36  cl100k= 63  o200k= 15
JSON     chars= 41  cl100k= 13  o200k= 13""", out=True)
                       + "<p class='note'>Real output. Telugu costs <b>9×</b> English on cl100k and ≈2× on o200k: newer vocabularies "
                         "cover more scripts. Non-English users pay more, wait longer and fit less in the context.</p>", "core", tested=True),
                  card("Budgets and special-token safety", code("c05_tokens.py", "budget")
                       + "<p class='note'>Tested: by default <code>enc.encode('&lt;|endoftext|&gt;')</code> <b>raises</b>; with "
                         "<code>disallowed_special=()</code> it becomes ordinary text (several tokens). Cutting on token boundaries "
                         "keeps the result valid; cutting characters can split a multi-byte character.</p>", "advanced", tested=True), cls="w64")
            + row(card("Surprises that bite agents", effects, "advanced"),
                  card("Interview check", ul([
                      "Why can't an LLM reliably count the letters in a word?",
                      "Your Hindi chatbot costs 3× the English one. Why, and what can you do?",
                      "How would you keep a 200-page document inside a 32k context?",
                      "What could go wrong if user text can produce special tokens?"]), "expert"), cls="w64"))
    return page("tok2", 2, "CHAPTER 2 · TOKENS · PART 2 OF 2", "tiktoken in practice", "tiktoken 0.14 · cl100k · o200k", body)


def emb():
    cosv = tbl([
        ["≈ 1", "same direction: very similar meaning"],
        ["≈ 0", "unrelated (orthogonal)"],
        ["≈ −1", "opposite direction (rare in practice)"],
    ], head=["cos θ", "Meaning"])
    kinds = tbl([
        ["What", "first layer of an LLM: one vector per token", "separate embedding model: one vector per text"],
        ["Shape", "<code>[T × d_model]</code>, e.g. 7 × 4096", "<code>[d]</code>, e.g. 384–3072 per chunk"],
        ["Used for", "input to the transformer blocks", "<b>search, RAG, clustering, dedup</b>"],
        ["Trained by", "next-token loss, with the LLM", "<b>contrastive</b>: matching (query, passage) pairs pulled together"],
    ], head=["", "Token embeddings", "Sentence / text embeddings"], key=False)
    pos = tbl([
        ["Sinusoidal", "add fixed sin/cos waves", "original Transformer (2017)", "no parameters; weak beyond training length"],
        ["Learned absolute", "add a learned vector per position", "GPT-2, BERT", "hard cap at max positions"],
        ["<b>RoPE</b>", "rotate Q and K by angle ∝ position", "Llama, Qwen, Mistral, most open models", "relative by construction; extendable (YaRN)"],
        ["ALiBi", "distance penalty on attention scores", "BLOOM, MPT", "extrapolates well; less common now"],
    ], head=["Scheme", "How", "Used by", "Trade-off"], key=False)
    body = (row(card("From ID to vector: a table lookup", code("c06_model.py", "lookup")
                     + "<p>The embedding matrix <b>E</b> has one learned row per vocabulary token "
                       "(<code>vocab × d_model</code>, e.g. 100k × 4096 ≈ 400M numbers). Looking up a token is reading its row: "
                       f"O(d), no arithmetic. Rows are learned by backprop, so tokens used in similar contexts end up close. {sheet(3)}</p>",
                     "basic", tested=True),
                card("Similarity = cosine of the angle", code("c06_model.py", "cosine") + cosv, "core", tested=True), cls="w46")
            + card("Two different things are called “embeddings”", kinds
                   + f"<p class='note'>RAG uses the <b>right-hand column</b>. Vectors from two different embedding models are not comparable: "
                     f"re-embed everything when you switch models {ref('rag')}.</p>", "core")
            + row(card("Why position must be added", "<p>Attention compares every token with every other token, but the maths "
                       "is a <b>set</b> operation: shuffle the inputs and the outputs shuffle the same way. “Dog bites man” and "
                       f"“man bites dog” would look identical. {sheet(4)}</p>" + code("c06_model.py", "sinusoid"), "basic", tested=True),
                  card("RoPE: rotate, so only distance matters", code("c06_model.py", "rope")
                       + "<p class='note'>Tested: <code>rope(q,5)·rope(k,2) == rope(q,13)·rope(k,10)</code>. The score depends only "
                         "on the gap (3), and rotation keeps vector length.</p>", "advanced", tested=True))
            + card("Positional schemes", pos, "advanced")
            + row(card("Why agent builders care", ul([
                "Long context is not uniform: models often recall the <b>start and end</b> of a prompt better than the middle "
                "(“lost in the middle”, Liu et al., 2023). Put key instructions and evidence at the edges " + ref("ctx"),
                ]), "advanced"),
                  card("Interview check", ul([
                      "Why does a transformer need positional information at all?",
                      "What does RoPE encode that absolute schemes don't?",
                      ]), "expert")))
    return page("emb", 2, "CHAPTER 2 · EMBEDDINGS & POSITIONS", "Vectors with meaning and order", "NumPy · cosine · RoPE", body)


# ============================================================ CHAPTER 3
def attn():
    qkv = tbl([
        ["Query", "what am I looking for?", "<code>' is'</code> looks for what is being described"],
        ["Key", "what do I offer to a query?", "<code>' language'</code> advertises “I am the topic”"],
        ["Value", "what do I pass on if chosen?", "the content mixed into the output"],
    ], head=["Vector", "Question it answers", "In “The best language for AI is”"])
    cost = tbl([
        ["Scores QKᵀ", "O(n²·d)", "every token vs every earlier token"],
        ["Weights × V", "O(n²·d)", "same again"],
        ["Memory", "O(n²) per head", "the score matrix (FlashAttention avoids storing it)"],
        ["Doubling prompt", "≈ 4× attention work", "why long context is expensive"],
    ], head=["Step", "Cost", "Note"])
    body = (mm("each token builds its new representation as a <b>weighted mix of earlier tokens' values</b>; the weights come "
               f"from how well its <b>query</b> matches their <b>keys</b>. {sheet(6)} {sheet(13)}")
            + row(card("Q, K, V in plain words", qkv
                       + "<p class='note'>All three are learned projections of the same input: <code>Q = X·W_Q</code>, "
                         "<code>K = X·W_K</code>, <code>V = X·W_V</code>.</p>", "basic"),
                  card("The formula", raw("Attention(Q, K, V) = softmax( Q·Kᵀ / √d_k  +  M ) · V") + ol([
                      "<b>Q·Kᵀ</b>: raw relevance of every pair, shape [n × n]",
                      "<b>÷ √d_k</b>: dot products grow with dimension; scaling keeps softmax from going one-hot (vanishing gradients)",
                      "<b>+ M</b>: causal mask, −∞ above the diagonal, so a token never sees the future",
                      "<b>softmax</b> per row: weights that sum to 1",
                      "<b>× V</b>: weighted sum of values"]), "core"))
            + row(card("Single-head causal attention in NumPy", code("c06_model.py", "attention"), "core", tested=True),
                  col(card("What the tests prove", ul([
                      "Every row of weights sums to 1",
                      "Every weight above the diagonal is exactly 0",
                      "<b>Causality</b>: changing the last token leaves all earlier outputs identical. This is what makes "
                      f"generation one-token-at-a-time and the KV cache valid {ref('infer')}"]), "core"),
                      card("Mask, as a picture", raw("""        The best lang for  AI  is
The      ■
best     ■    ■
language ■    ■    ■
for      ■    ■    ■    ■
AI       ■    ■    ■    ■    ■
is       ■    ■    ■    ■    ■    ■""", out=True), "basic")), cls="w64")
            + row(card("Cost: quadratic in length", cost, "advanced"),
                  card("Interview check", ul([
                      "Explain Q, K and V without using the words query, key, value.",
                      "Why divide by √d_k? What breaks without it?",
                      "What does the causal mask do, and what would break without it?",
                      "Why is attention O(n²), and what does that mean for long-context agents?"]), "expert")))
    return page("attn", 3, "CHAPTER 3 · TRANSFORMER · PART 1 OF 2", "Self-attention", "NumPy · one head · causal", body)


def block():
    heads = tbl([
        ["MHA", "every query head has its own K/V head", "most memory; original Transformer, GPT-2"],
        ["GQA", "groups of query heads share one K/V head", "Llama 3 (32 Q / 8 KV), Qwen, Mistral"],
        ["MQA", "all query heads share one K/V head", "smallest KV cache; some quality loss"],
    ], head=["Type", "Idea", "Where / trade-off"])
    sizes = tbl([
        ["GPT-2 small", "12", "768", "12", "≈124M"],
        ["Llama-3-8B-class", "32", "4096", "32 Q / 8 KV", "≈8B"],
        ["70B-class", "80", "8192", "64 Q / 8 KV", "≈70B"],
    ], head=["Model", "Layers N", "d_model", "Heads", "Params"])
    body = (row(card("One decoder block (pre-norm, as in modern LLMs)",
                     flow([("x", "token vectors"), ("RMSNorm", ""), ("Multi-head attention", "mix across tokens"), ("+ x", "residual")], hi=(2,))
                     + flow([("x", "updated"), ("RMSNorm", ""), ("Feed-forward (SwiGLU)", "per token, ≈ 2/3 of params"), ("+ x", "residual")], hi=(2,))
                     + ul(["<b>Attention</b> moves information <i>between</i> tokens; the <b>MLP</b> transforms each token <i>independently</i> "
                           "(much of the stored “knowledge” lives here).",
                           "<b>Residual</b> connections (<code>x + f(x)</code>) let gradients flow through 32–100+ blocks.",
                           f"<b>Norm</b> before each sub-layer keeps activations stable. {sheet(5)}"]), "basic"),
                  card("The whole model", flow([("Tokens", "IDs"), ("Embed", "lookup"), ("Block × N", "own weights"),
                                               ("Norm", ""), ("LM head", "→ logits")], hi=(2,))
                       + "<p>Every block has the same shape but its own weights. Only the <b>last position's</b> logits are "
                         f"needed to pick the next token {ref('samp')}. Parameter count ≈ 12 · N · d² (≈, ignoring embeddings).</p>"
                       + sizes, "core"))
            + row(card("Multi-head attention", code("c06_model.py", "multihead")
                       + "<p class='note'>h heads of size d/h run in parallel and attend to different things (syntax, coreference, position). "
                         f"Outputs are concatenated and mixed by W_o. Same cost as one big head. {sheet(7)}</p>", "core", tested=True),
                  col(card("Sharing K and V: MHA → GQA → MQA", heads
                           + f"<p class='note'>Fewer K/V heads → a smaller KV cache → more users per GPU {ref('kv')}.</p>", "advanced"),
                      card("Variants you will hear about", ul([
                          "<b>MoE</b> (mixture of experts): many FFNs, a router picks 1–2 per token; big total, small active params.",
                          "<b>FlashAttention</b>: same maths computed in tiles in fast GPU memory: faster, less memory.",
                          "<b>Sliding-window attention</b>: each token sees only the last W tokens.",
                          "<b>Encoder vs decoder</b>: BERT-style encoders see both directions (embeddings, classifiers); chat LLMs are decoder-only."]),
                           "advanced")), cls="w64")
            + row(card("The diagrams around this page", f"<p>{sheet(5)} draws the residual stream through one block; "
                       f"{sheet(7)} draws the split into heads and the concat. Read them side by side with the code.</p>", "basic"),
                  card("Interview check", ul([
                      "What does the FFN do that attention cannot?",
                      "Why are residual connections essential in deep stacks?",
                      "What is GQA and why did most open models adopt it?",
                      "Encoder-only vs decoder-only: which for embeddings, which for chat?"]), "expert")))
    return page("block", 3, "CHAPTER 3 · TRANSFORMER · PART 2 OF 2", "Blocks, heads and the full stack", "decoder-only · GQA · MoE", body)


# ============================================================ CHAPTER 4
def infer():
    pd = tbl([
        ["Work", "all n prompt tokens in one pass", "one new token per pass"],
        ["Parallelism", "high (matrix × matrix)", "low (matrix × vector)"],
        ["Bottleneck", "GPU <b>compute</b> (FLOPs)", "GPU <b>memory bandwidth</b>: reload weights + KV cache every step"],
        ["User sees", "<b>TTFT</b>: time to first token", "<b>tokens/s</b> (or TPOT, time per output token)"],
        ["Grows with", "input length", "output length"],
        ["Priced as", "input tokens (cheaper)", "output tokens (≈3–5× input)"],
    ], head=["", "Prefill", "Decode"], key=False)
    body = (mm("generation is a loop that adds <b>one token per forward pass</b>. Reading the prompt (prefill) is parallel and "
               "compute-bound; writing the answer (decode) is sequential and memory-bound. Nearly every latency and cost question is "
               f"answered by this split. {sheet(1)} {sheet(10)}")
            + row(card("The autoregressive loop", ol([
                "Tokenize the prompt → IDs.",
                "<b>Prefill</b>: run all prompt tokens through the model once; store every layer's K and V.",
                f"Turn the last position's logits into one token (sampling {ref('samp')}); append it.",
                "<b>Decode step</b>: run only the new token, reusing stored K/V.",
                "Repeat 3–4 until an end token, a stop sequence or <code>max_tokens</code>."])
                       + "<p>The model is <b>stateless</b>: nothing persists between API calls. Chat “memory” is your code resending "
                         "the whole conversation every turn.</p>", "basic"),
                  card("Prefill vs decode", pd, "core"))
            + row(card("Same tokens with and without a KV cache", code("c07_inference.py", "nocache") + code("c07_inference.py", "kvcache")
                       + "<p class='note'>Tested: greedy generation of 5 tokens is <b>identical</b> with and without the cache. "
                         "Without it, step t recomputes K and V for all t tokens: O(n²) total work instead of O(n).</p>", "core", tested=True),
                  col(card("A latency model you can reason with", code("c07_inference.py", "latency")
                           + "<p class='note'>4,000 tokens in + 100 out ≈ 3.0 s; 400 in + 1,000 out ≈ 20.3 s. "
                             "<b>Output length dominates.</b> Numbers are illustrative defaults; measure your provider.</p>", "advanced", tested=True),
                      card("Levers on latency", ul([
                          "Cap <code>max_tokens</code>; ask for shorter answers",
                          "Stream, so TTFT is what users feel " + ref("py-http2"),
                          "Shorter or <b>cached</b> prompts cut TTFT " + ref("kv"),
                          "Parallel independent calls with asyncio " + ref("py-async1")]), "advanced"),
                      card("Interview check", ul([
                          "Why is decode memory-bound while prefill is compute-bound?",
                          "TTFT grows with prompt length but tokens/s barely changes. Why?",
                          "Why does a chat get slower and pricier every turn?"]), "expert", "fill")), cls="w64"))
    return page("infer", 4, "CHAPTER 4 · INFERENCE · PART 1 OF 4", "Prefill, decode and the loop", "stateless · TTFT · tokens/s", body)


def kv():
    shrink = tbl([
        ["GQA / MQA", "fewer K/V heads (8 instead of 32 → 4× smaller)"],
        ["KV quantization", "store K/V in 8-bit or lower"],
        ["Paged attention", "allocate cache in pages, no fragmentation (vLLM)"],
        ["Sliding window", "keep only the last W tokens' K/V"],
        ["Prefix sharing", "many requests reuse one cached system prompt"],
        ["Shorter prompts", "the cheapest optimisation of all"],
    ], head=["Technique", "Effect"])
    body = (row(card("How big is the cache?", raw("KV bytes = 2 × layers × kv_heads × head_dim\n           × seq_len × batch × bytes_per_value")
                     + code("c07_inference.py", "kvbytes")
                     + raw("128 KiB/token; 8k ctx = 1.00 GiB", out=True)
                     + "<p class='note'>The 2 is K <i>and</i> V. One 8k-token conversation holds ≈1 GiB of GPU memory next to ≈16 GB of "
                       "fp16 weights; 30 such users need ≈30 GiB more. Memory, not compute, limits how many users one GPU serves.</p>",
                     "core", tested=True),
                card("Making it smaller", shrink, "advanced"), cls="w64")
            + card("Prompt (prefix) caching: stable first, variable last",
                   flow([("System prompt", "never changes"), ("Tool definitions", "rarely change"), ("Few-shot examples", "fixed"),
                         ("Retrieved docs", "per question"), ("Conversation", "grows"), ("Latest message", "always new")], hi=(0, 1, 2))
                   + "<p>Providers keep the KV of a prompt <b>prefix</b> for a few minutes and charge less for those tokens "
                     "(often a large discount; exact rules, minimum lengths and lifetimes vary by provider <span class='vf'>verify</span>). The match runs token by "
                     "token <b>from the start</b> and stops at the first difference.</p>", "core")
            + row(card("Why one word at the start kills the discount", code("c07_inference.py", "prefix")
                       + "<p class='note'>Tested: appending 2 tokens keeps all 6 cached; changing token 0 caches 0. Through the causal mask, "
                         "every later K/V was computed <i>from</i> the earlier tokens, so a change at position i invalidates everything after i. "
                         "Classic bug: a timestamp or request ID at the top of the system prompt.</p>", "advanced", tested=True),
                  card("Interview check", ul([
                      "Compute the KV cache for 32 layers, 8 KV heads, head dim 128, 32k tokens, fp16.",
                      "Why does GQA matter more for serving than for training?",
                      "Your cache-hit rate dropped to zero after a release. First thing you check?",
                      "Why are cached input tokens cheaper for the provider to serve?"]), "expert")))
    return page("kv", 4, "CHAPTER 4 · INFERENCE · PART 2 OF 4", "KV cache memory and prompt caching", "8B-class · GQA · fp16", body)


def samp():
    methods = tbl([
        ["greedy", "always the top token", "deterministic-ish; can loop and repeat"],
        ["temperature T", "divide logits by T before softmax", "T→0 sharp, T=1 raw, T>1 flat; ranking unchanged"],
        ["top-k", "keep the k most likely", "fixed size: too loose when sure, too tight when unsure"],
        ["top-p (nucleus)", "keep the smallest set with total ≥ p", "adapts: 2 tokens when sure, 200 when unsure"],
        ["min-p", "keep tokens ≥ min_p × top probability", "popular in open-source servers; robust at high T"],
    ], head=["Method", "Keeps", "Character"])
    body = (mm("the LM head gives one <b>logit</b> (score) per vocabulary token. Softmax turns scores into probabilities; the "
               f"<b>decoder</b> then picks one. Sampling settings trade determinism for diversity. {sheet(8)} {sheet(9)}")
            + row(card("Temperature reshapes, never re-ranks", code("c08_sampling.py", "temperature")
                       + raw("""T=0.2  [0.993 0.007 0.001 0.   ]
T=1.0  [0.609 0.224 0.136 0.03 ]
T=2.0  [0.434 0.263 0.205 0.097]""", out=True)
                       + raw("p_i = exp(z_i / T) / Σ_j exp(z_j / T)"), "basic", tested=True),
                  card("The methods", methods
                       + "<p class='note'>Usual order: logits → penalties → temperature → top-k → top-p / min-p → renormalise → sample.</p>",
                       "core"), cls="w46")
            + row(card("A complete sampler", code("c08_sampling.py", "sample"), "core", tested=True),
                  col(card("What the tests prove", ul([
                      "<code>T = 0</code> → always token 0 (greedy)",
                      "<code>top_k=2</code> → 300 draws only ever give tokens {0, 1}",
                      "<code>top_p=0.8</code> with p = [.61 .22 .14 .03] → {0, 1}: .61 &lt; .8, so the token that crosses .8 is kept",
                      "<code>min_p=0.2</code> → keeps tokens ≥ 0.2 × 0.61 = 0.12 → {0, 1, 2}",
                      "Lower T: top token &gt; 0.99; higher T: &lt; 0.6, same order"]), "core"),
                      card("Misconceptions", ul([
                          "<b>“Higher T = more creative.”</b> More random. Past ≈1.3 text degrades.",
                          "<b>“Low T prevents hallucination.”</b> A confidently wrong token stays wrong at T = 0.",
                          ]), "advanced", "fill")), cls="w64")
            + card("Interview check", ul([
                "Explain mathematically what temperature does to the softmax.",
                "Why is top-p usually preferred to top-k? Which agent steps should run at T = 0?"]), "expert"))
    return page("samp", 4, "CHAPTER 4 · INFERENCE · PART 3 OF 4", "Sampling the next token", "temperature · top-k · top-p · min-p", body)


def ctx():
    params = tbl([
        ["temperature", "0–2", "sharpness of the distribution"],
        ["top_p / top_k / min_p", "", "truncate the unlikely tail"],
        ["max_tokens", "int", "hard cap on output: <b>always set</b>"],
        ["stop", "strings", "end generation at a delimiter"],
        ["presence_penalty", "−2…2", "subtract once if a token already appeared"],
        ["frequency_penalty", "−2…2", "subtract per repeat"],
        ["repetition_penalty", "≈1.0–1.3", "multiplicative (HF / local servers)"],
        ["seed", "int", "best-effort reproducibility"],
        ["logit_bias", "{id: bias}", "force or ban specific token IDs"],
    ], head=["Parameter", "Range", "Effect"])
    tasks = tbl([
        ["Tool calls, extraction, classification", "0–0.2", "plus structured output " + ref("struct")],
        ["Q&amp;A, summaries, RAG answers", "0.2–0.7", "grounding matters more than T"],
        ["Creative writing, brainstorming", "0.8–1.2", "with top-p 0.9–0.95"],
        ["Best-of-N, self-consistency", "0.7–1.0", "you want diverse candidates"],
    ], head=["Task", "T", "Notes"], key=False)
    budget = ('<div style="display:flex;height:9mm;border-radius:1.4mm;overflow:hidden;font-size:6.3pt;color:#fff;font-weight:600;margin:1mm 0">'
              '<div style="flex:1.3;background:#4338ca;padding:1mm">system + tools</div>'
              '<div style="flex:2;background:#6d28d9;padding:1mm">history (grows every turn)</div>'
              '<div style="flex:2.4;background:#0369a1;padding:1mm">retrieved docs (often the biggest)</div>'
              '<div style="flex:.8;background:#0f766e;padding:1mm">user msg</div>'
              '<div style="flex:1.3;background:#c2410c;padding:1mm">reserved output</div></div>'
              '<p class="note">Input + output must fit the window, or the request fails or is truncated. Each block costs money and TTFT.</p>')
    body = (row(card("Penalties and repetition", code("c08_sampling.py", "penalties")
                     + "<p class='note'>Tested: after generating tokens [0, 0, 1], token 0 loses 0.5 + 2×0.25 and token 1 loses 0.5 + 0.25.</p>",
                     "core", tested=True),
                card("API sampling parameters", params, "core"), cls="w46")
            + row(card("Why temperature 0 can still vary", ul([
                "Requests are <b>batched</b> with other users; batch shape changes the order of floating-point additions, "
                "and floating-point addition is not associative.",
                "<b>MoE routing</b> and GPU kernel choices can differ between runs.",
                "Providers update models behind the same name.",
                "<b>So:</b> use a <code>seed</code> where offered, pin model versions, and test on <b>structure</b> (valid JSON, right label), not exact text."]),
                       "advanced"),
                  card("Starting settings by task (industry practice, not rules)", tasks
                       + "<p class='note'>Reasoning models may fix or ignore sampling parameters: read the provider docs.</p>", "basic"))
            + card("The context window is a budget", budget, "core")
            + row(card("Context engineering: what goes in, in what order", ol([
                "Put <b>stable</b> content first (system, tools, examples): it caches " + ref("kv"),
                "Put critical instructions and evidence at the <b>start or end</b>, not buried in the middle " + ref("emb"),
                "Retrieve a few relevant chunks; do not paste whole documents",
                "Summarise or drop old turns; keep tool results short",
                "Reserve room for the answer; set <code>max_tokens</code> to match",
                f"Mark untrusted text clearly {ref('inj')}"]), "advanced"),
                  card("Interview check", ul([
                      "When does a bigger context window <b>not</b> help?",
                      "Your agent repeats itself. Which knobs do you reach for?",
                      "Why might two identical T = 0 calls return different answers?",
                      "Design the context layout for a support bot with RAG and 20 turns of history."]), "expert")))
    return page("ctx", 4, "CHAPTER 4 · INFERENCE · PART 4 OF 4", "Penalties, determinism and the context budget", "API parameters · context engineering", body)


def pages():
    return [tok1(), tok2(), emb(), attn(), block(), infer(), kv(), samp(), ctx()]
