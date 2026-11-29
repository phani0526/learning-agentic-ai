"""Web edition: the same pages as one responsive, searchable HTML page."""

import base64
import html as h
import importlib
import io
import re
import sys

from PIL import Image

import build
import kit

SKIP = {"cover", "back"}


def logo_uri() -> str:
    im = Image.open(kit.ASSETS / "logo.png")
    im.thumbnail((160, 160))
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def short(title: str) -> str:
    return re.sub(r",? part \d of \d$| \(.*?\)$", "", title).strip()


def resolve(body: str, titles: dict[str, str]) -> str:
    """Page numbers mean nothing on the web: links name the topic instead."""
    def name(k: str) -> str:
        return h.escape(short(titles.get(k, k)))
    body = re.sub(r'(<a class="sref"[^>]*>)Diagram p\.(?:&nbsp;| )\{\{p:([\w-]+)\}\}',
                  lambda m: f"{m.group(1)}Diagram: {name(m.group(2))}", body)
    body = re.sub(r"p\.&nbsp;\{\{p:([\w-]+)\}\}", lambda m: f"→&nbsp;{name(m.group(1))}", body)
    body = re.sub(r"pp?\. \{\{p:([\w-]+)\}\}", lambda m: f"→ {name(m.group(1))}", body)
    parts = re.split(r"(<a\b[^>]*>.*?</a>)", body, flags=re.S)
    out = []
    for i, seg in enumerate(parts):
        if i % 2:
            out.append(re.sub(r"\{\{p:([\w-]+)\}\}", lambda m: name(m.group(1)), seg))
        else:
            out.append(re.sub(r"\{\{p:([\w-]+)\}\}",
                              lambda m: f'<a class="ref" href="#pg-{m.group(1)}">→&nbsp;{name(m.group(1))}</a>', seg))
    return "".join(out)


WEB_CSS = """
/* VOICE: a calm study companion, the booklet's own brand.
   IDEA: the printed handbook turned into a reading room: one long scroll, contents always in reach.
   PICTURE: the six-chapter map on the home band, coloured like the booklet's chapter tabs.
   COLOUR and TYPE: the booklet's chapter colours on white; Lexend + JetBrains Mono.
   LAYOUT: sticky contents rail on wide screens, a drawer on phones; topics as stacked sections. */
:root{color-scheme:light dark}
html{scroll-padding-top:72px;-webkit-text-size-adjust:100%}
body{background:#f6f7fb;font-size:16px;overflow-x:clip}
*{min-width:0}
.top{position:sticky;top:0;z-index:20;display:flex;align-items:center;gap:12px;padding:10px max(3vw,14px);
  background:rgba(255,255,255,.94);backdrop-filter:blur(8px);border-bottom:1px solid #e2e5ee}
.top img{height:30px}.top .nm{font:700 15px Lexend,sans-serif;color:#1e1b4b}.top .nm i{font-style:normal;color:#4338ca}
.top button{margin-left:auto;min-height:44px;padding:0 16px;border-radius:10px;border:1px solid #c7cbe8;background:#fff;
  font:600 15px Lexend,sans-serif;color:#1e1b4b;cursor:pointer}
.wrap{display:grid;grid-template-columns:290px minmax(0,1fr);max-width:1400px;margin:0 auto}
nav.toc{position:sticky;top:61px;height:calc(100vh - 61px);overflow:auto;padding:16px 14px 40px;border-right:1px solid #e2e5ee;
  background:#fff;font-size:14px}
.search{width:100%;min-height:44px;font:16px Lexend,sans-serif;padding:0 12px;border:1px solid #c7cbe8;border-radius:10px;margin-bottom:6px}
.search:focus,.top button:focus-visible,.cp:focus-visible{outline:3px solid #a5b4fc;outline-offset:2px}
.hits{font-size:13px;color:#64748b;min-height:18px;margin:0 2px 8px}
.toc h4{margin:14px 0 4px;font:700 12px Lexend,sans-serif;color:var(--c);display:flex;align-items:center;gap:8px}
.toc h4 b{display:inline-grid;place-items:center;width:22px;height:22px;border-radius:50%;background:var(--c);color:#fff;font-size:12px}
.toc a{display:block;padding:6px 8px 6px 30px;border-radius:8px;color:#334155;text-decoration:none;line-height:1.3}
.toc a:hover{background:#f1f3fa}.toc a.on{background:color-mix(in srgb,var(--c) 12%,#fff);color:#1e1b4b;font-weight:600}
.toc a.hide,.topic.hide{display:none}
main{padding:0 max(3vw,14px) 80px}
.hero{padding:clamp(28px,5vw,60px) 0 20px}
.hero .k{font:600 13px Lexend,sans-serif;color:#4338ca}
.hero h1{font:800 clamp(34px,6vw,52px)/1.05 Lexend,sans-serif;color:#1e1b4b;margin:8px 0 12px;text-wrap:balance}
.hero p{font-size:17px;max-width:64ch;color:#334155;line-height:1.55;margin:0 0 18px}
.chmap{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px;margin:18px 0}
.chmap a{display:grid;grid-template-columns:40px 1fr;gap:4px 12px;padding:14px;border-radius:14px;background:var(--bg);
  border:1.5px solid var(--line);text-decoration:none;color:#334155}
.chmap a b{grid-row:span 2;width:40px;height:40px;border-radius:50%;background:var(--c);color:#fff;display:grid;place-items:center;font:700 18px Lexend}
.chmap a strong{font:600 15px Lexend,sans-serif;color:#1e1b4b}.chmap a span{font-size:13px;color:#475569}
.meta{font-size:13px;color:#64748b}
.dl{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 12px}
.dl a{display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border-radius:10px;border:1px solid #c7cbe8;
  background:#fff;color:#1e1b4b;font:600 14px Lexend,sans-serif;text-decoration:none}
.more{margin:0 0 12px;font-size:14px}
.more summary{cursor:pointer;font:600 14px Lexend,sans-serif;color:#4338ca;min-height:32px;display:flex;align-items:center}
.more ul{margin:6px 0 0;padding-left:18px;line-height:1.7}.more a{color:#1e1b4b}
.dl a:first-child{background:#4338ca;border-color:#4338ca;color:#fff}
.topic{margin:26px 0 0;background:var(--bg);border:1px solid var(--line);border-radius:18px;
  padding:clamp(14px,2.4vw,26px);scroll-margin-top:72px}
.topic .zoom{zoom:1.42;font-size:7.9pt;line-height:1.38}
.topic .hdr{margin-bottom:10px}
.topic .body{display:flex;flex-direction:column;gap:2.1mm}
.topic.vis .body{font-size:9pt}
.topic .card.fill{flex:none}
pre{overflow-x:auto;white-space:pre;position:relative}
pre .cp{position:absolute;top:2px;right:2px;font:600 11px Lexend,sans-serif;min-height:26px;padding:0 9px;border-radius:6px;
  border:1px solid #c7cbe8;background:#fff;color:#1e1b4b;cursor:pointer;opacity:.85}
.tw{overflow-x:auto}
.pn{display:flex;justify-content:space-between;gap:12px;margin-top:14px;font-size:14px}
.pn a{color:var(--c);text-decoration:none;font-weight:600;max-width:48%}
.pn a:last-child{text-align:right;margin-left:auto}
.vf{white-space:nowrap}
.topic a.ref,.topic a.sref{white-space:normal}
.card h3 .tag{flex:none}
pre:not(.out){padding-top:7mm}
.topic .ing{grid-template-columns:repeat(auto-fit,minmax(min(100%,190px),1fr))}.topic .ing>*{grid-column:auto!important;grid-row:auto!important}
.card h3{flex-wrap:wrap}
@media (max-width:1100px){.topic .row,.topic .row.w64,.topic .row.w46,.topic .row.w55,.topic .row.c3{grid-template-columns:minmax(0,1fr)}}
@media (min-width:1101px){.top button{display:none}}
@media (max-width:1100px){
  .wrap{grid-template-columns:minmax(0,1fr)}
  nav.toc{position:fixed;inset:61px 0 0 0;height:auto;z-index:30;transform:translateX(-100%);transition:transform .2s;
    box-shadow:0 10px 30px rgba(0,0,0,.15);max-width:360px}
  body.open nav.toc{transform:none}
}
@media (max-width:760px){
  .topic .flow{flex-direction:column;flex-wrap:nowrap;align-items:stretch}
  .topic .flow .bx{width:auto;max-width:none;flex:none}
  .topic .flow .ar{transform:rotate(90deg);align-self:center;line-height:1}
}
@media (max-width:600px){
  .topic .mapgrid{grid-template-columns:repeat(2,minmax(0,1fr))}
  .topic .mapgrid>:nth-child(5){order:8}.topic .mapgrid>:nth-child(6){order:7}
  .topic .mapgrid>:nth-child(7){order:6}.topic .mapgrid>:nth-child(8){order:5}
}
@media (max-width:600px){.topic .stack .lv{grid-template-columns:minmax(0,1fr);gap:2px}
.topic .ver{display:none}.topic{padding:12px;border-radius:14px}.topic .zoom{zoom:1.22}.hero p{font-size:16px}}
@media (prefers-reduced-motion:reduce){nav.toc{transition:none}}
:root[data-theme=dark] :is(.top,nav.toc,main){filter:invert(.9) hue-rotate(180deg)}
:root[data-theme=dark] :is(.top,main) img{filter:invert(1) hue-rotate(180deg)}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]) :is(.top,nav.toc,main){filter:invert(.9) hue-rotate(180deg)}
  :root:not([data-theme=light]) :is(.top,main) img{filter:invert(1) hue-rotate(180deg)}}
"""

JS = """
{
const q = document.getElementById('q'), hits = document.getElementById('hits');
const topics = [...document.querySelectorAll('.topic')];
const links = [...document.querySelectorAll('nav.toc a[data-id]')];
const text = new Map(topics.map(t => [t.id, t.textContent.toLowerCase()]));
q.addEventListener('input', () => {
  const v = q.value.trim().toLowerCase();
  let n = 0;
  topics.forEach(t => { const ok = !v || text.get(t.id).includes(v); t.classList.toggle('hide', !ok); if (ok) n++; });
  links.forEach(a => a.classList.toggle('hide', !!v && !text.get(a.dataset.id).includes(v)));
  hits.textContent = v ? (n ? n + ' topic' + (n > 1 ? 's' : '') + ' mention “' + q.value.trim() + '”' : 'No topic mentions that') : '';
});
document.getElementById('menu').addEventListener('click', () => document.body.classList.toggle('open'));
links.forEach(a => a.addEventListener('click', () => document.body.classList.remove('open')));
document.querySelectorAll('.topic a[href^="#pg-"]').forEach(a => a.addEventListener('click', () => {
  if (q.value) { q.value = ''; q.dispatchEvent(new Event('input')); }
}));
document.querySelectorAll('.topic pre:not(.out)').forEach(pre => {
  const b = document.createElement('button'); b.className = 'cp'; b.type = 'button'; b.textContent = 'Copy';
  b.addEventListener('click', async () => {
    const code = [...pre.childNodes].filter(n => n !== b).map(n => n.textContent).join('');
    try { await navigator.clipboard.writeText(code); b.textContent = 'Copied'; }
    catch (e) { b.textContent = 'Select and copy'; }
    setTimeout(() => { b.textContent = 'Copy'; }, 1600);
  });
  pre.append(b);
});
document.querySelectorAll('.topic table').forEach(t => {
  if (t.parentElement.classList.contains('tw')) return;
  const w = document.createElement('div'); w.className = 'tw'; t.before(w); w.append(t);
});
const seen = new IntersectionObserver(es => es.forEach(e => {
  if (!e.isIntersecting) return;
  links.forEach(a => a.classList.toggle('on', a.dataset.id === e.target.id));
  const on = links.find(a => a.dataset.id === e.target.id);
  if (on && innerWidth > 1100) on.scrollIntoView({block: 'nearest'});
}), {rootMargin: '-80px 0px -70% 0px'});
topics.forEach(t => seen.observe(t));
}
"""


def main() -> None:
    pages = build.collect()
    titles = {p["id"]: p.get("title") or p["id"] for p in pages}
    css = kit.CSS + "".join(
        getattr(importlib.import_module(m), "EXTRA_CSS", "") for m in build.MODULES
        if importlib.util.find_spec(m))
    css = css.replace("JBM", "'JetBrains Mono'").replace("@page { size: A4; margin: 0; }", "")
    logo = logo_uri()
    shown = [p for p in pages if p["id"] not in SKIP]

    # contents rail
    toc, cur = [], object()
    for p in shown:
        ch = p.get("ch")
        if ch != cur:
            cur = ch
            if ch:
                name, c, _, _ = kit.CHAPTERS[ch]
                toc.append(f'<h4 style="--c:{c}"><b>{ch}</b>{name}</h4>')
            else:
                toc.append('<h4 style="--c:#4338ca"><b>★</b>Start and summaries</h4>')
        c = kit.CHAPTERS[ch][1] if ch else "#4338ca"
        toc.append(f'<a style="--c:{c}" data-id="pg-{p["id"]}" href="#pg-{p["id"]}">{h.escape(p.get("title") or p["id"])}</a>')

    # home band: the chapter map
    import p_front
    chs = []
    for n, t, sub, a, _ in p_front.ITEMS:
        name, c, bg, line = kit.CHAPTERS[n]
        chs.append(f'<a href="#pg-{a}" style="--c:{c};--bg:{bg};--line:{line}"><b>{n}</b>'
                   f'<strong>{h.escape(t)}</strong><span>{h.escape(sub)}</span></a>')

    secs = []
    for i, p in enumerate(shown):
        ch = p.get("ch")
        if ch:
            _, c, bg, line = kit.CHAPTERS[ch]
        else:
            c, bg, line = "#4338ca", "#f8f9fc", "#c7cbe8"
        num = p.get("num") or (str(ch) if ch else "★")
        prev_ = shown[i - 1] if i else None
        next_ = shown[i + 1] if i + 1 < len(shown) else None
        pn = '<div class="pn">'
        if prev_:
            pn += f'<a href="#pg-{prev_["id"]}">← {h.escape(prev_.get("title") or "")}</a>'
        if next_:
            pn += f'<a href="#pg-{next_["id"]}">{h.escape(next_.get("title") or "")} →</a>'
        pn += "</div>"
        body = p["html"] if "html" in p else p["body"]
        secs.append(
            f'<section id="pg-{p["id"]}" class="topic {p.get("cls", "")}" style="--c:{c};--bg:{"#fff" if p.get("white") else bg};--line:{line}">'
            f'<div class="zoom"><div class="hdr"><div class="num">{num}</div><div><div class="kick">{p["kicker"]}</div>'
            f'<h2 class="h1">{p["title"]}</h2></div><div class="ver">{p["ver"]}</div></div>'
            f'<div class="body">{resolve(body, titles)}</div></div>{pn}</section>')

    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>LLM Foundations for Agent Builders</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;700&family=Lexend:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>{css}
.hdr .h1 {{ margin: .3mm 0 0; font-size: 16pt; color: #1e1b4b; font-weight: 700; line-height: 1.15; }}
{WEB_CSS}</style></head><body>
<header class="top"><a href="#top" aria-label="Back to the start"><img src="{logo}" alt="phani ai journey logo"></a>
<span class="nm">phani <i>ai</i> journey</span><button id="menu" type="button" aria-label="Open contents">Contents</button></header>
<div class="wrap"><nav class="toc" aria-label="Contents"><input id="q" class="search" type="search" placeholder="Search the handbook" aria-label="Search the handbook">
<div id="hits" class="hits" aria-live="polite"></div>{''.join(toc)}</nav>
<main id="top"><div class="hero"><div class="k">Quick reference · from Python to prompt injection</div>
<h1>LLM Foundations for Agent Builders</h1>
<p>Everything you need before RAG and agents: the Python underneath, how the model works inside, how it was trained, how you steer it, and how it gets attacked. Every code listing marked ✓ TESTED was run; outputs shown are real.</p>
<div class="chmap">{''.join(chs)}</div>
<div class="dl"><a href="LLM_Foundations_for_Agent_Builders.pdf">PDF · screen (60 pages)</a>
<a href="LLM_Foundations_for_Agent_Builders_PRINT.pdf">PDF · print (99 pages)</a>
<a href="LLM_Foundations_tested_code.zip">Tested code (.zip)</a>
<a href="https://github.com/phani0526/learning-agentic-ai">Source on GitHub</a></div>
<details class="more"><summary>More free resources from the series</summary><ul>
<li><a href="../handbooks/Python-for-Agentic-AI.pdf">Python for Agentic AI</a>: handbook, 65 pages</li>
<li><a href="../handbooks/Inside_a_Large_Language_Model_Visual_Guide.pdf">Inside a Large Language Model</a>: visual guide, 13 sheets · <a href="../posters/Inside_a_Large_Language_Model_Poster.pdf">poster</a></li>
<li><a href="../handbooks/Building-AI-Applications-Field-Manual.pdf">Building Applications with AI: Field Manual</a>: 31 pages</li>
<li>Cheat sheets: <a href="../cheatsheets/Python_for_Agentic_AI_Cheat_Sheet_Booklet.pdf">booklet</a> · <a href="../cheatsheets/Asyncio_Cheat_Sheet_A3.pdf">asyncio</a> · <a href="../cheatsheets/httpx_Pydantic_Cheat_Sheet_A3.pdf">httpx and Pydantic</a> · <a href="../cheatsheets/pytest_Agent_Essentials_Cheat_Sheet_A3.pdf">pytest and agent essentials</a></li>
</ul></details>
<div class="meta">Edition 1 · web · as of November 2026 · facts that change fast carry a <span class="vf">verify</span> tag ·
<a href="../">All volumes of Learning Agentic AI</a></div></div>
{''.join(secs)}</main></div>
<script>{JS}</script></body></html>"""
    out = build.OUT / "web" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(doc)
    left = re.findall(r"\{\{p:[\w-]+\}\}|\{\{TOTAL\}\}|file://", doc)
    print(f"{len(shown)} topics, {len(doc) // 1024} KB -> {out}", "LEFTOVER" if left else "", left[:5])


if __name__ == "__main__":
    main(*sys.argv[1:])
