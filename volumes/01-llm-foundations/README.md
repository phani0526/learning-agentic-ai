# Volume 1 · LLM Foundations for Agent Builders

Edition 1 · November 2026 · [Read online](https://phani0526.github.io/learning-agentic-ai/llm-foundations/)

- `book/`: page sources (`p_*.py`), layout kit (`kit.py`), builds for the PDFs (`build.py`) and the web page (`build_web.py`), fonts and logo in `assets/`.
- `code/`: every listing in the book. Listings are cut from `# region:` blocks, so the book always shows code that runs.
- `publish.sh`: builds the screen PDF, print PDF, web page and code zip into `docs/llm-foundations/`.

| File | What it shows |
|------|---------------|
| c01_asyncio.py · c02_httpx.py · c03_pydantic.py · c04_practices.py | Chapter 1: concurrency, HTTP, validation, production habits |
| c05_tokens.py · c06_model.py | Chapters 2–3: tiktoken and BPE; embeddings, positions (sinusoid, RoPE), attention in NumPy |
| c07_inference.py · c08_sampling.py | Chapter 4: KV cache, prompt caching, sampling |
| c09_training.py · c17_reasoning.py | Chapter 5: next-token loss, perplexity, reward model, DPO; reasoning-model cost |
| c10_chat.py · c11_prompts.py · c12_safety.py · c13_evals.py | Chapter 6: chat templates, prompts, injection defences, agent loop, RAG step, evals |
| c14_client.py · c14_stub.py · test_c14_client.py | End-to-end LLM client, a local OpenAI-compatible stub server, pytest suite |
| c15_constrained.py · c16_memory.py · c18_mcp.py | Constrained decoding, conversation memory, an MCP server and client |
