"""Build the PDF editions of the handbook.

    python build.py --strict           screen edition (A4, dense, tagged, bookmarks)
    python build.py --strict --print   print edition (larger type, mirrored margins, reflowed)
"""

import asyncio
import importlib
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path


import kit

ROOT = Path(__file__).parent
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)

MODULES = ["p_front", "p_python", "p_visual", "p_core", "p_train", "p_steer", "p_back", "p_bridges", "p_new"]


def collect() -> list[dict]:
    import p_extras
    importlib.reload(p_extras)
    pages = []
    for m in MODULES:
        try:
            mod = importlib.import_module(m)
        except ModuleNotFoundError as e:
            if e.name == m:
                continue
            raise
        importlib.reload(mod)
        pages += mod.pages()
    import p_bridges
    importlib.reload(p_bridges)
    for p in pages:
        if p["id"] in p_extras.EXTRAS:
            p["body"] += p_extras.EXTRAS[p["id"]]
        if p["id"] in p_bridges.BRIDGES:
            p["body"] = p_bridges.bridge_html(p["id"]) + p["body"]
    by_id = {p["id"]: p for p in pages}
    missing = [i for i in ORDER if i not in by_id]
    unused = [i for i in by_id if i not in ORDER]
    assert not missing and not unused, (missing, unused)
    return [by_id[i] for i in ORDER]


ORDER = [
    "cover", "howto", "five",
    # 1 Python
    "py-uv", "py-async1", "py-async2", "py-http1", "py-http2", "py-pyd1", "py-pyd2", "py-bp1", "py-bp2", "py-e2e1", "py-e2e2", "py-e2e3",
    # 2 Tokens & embeddings
    "s1", "s13", "s2", "tok1", "tok2", "s3", "s4", "emb",
    # 3 Transformer
    "s5", "s6", "attn", "s7", "block",
    # 4 Inference & sampling
    "s8", "s9", "samp", "ctx", "s10", "infer", "kv",
    # 5 Training
    "pre", "sft", "rlhf", "dpo", "reason",
    # 6 Steering, safety, RAG
    "sys", "icl", "s12", "struct", "constrain", "mcp", "memory", "inj", "ladder", "evals", "choose", "s11", "rag",
    # back matter
    "pitfalls", "cheat", "answers1", "answers2", "gloss", "notes", "back",
]


def resolve(html: str, ids: dict[str, int], strict: bool, edition: str = "screen") -> str:
    def num(k):
        if k not in ids:
            if strict:
                raise KeyError(f"unknown page id {k}")
            return "?"
        if edition == "print":                      # filled in after pagination
            return f'<span class="pn" data-p="{k}">00</span>'
        return str(ids[k])
    # split into anchor / non-anchor segments; bare refs outside anchors become links
    parts = re.split(r"(<a\b[^>]*>.*?</a>)", html, flags=re.S)
    out = []
    for i, seg in enumerate(parts):
        if i % 2:
            out.append(re.sub(r"\{\{p:([\w-]+)\}\}", lambda m: num(m.group(1)), seg))
        else:
            out.append(re.sub(r"\{\{p:([\w-]+)\}\}",
                              lambda m: f'<a class="pl" href="#pg-{m.group(1)}">{num(m.group(1))}</a>', seg))
    return "".join(out)





PRINT_KEEP = {"cover", "back", "five"}   # keep the screen layout

PRINT_CSS = """
.page { background: #fff !important; contain: strict; }
.page.pr { padding: 11mm 12mm 15mm 18mm; }                 /* right-hand page: binding on the left */
.page.pr.even { padding: 11mm 18mm 15mm 12mm; }           /* left-hand page: binding on the right */
.page.pr .ftr { left: 18mm; right: 12mm; }
.page.pr.even .ftr { left: 12mm; right: 18mm; }
.page.pr > .body { zoom: 1.2; }
.page.pr .card.fill { flex: none; }
.page.pr .flow { flex-wrap: wrap; row-gap: 1.2mm; }
.page.pr .flow .bx { min-width: 0; overflow-wrap: anywhere; }
.ihdr { margin-top: 2.2mm; }
.ihdr:first-child { margin-top: 0; }
.ihdr .hdr { zoom: .86; margin-bottom: .6mm; }
.rh { font-size: 7pt; letter-spacing: .12em; font-weight: 600; color: var(--c); text-transform: uppercase;
      border-bottom: .8pt solid var(--line); padding-bottom: 1.2mm; margin-bottom: 2mm; }
pre { background: #f6f7f9; }
pre.out { background: #f1f5f9; color: #0f172a; border-left-color: var(--c); }
pre.out .cm { color: #475569; }
"""

PAGINATE_JS = """() => {
  const over = s => { const b = s.querySelector('.body'); return b.scrollHeight > b.clientHeight + 1; };
  // 1. stack every row that holds code, so listings get the full width
  document.querySelectorAll('section.page.pr .row').forEach(row => {
    if (!row.querySelector('pre, .flow')) return;
    const kids = [];
    [...row.children].forEach(c => c.classList.contains('col') ? kids.push(...c.children) : kids.push(c));
    row.replaceWith(...kids);
  });
  document.querySelectorAll('section.page.pr .ans').forEach(ans => {
    const card = ans.closest('.card');
    const cards = [...ans.querySelectorAll('.grp')].map(g => {
      const c = document.createElement('div'); c.className = 'card';
      const h = document.createElement('h3'); const sp = document.createElement('span');
      sp.textContent = g.querySelector('h4').textContent; h.append(sp); c.append(h);
      const a = document.createElement('div'); a.className = 'ans';
      a.append(...g.querySelectorAll('.qa')); c.append(a); return c; });
    card.replaceWith(...cards);
  });
  const problems = [];
  // 2. group consecutive flowable pages of one chapter into runs
  const all = [...document.querySelectorAll('section.page')];
  const runs = []; let run = null;
  all.forEach(s => {
    const key = s.classList.contains('pr') ? s.getAttribute('style') : null;
    if (key && run && run.key === key) run.secs.push(s);
    else { run = key ? {key, secs: [s]} : null; if (run) runs.push(run); }
  });
  // 3. flow each run: topics start mid-page, headings keep with what follows
  runs.forEach(({secs}) => {
    const first = secs[0], ftr = first.querySelector('.ftr');
    const blocks = [];
    secs.forEach(sec => {
      const h = document.createElement('div');
      h.className = 'ihdr'; h.id = sec.id; h.dataset.title = sec.querySelector('h1').textContent;
      h.dataset.kick = sec.querySelector('.kick').textContent;
      h.append(sec.querySelector('.hdr'));
      blocks.push(h, ...sec.querySelector('.body').children);
    });
    const anchor = document.createComment('run'); first.before(anchor);
    secs.forEach(sec => sec.remove());
    let page = null, topic = null, last = anchor;
    const newPage = cont => {
      const p = document.createElement('section');
      p.className = first.className; p.setAttribute('style', first.getAttribute('style'));
      if (cont && topic) {
        const rh = document.createElement('div'); rh.className = 'rh';
        rh.textContent = topic.dataset.kick.split(' · ').slice(0, 2).join(' · ') + ' · ' + topic.dataset.title + ' (continued)';
        p.append(rh);
      }
      const b = document.createElement('div'); b.className = 'body'; p.append(b, ftr.cloneNode(true));
      last.after(p); last = p; return p;
    };
    const queue = blocks.slice(); let contNext = false;
    const splitTable = (bl, body) => {
      // move rows of the card's table into a continuation card until the page fits
      const tables = bl.querySelectorAll('table');
      if (tables.length !== 1) return null;
      const rows = [...tables[0].querySelectorAll('tr')].filter(r => !r.querySelector('th'));
      if (rows.length < 4) return null;
      const head = tables[0].querySelector('tr th') ? tables[0].querySelector('tr').cloneNode(true) : null;
      const moved = [];
      while (over(page) && rows.length - moved.length > 2) { const r = rows[rows.length - 1 - moved.length]; moved.unshift(r); r.remove(); }
      if (over(page)) { moved.forEach(r => rows[0].parentNode.append(r)); return null; }
      const c = document.createElement('div'); c.className = bl.className.replace(/\bfill\b/, '');
      const h3 = bl.querySelector('h3');
      if (h3) { const h = h3.cloneNode(true); h.querySelectorAll('.tested').forEach(x => x.remove());
        h.lastElementChild ? h.lastElementChild.append(' (continued)') : h.append(' (continued)'); c.append(h); }
      const t = document.createElement('table'); if (head) t.append(head); moved.forEach(r => t.append(r));
      c.append(t); return c;
    };
    while (queue.length) {
      const bl = queue.shift();
      if (bl.classList.contains('ihdr')) topic = bl;
      if (!page) { page = newPage(contNext); contNext = false; }
      const body = page.querySelector('.body');
      body.append(bl);
      if (!over(page)) continue;
      // a two-column row that is too tall: stack its cards
      if (bl.classList.contains('row')) {
        const kids = []; [...bl.children].forEach(c => c.classList.contains('col') ? kids.push(...c.children) : kids.push(c));
        bl.remove(); queue.unshift(...kids); continue;
      }
      // a long table: split it across pages
      if (bl.classList.contains('card')) { const rest = splitTable(bl, body); if (rest) { queue.unshift(rest); page = null; contNext = true; continue; } }
      if (body.children.length === 1) { problems.push({page: topic && topic.id, what: 'block taller than a page'}); continue; }
      const carry = [bl];
      body.removeChild(bl);
      while (body.lastElementChild && (body.lastElementChild.classList.contains('ihdr')
             || body.lastElementChild.classList.contains('bridge') || body.lastElementChild.classList.contains('mm'))
             && body.children.length > 1) carry.unshift(body.removeChild(body.lastElementChild));
      const startsTopic = carry[0].classList.contains('ihdr');
      page = newPage(!startsTopic);
      page.querySelector('.body').append(...carry.slice(0, -1));
      queue.unshift(carry[carry.length - 1]);
    }
  });
  // 4. number pages, mirror margins, fill page references
  const secs = [...document.querySelectorAll('section.page')];
  secs.forEach((s, i) => { if (s.classList.contains('pr') && (i + 1) % 2 === 0) s.classList.add('even'); });
  const index = {};
  document.querySelectorAll('[id^="pg-"]').forEach(e => { index[e.id.slice(3)] = secs.indexOf(e.closest('section.page')) + 1; });
  document.querySelectorAll('.pn').forEach(e => { e.textContent = index[e.dataset.p] ?? '?'; });
  document.querySelectorAll('.tot').forEach(e => { e.textContent = secs.length; });
  secs.forEach((s, i) => { const p = s.querySelector('.pno'); if (p) p.textContent = `${i + 1} / ${secs.length}`; });
  return {problems, index, total: secs.length};
}"""


async def render(html_path: Path, pdf_path: Path, check: bool, edition: str = "screen"):
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        chrome = shutil.which("google-chrome") or shutil.which("chromium")
        b = await pw.chromium.launch(executable_path=chrome)   # None -> Playwright's own Chromium
        pg = await b.new_page()
        await pg.goto(html_path.as_uri())
        await pg.evaluate("document.fonts.ready")
        await pg.evaluate("""() => {
          document.querySelectorAll('section.page.vis .body').forEach(body => { body.style.fontSize = '9.0pt'; });
        }""")
        layout = None
        if edition == "print":
            layout = await pg.evaluate(PAGINATE_JS)

        await pg.evaluate("""() => {
          document.querySelectorAll('pre').forEach(el => {
            let fs = parseFloat(getComputedStyle(el).fontSize);
            const min = 7.8;   // px (~5.85pt)
            while (el.scrollWidth > el.clientWidth + 1 && fs > min) {
              fs -= 0.2; el.style.fontSize = fs + 'px';
            }
          });
        }""")
        problems = []
        if check:
            problems = await pg.evaluate("""() => {
              const out = [];
              document.querySelectorAll('section.page').forEach((s, i) => {
                const body = s.querySelector('.body');
                if (body && body.scrollHeight > body.clientHeight + 1)
                  out.push({page: i, what: 'body', over: body.scrollHeight - body.clientHeight});
                s.querySelectorAll('pre, .card, td, .bx, .flow').forEach(el => {
                  if (el.scrollWidth > el.clientWidth + 1)
                    out.push({page: i, what: el.tagName + '.' + el.className + ' wide',
                              over: el.scrollWidth - el.clientWidth,
                              text: (el.innerText || '').slice(0, 50)});
                });
                const ftr = s.querySelector('.ftr');
                if (body && ftr) {
                  const bb = body.getBoundingClientRect(), fb = ftr.getBoundingClientRect();
                  const last = [...body.children].map(c => c.getBoundingClientRect().bottom);
                  const mx = Math.max(...last, 0);
                  if (mx > fb.top - 1) out.push({page: i, what: 'hits footer', over: mx - fb.top});
                }
                if (body) {
                  const last = [...body.children].map(c => c.getBoundingClientRect().bottom);
                  const free = body.getBoundingClientRect().bottom - Math.max(...last, 0);
                  if (free > 40) out.push({page: i, what: 'free', over: Math.round(free)});
                }
              });
              return out;
            }""")
        await pg.pdf(path=str(pdf_path), format="A4", print_background=True, tagged=True,
                     margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
        await b.close()
        if layout:
            problems += [{"page": 0, **p} for p in layout["problems"]]
        return problems, layout


def main(strict: bool = False, edition: str = "screen") -> None:
    pages = collect()
    ids = {p["id"]: i + 1 for i, p in enumerate(pages)}
    total = len(pages)
    css = kit.fonts_css() + kit.CSS + "".join(
        getattr(importlib.import_module(m), "EXTRA_CSS", "") for m in MODULES
        if importlib.util.find_spec(m))
    if edition == "print":
        css += PRINT_CSS
        for p in pages:
            if p["id"] not in PRINT_KEEP and "vis" not in p.get("cls", "") and "html" not in p:
                p["cls"] = (p.get("cls", "") + " pr").strip()
    parts = []
    tot = '<span class="tot">00</span>' if edition == "print" else total
    for i, p in enumerate(pages, 1):
        parts.append(kit.render_page(p, i, tot))
    html = (f"<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            f"<title>LLM Foundations for Agent Builders</title><style>{css}</style></head>"
            f"<body>{''.join(parts)}</body></html>")
    if edition == "print":
        html = html.replace("Edition 1 · as of November 2026", "Edition 1 · print · as of November 2026")
    html = resolve(html, ids, strict, edition)
    hp = OUT / f"booklet_{edition}.html"
    hp.write_text(html)
    raw = OUT / f"raw_{edition}.pdf"
    problems, layout = asyncio.run(render(hp, raw, check=True, edition=edition))
    import pymupdf
    doc = pymupdf.open(str(raw))
    if layout:                                   # print: pages were reflowed, so renumber
        ids, total = layout["index"], layout["total"]
    assert doc.page_count == total, (doc.page_count, total)
    doc.set_metadata({"title": "LLM Foundations for Agent Builders", "author": "phani ai journey",
                      "subject": "Python, LLM internals, training, steering: before RAG and agents"})
    # bookmarks: chapters, then every page title under its chapter
    toc, current = [[1, "Cover", 1]], None
    for p in pages:
        i = ids[p["id"]]
        title = p.get("title") or {"cover": "Cover", "back": "Back cover"}.get(p["id"], p["id"])
        ch = p.get("ch")
        if i == 1:
            continue
        if ch and ch != current:
            current = ch
            toc.append([1, f"{ch} · {kit.CHAPTERS[ch][0]}", i])
        if ch:
            toc.append([2, title, i])
        else:
            current = None
            toc.append([1, title, i])
    doc.set_toc(toc)
    cat = doc.pdf_catalog()
    doc.xref_set_key(cat, "Lang", "(en)")
    doc.xref_set_key(cat, "PageMode", "/UseOutlines")          # open with bookmarks visible
    doc.xref_set_key(cat, "ViewerPreferences", "<</DisplayDocTitle true>>")
    final = OUT / ("LLM_Foundations_for_Agent_Builders.pdf" if edition == "screen"
                   else "LLM_Foundations_for_Agent_Builders_PRINT.pdf")
    doc.save(str(final), garbage=3, deflate=True)
    print(f"pages={total} -> {final}")
    for pr in problems:
        if isinstance(pr["page"], int):
            pr["page"] += 1
            pr["id"] = ",".join(k for k, v in ids.items() if v == pr["page"]) or "cont"
        print("PROBLEM", json.dumps(pr, ensure_ascii=False))
    (OUT / ("ids.json" if edition == "screen" else "ids_print.json")).write_text(json.dumps(ids))


if __name__ == "__main__":
    main(strict="--strict" in sys.argv, edition="print" if "--print" in sys.argv else "screen")
