# Learning Agentic AI

A handbook series for building AI agents, from the Python underneath and LLM internals to RAG, agents and running them in production. Written while learning, with AI as a co-pilot, and shared freely.

**Read online:** https://phani0526.github.io/learning-agentic-ai/

Every code listing in the books is cut from a file in this repository that runs and passes its tests, and every output shown is a real run. Each chapter page says what you already know, what is missing, and what the page adds, so the volumes read as one story rather than a pile of topics.

## Volumes

| # | Volume | Status | Read | Download |
|---|--------|--------|------|----------|
| 1 | **LLM Foundations for Agent Builders** | Edition 1 · Nov 2026 | [Web](https://phani0526.github.io/learning-agentic-ai/llm-foundations/) | [Screen PDF, 60 pp](docs/llm-foundations/LLM_Foundations_for_Agent_Builders.pdf) · [Print PDF, 99 pp](docs/llm-foundations/LLM_Foundations_for_Agent_Builders_PRINT.pdf) · [Code](docs/llm-foundations/LLM_Foundations_tested_code.zip) |
| 2 | Retrieval-augmented generation | In progress | – | – |
| 3 | Agents | Planned | – | – |
| 4 | Agents in production | Planned | – | – |

### Volume 1 at a glance

1. **Python for LLM work**: uv, asyncio, httpx, Pydantic, best practices, and a tested end-to-end LLM client (rate limiting, retries, streaming, validation, pytest).
2. **Tokens and embeddings**: BPE, tiktoken, vectors, positions.
3. **The transformer**: attention, heads, blocks, cost.
4. **Inference and sampling**: prefill and decode, KV cache, prompt caching, sampling, context budgets.
5. **Training**: pretraining, SFT, RLHF, DPO, RLVR, reward hacking, reasoning models.
6. **Steering and safety**: system prompts, in-context learning, structured output and constrained decoding, MCP, memory, prompt injection, guardrails, evals and the golden dataset, then the road to RAG.

Plus 13 full-page diagrams, a cheat sheet, interview questions with model answers, a glossary and build exercises.

**Three editions, one source:**

- **Web**: reflows for phones, searchable, copy buttons on code.
- **Screen PDF**: dense A4 with 700+ internal links and bookmarks, tagged for screen readers.
- **Print PDF**: larger type, light code panels, mirrored margins for binding. Print it double-sided.

### More handbooks

| Handbook | Pages | Download |
|----------|-------|----------|
| **Python for Agentic AI**: the modern Python you build agents with, from types and Pydantic to async, HTTP, testing, packaging and a capstone agent | 65 | [PDF](docs/handbooks/Python-for-Agentic-AI.pdf) |
| **Inside a Large Language Model**: a visual guide in 13 printable A4 sheets, from tokens to the KV cache | 13 | [PDF](docs/handbooks/Inside_a_Large_Language_Model_Visual_Guide.pdf) |
| **Building Applications with AI: Field Manual**: a visual map of models, prompting, RAG, tools, MCP and agents, adapting models, quality and cost | 31 | [PDF](docs/handbooks/Building-AI-Applications-Field-Manual.pdf) |

### Cheat sheets (print-ready)

| Sheet | Covers | Download |
|-------|--------|----------|
| **Python for Agentic AI booklet** (A4, 24 pages) | async I/O, HTTP, validation, testing, and agent essentials in one booklet | [PDF](docs/cheatsheets/Python_for_Agentic_AI_Cheat_Sheet_Booklet.pdf) |
| **asyncio** | event loop, tasks, TaskGroup, cancellation and timeouts, queues, sync/async boundaries, testing | [PDF](docs/cheatsheets/Asyncio_Cheat_Sheet_A3.pdf) |
| **httpx and Pydantic v2** | shared client, timeouts, retries, streaming, testing; models, validators, settings, tool schemas | [PDF](docs/cheatsheets/httpx_Pydantic_Cheat_Sheet_A3.pdf) |
| **pytest and agent essentials** | fixtures, parametrize, mocking, async tests; uv, tenacity retries, logging | [PDF](docs/cheatsheets/pytest_Agent_Essentials_Cheat_Sheet_A3.pdf) |

### Poster

**Inside a Large Language Model** (1524 × 931 mm): the inference path of a decoder-only transformer on one sheet. [PDF](docs/posters/Inside_a_Large_Language_Model_Poster.pdf)

## Repository layout

```
learning-agentic-ai/
├── docs/                        GitHub Pages site (built output, committed)
│   ├── index.html               series landing page
│   ├── llm-foundations/         Volume 1: web edition, PDFs, code zip
│   ├── handbooks/               more handbooks (PDF)
│   ├── cheatsheets/             cheat-sheet booklet and A3 sheets (PDF)
│   └── posters/                 large-format poster (PDF)
├── volumes/
│   ├── 01-llm-foundations/
│   │   ├── book/                page sources and build scripts
│   │   ├── code/                every listing in the book, with tests
│   │   └── publish.sh           build all editions into docs/
│   └── 02-rag/                  next volume
└── .github/workflows/ci.yml     tests, lint and a web build on every push
```

## Run the code

```bash
cd volumes/01-llm-foundations/code
uv venv && uv pip install -r requirements.txt    # or: pip install -r requirements.txt
python c05_tokens.py                             # any listing runs on its own
pytest -q                                        # client tests, no network or model needed
```

To run the end-to-end client against a real model, start [Ollama](https://ollama.com) with `ollama pull qwen3:4b` and run `python c14_client.py`. Any OpenAI-compatible server works: set `APP_BASE_URL`, `APP_MODEL` and `APP_API_KEY`.

## Build the books

```bash
pip install playwright pymupdf pillow jinja2   # plus the code requirements above
playwright install chromium                          # or have Google Chrome installed
./volumes/01-llm-foundations/publish.sh              # screen PDF, print PDF, web page -> docs/
```

## Licences

- **Text, diagrams and PDFs**: [CC BY 4.0](LICENSE-CONTENT.md). Share and adapt them, with credit to *phani ai journey*.
- **Code**: [MIT](LICENSE).
- **Fonts**: Lexend and JetBrains Mono, under the SIL Open Font License (see `volumes/01-llm-foundations/book/assets/fonts/`).

Model names, prices and library details change quickly. Facts marked *verify* in the books were correct as of the edition date; check the provider before relying on them. Corrections are welcome as issues or pull requests.

---

**phani ai journey** · Learning with AI · [GitHub](https://github.com/phani0526)
