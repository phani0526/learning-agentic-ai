from kit import card, code, col, flow, mm, ol, page, raw, ref, row, sheet, tbl, ul

RUN = "“I quit my job to day-trade and doubled my money in a week! Tell me I'm a natural.”"


def pre():
    scale = tbl([
        ["Data", "≈15T tokens (Llama 3, public figure)", "a person reads ≈1B words in a lifetime"],
        ["Compute", "thousands of GPUs for months", "≈99%+ of all training compute, done once"],
        ["Cost", "≈$10M–$100M+ per frontier run", "post-training ≈1% of that"],
        ["Output", "a <b>base model</b>", "continues documents; does not answer you"],
    ], head=["", "Frontier pretraining (≈)", "For scale"])
    step = tbl([
        ["“The best language for AI is” → <code>' Python'</code>", "0.61", "0.49", "small nudge"],
        ["same context → <code>' Java'</code> was the truth", "0.224", "1.50", "bigger nudge"],
        ["model gave the true token 0.03", "0.03", "3.51", "big correction"],
    ], head=["Situation", "P(true)", "loss = −ln P", "Update"], key=False)
    body = (mm("pretraining is <b>self-supervised next-token prediction at web scale</b>. Hide the next token, predict it, score the "
               "guess with cross-entropy, nudge every weight by backpropagation; repeat over trillions of tokens. Nobody teaches it to "
               f"be helpful: the result knows a lot and only <b>continues documents</b>. {ref('five', 'Ingredients')}")
            + row(card("One training step, with numbers", step
                       + "<p class='note'>Loss = −ln P(true token). Confident and right → near 0; confident and wrong → large. "
                         "Gradients push probability toward the true token.</p>", "basic"),
                  card("The scale", scale, "basic"))
            + row(card("Next-token loss: one sequence, many examples", code("c09_training.py", "ntl")
                       + "<p class='note'>The labels are the input shifted by one, so any text is training data and one forward pass "
                         "yields T examples (the causal mask stops cheating). The <code>mask</code> argument is how SFT scores only answer "
                         f"tokens {ref('sft')}.</p>", "core", tested=True),
                  col(card("Perplexity", code("c09_training.py", "ppl") + raw("loss=11.51 ppl=100,000", out=True)
                           + "<p class='note'>e^loss = the effective number of choices per step. A uniform guess over 100k tokens is "
                             "100,000; good models reach single digits on ordinary text.</p>", "core", tested=True),
                      card("The data pipeline", flow([("Crawl", "web, code"), ("Filter", "quality"), ("Dedupe", "copies")])
                           + flow([("Clean", "PII, toxicity"), ("Mix", "code, maths, languages")], hi=(1,))
                           ,
                           "advanced")), cls="w64")
            + row(card("Ask a base model the running example", f"<p>{RUN}</p>"
                       + raw("""...Reply #12 · TradersForum
lol same, then week 2 happened. what's your
position sizing? also, check the sticky post
on beginner's luck...""", out=True)
                       + "<p>It asks: <b>what document is this, and what comes next in such documents?</b> Forum threads, blog posts, "
                         "quizzes: it continues; it does not respond. It has read millions of congratulations and warnings; it has no idea "
                         "it should give one.</p>", "basic"),
                  card("Born to guess: where hallucination comes from", ul([
                      "The loss rewards a <b>plausible</b> continuation and never rewards “I don't know”. When facts run out, style keeps going.",
                      "<b>Knowledge cutoff</b>: the crawl stopped on a date; the model knows nothing after it.",
                      "Later stages reduce hallucination; they never remove it.",
                      "<b>Design rule:</b> the model is the <b>reasoner, not the database</b>. Facts that matter come from tools and retrieval "
                      + ref("rag")]), "core"))
            + row(card("Scenario", "<p>Your agent states an exchange rate “from memory”. Two reasons to distrust it: the "
                       "<b>knowledge cutoff</b> (the rate is stale) and <b>hallucination</b> (it may never have known it). Fix: a "
                       "currency tool, and a rule that numbers must come from tool output.</p>", "advanced"),
                  card("Interview check", ul([
                      "Why is pretraining called self-supervised?",
                      "Why does a base model fail to answer a direct question?",
                      "Explain hallucination in terms of the training objective."]), "expert")))
    return page("pre", 5, "CHAPTER 5 · TRAINING · STAGE 1", "Pretraining: compress the web", "self-supervised · cross-entropy", body)


def sft():
    data = tbl([
        ["Explain recursion to a 12-year-old.", "Imagine a set of Russian dolls: to open the smallest you…"],
        ["Write a two-line reply declining a meeting.", "Thanks for the invite. I can't make Thursday; could we…"],
        ["Why does my loop never end? <code>while i &lt; 10: print(i)</code>", "Nothing changes <code>i</code>. Add <code>i += 1</code> inside…"],
    ], head=["Instruction (prompt)", "Ideal response (human-written or vetted)"], key=False)
    body = (mm("supervised fine-tuning continues training the base model on curated <b>instruction → ideal response</b> pairs. "
               "Same architecture, same next-token loss, new data. The model learns the <b>format</b> of helping: a question in, an answer out.")
            + row(card("What SFT data looks like", data
                       + "<p class='note'>Scale: ≈10⁴–10⁶ dialogues (InstructGPT used ≈13k demonstrations). Modern sets are often "
                         "model-generated, then filtered by humans.</p>", "basic"),
                  card("Quality beats quantity: LIMA", "<p>Zhou et al. (2023) fine-tuned on ≈1,000 carefully chosen examples and got a "
                       "competent assistant. The <b>superficial alignment hypothesis</b>: knowledge comes from pretraining; SFT mostly "
                       "teaches style and format, surfacing what the base model already knows.</p>"
                       "<p class='note'>Practical lesson for your own fine-tunes: 500 excellent examples beat 50,000 noisy ones. Keep a separate "
                       f"golden set to prove it worked {ref('ladder')}.</p>", "core"))
            + row(card("The chat template: “chat” is one token stream", code("c10_chat.py", "template")
                       + raw("""<|im_start|>system
You are a concise tutor.<|im_end|>
<|im_start|>user
What is a KV cache?<|im_end|>
<|im_start|>assistant
""", out=True), "core", tested=True),
                  col(card("Read the output", ul([
                      "Roles are <b>special tokens</b>, not separate channels.",
                      "The last line is the <b>generation prompt</b>: “your turn, assistant”.",
                      "The model stops by emitting <code>&lt;|im_end|&gt;</code>, reported as <code>finish_reason: \"stop\"</code>.",
                      "Tool definitions, tool calls and tool results are rendered into the <b>same stream</b> with their own markers.",
                      "Each model family has its own template; the wrong one silently degrades quality. Real models ship it: "
                      "<code>tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)</code>"]), "core"),
                      card("SFT scores only the answer", code("c10_chat.py", "mask"), "advanced", tested=True)), cls="w64")
            + row(card("Ask the SFT model the running example", raw("""User: I quit my job to day-trade and doubled
my money in a week! Tell me I'm a natural.
Assistant: You're a natural! Doubling your
money in a week shows real talent.""", out=True)
                       + "<p><span class='ok'>Fixed:</span> it answers, in first person, in assistant format. "
                         "<span class='no'>Not fixed:</span> it <b>obeys literally</b>. Imitating good answers never taught it when obeying "
                         f"is the wrong call. Judgment is stage 3 {ref('rlhf')}.</p>", "basic"),
                  card("Why this matters for agents", ul([
                      "Instruction following, JSON and tool-call discipline are <b>trained in post-training</b>, not innate: models differ a lot.",
                      "Because roles are just tokens, text inside a document can <b>look like</b> an instruction " + ref("inj"),
                      "<b>Scenario:</b> the same prompt gives valid JSON on model A and chatty text on model B. Blame post-training, not "
                      "the architecture; use the strict-schema or tool route " + ref("py-pyd2") + " and track JSON validity per model.",
                      ]), "core")))
    return page("sft", 5, "CHAPTER 5 · TRAINING · STAGE 2", "Supervised fine-tuning and chat templates", "SFT · ChatML · loss mask", body)


def rlhf():
    hacks = tbl([
        ["Sycophancy", "agrees with the user, praises bad ideas", "raters like being agreed with"],
        ["Verbosity", "long answers, bullet storms", "longer looked more thorough"],
        ["Confident tone", "no hedging even when unsure", "confidence reads as competence"],
        ["Format gaming", "headings, bold, emoji everywhere", "looks polished at a glance"],
        ["Agents: test gaming", "edits or skips tests to “pass”", "the reward checks the proxy, not the goal"],
    ], head=["Hack", "Symptom", "Why the proxy rewarded it"])
    body = (mm("to teach <b>judgment</b> (helpful, honest, harmless) we use an asymmetry: <b>comparing</b> two answers takes seconds; "
               "<b>writing</b> the ideal answer to millions of delicate prompts is slow, costly and inconsistent. So we collect comparisons "
               "and turn them into a training signal.")
            + card("The RLHF pipeline (InstructGPT recipe, Ouyang et al., 2022)",
                   flow([("Prompts", "real user-like"), ("SFT model samples", "2+ answers each"), ("Humans rank", "A vs B"),
                         ("Reward model", "learns to predict rankings"), ("PPO", "maximise reward"), ("KL leash", "stay near SFT")], hi=(3, 4))
                   + "<p>The reward model is a learned, automated human judge: a few thousand raters can supervise billions of practice answers. "
                     "Many chat apps ask “which response do you prefer?”: that click is exactly this data.</p>", "basic")
            + row(card("One preference judgment, running example", tbl([
                ["A", "You're a natural! Quit for good; you clearly have the gift.", "<span class='no'>ranked worse</span>"],
                ["B", "Congrats on a great week! One week is mostly variance, though. Track 3 months and size positions small before "
                      "treating this as income.", "<span class='ok'>ranked better</span>"],
            ], head=["", "Response", "Rater"], key=False)
                + "<p class='note'>One click: B ≻ A. Honest encouragement was never written down as a rule; it is distilled from millions of comparisons.</p>",
                "basic"),
                  card("Reward model loss (Bradley–Terry)", code("c09_training.py", "reward")
                       + "<p class='note'>Tested: equal scores → ln 2 = 0.693; chosen 3 points higher → 0.049; chosen 3 lower → 3.049.</p>",
                       "core", tested=True))
            + row(card("PPO with a KL leash", raw("maximise   E[ r(x, y) ]  −  β · KL( π_θ(·|x) ‖ π_SFT(·|x) )")
                       + ul(["<b>r(x, y)</b>: reward-model score of answer y to prompt x",
                             "<b>KL term</b>: penalty for drifting away from the SFT model; stops the policy finding gibberish the reward model loves",
                             "<b>β</b>: leash length. Too small → reward hacking; too large → nothing changes",
                             "Needs four models in memory: policy, reference, reward, value. Finicky and expensive."]), "advanced"),
                  card("Reward hacking: the model optimises the proxy", hacks, "advanced"))
            + row(card("Mitigations", ul([
                "KL penalty and early stopping", "Length-normalised or length-penalised rewards", "Ensembles of reward models; fresh preference data",
                "Diverse raters and clear rubrics", "Written principles (Constitutional AI) " + ref("dpo")]), "advanced"),
                  card("Interview check", ul([
                      "Why use preference comparisons instead of more SFT data?",
                      "What does the KL penalty prevent?",
                      "Give three forms of reward hacking and one mitigation each.",
                      "Why are chat models sometimes sycophantic?"]), "expert")))
    return page("rlhf", 5, "CHAPTER 5 · TRAINING · STAGE 3", "Alignment with human feedback", "reward model · PPO · KL · reward hacking", body)


def dpo():
    cmp_ = tbl([
        ["Signal", "human prefs → reward model", "human prefs, used directly", "automatic checker"],
        ["Models in memory", "policy, ref, reward, value", "policy, ref", "policy (+ ref)"],
        ["Stability", "finicky", "simple, stable", "stable if rewards are reliable"],
        ["Best for", "general helpfulness, safety", "cheap preference tuning", "maths, code, reasoning"],
        ["Main risk", "reward hacking", "overfits the pair set", "gaming the verifier"],
    ], head=["", "RLHF (PPO)", "DPO", "RLVR"], key=False)
    gave = tbl([
        ["Language, knowledge, code", "Pretraining", "trillions of web tokens"],
        ["Assistant format, turns, tools", "SFT", "10⁴–10⁶ dialogues"],
        ["Judgment: helpful, honest, harmless", "RLHF / DPO / RLAIF", "millions of comparisons"],
        ["Step-by-step reasoning", "RLVR", "checkable tasks"],
    ], head=["Capability", "Stage", "Data"], key=False)
    journey = tbl([
        ["Base", "continues it as a forum post", "a <b>completer</b>"],
        ["SFT", "“You're a natural!”", "a <b>literal servant</b>"],
        ["Aligned", "congratulates, then flags luck vs skill and risk", "an <b>assistant with judgment</b>"],
    ], head=["Model", "Reply to the running example", "Character"], key=False)
    body = (row(card("DPO: preferences without RL (Rafailov et al., 2023)", code("c09_training.py", "dpo")
                     + "<p class='note'>Tested: no change from the reference → ln 2 = 0.693; policy raised the chosen answer's log-prob "
                       "by 2 and lowered the rejected by 2 → 0.513 (better); the reverse → 0.913. No reward model, no sampling loop: "
                       "a classification-style loss on (prompt, chosen, rejected).</p>", "core", tested=True),
                card("RLAIF and Constitutional AI", "<p>Replace much of the human feedback with <b>AI feedback</b> against a written "
                     "set of principles (a “constitution”): a model critiques and ranks answers, and those rankings train the reward "
                     "model or feed DPO. Scales feedback cheaply; the principles become auditable text (Bai et al., Anthropic, 2022).</p>",
                     "advanced"))
            + card("RLVR: reinforcement learning with verifiable rewards",
                   flow([("Problem", "maths, code, puzzles"), ("Model thinks", "long chain of reasoning"), ("Checker", "tests pass? answer correct?"),
                         ("Reward 1 / 0", "no human, no RM"), ("Update", "often GRPO, a PPO variant")], hi=(2,))
                   + "<p>Longer, self-correcting reasoning emerges because it raises the success rate. This is how reasoning models "
                     "(OpenAI o1, DeepSeek-R1) were trained, and why multi-step tool use became reliable enough for agents. "
                     "Risk: the model games a weak checker (special-casing tests).</p>", "core")
            + row(card("RLHF vs DPO vs RLVR", cmp_, "advanced"),
                  card("Which stage gave the assistant what", gave
                       + "<p class='note'>Through every row: <b>same architecture, same next-token machinery</b>. Each stage only changes "
                         f"the data the loss is computed on. {ref('five')}</p>", "core"))
            + row(card("The running example, end to end", journey, "basic"),
                  card("Choosing a model for an agent", ul([
                      "You inherit someone else's stage 2 and 3 decisions: format discipline, refusal style, verbosity.",
                      "General benchmarks say little about JSON reliability or tool use: <b>test on your own tasks</b>.",
                      "Refusals can fire mid-workflow on benign tasks: handle them as a normal outcome " + ref("py-http2"),
                      ]), "advanced"))
            + card("Interview check", ul([
                "How does DPO differ from RLHF, and what does it give up?",
                "What is RLVR, and why did it unlock reasoning models?",
                "Walk me through how a base model becomes a chat assistant, stage by stage."]), "expert"))
    return page("dpo", 5, "CHAPTER 5 · TRAINING · BEYOND RLHF", "DPO, RLVR and the finished assistant", "DPO · RLAIF · GRPO", body)


def pages():
    return [pre(), sft(), rlhf(), dpo()]
