"""Layout kit for the booklet: CSS + HTML helpers."""

import html
import re
from pathlib import Path

CODE = Path(__file__).parent.parent / "code"
ASSETS = Path(__file__).parent / "assets"
FONTS = ASSETS / "fonts"

CHAPTERS = {
    1: ("Python", "#0f766e", "#f0fdfa", "#99d5cc"),
    2: ("Tokens", "#0369a1", "#f0f9ff", "#9cc9e3"),
    3: ("Transformer", "#be185d", "#fdf2f8", "#efb1cf"),
    4: ("Inference", "#15803d", "#f0fdf4", "#a5d8b5"),
    5: ("Training", "#6d28d9", "#f5f3ff", "#c9b5f0"),
    6: ("Steering", "#4338ca", "#eef2ff", "#b6bdf0"),
}
CH_START = {1: "py-uv", 2: "s1", 3: "s5", 4: "s8", 5: "pre", 6: "sys"}
TAGS = {"basic": "#0f766e", "core": "#1d4ed8", "advanced": "#6d28d9",
        "expert": "#c2410c"}

_regions: dict[str, str] = {}


def snippet(file: str, region: str) -> str:
    key = f"{file}#{region}"
    if key not in _regions:
        src = (CODE / file).read_text()
        m = re.search(rf"# region: {re.escape(region)}\n(.*?)\n\s*# endregion",
                      src, re.S)
        if not m:
            raise KeyError(key)
        body = m.group(1)
        lines = body.split("\n")
        ind = min((len(l) - len(l.lstrip()) for l in lines if l.strip()),
                  default=0)
        body = "\n".join(l[ind:] for l in lines)
        imps = _imports_for(src, body)
        deps = _defined_elsewhere(src, body)
        if deps:
            imps = (imps + "\n" if imps else "") + f"# uses {', '.join(deps)} (defined in an earlier listing)"
        body = re.sub(r"\n\s*\n\s*\n", "\n\n", body)   # one blank line is enough on paper
        _regions[key] = (imps + "\n\n" + body) if imps else body
    return _regions[key]


def _defined_elsewhere(src: str, body: str) -> list[str]:
    """Top-level names from other listings that this listing reads."""
    import ast
    top = []
    for node in ast.parse(src).body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if not node.name.startswith("_"):
                top.append(node.name)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                for n in ast.walk(t):
                    if isinstance(n, ast.Name):
                        top.append(n.id)
    try:
        btree = ast.parse(body)
    except SyntaxError:
        return []
    local, loads = set(), []
    for n in ast.walk(btree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            local.add(n.name)
        elif isinstance(n, ast.arg):
            local.add(n.arg)
        elif isinstance(n, ast.Name):
            (local.add(n.id) if isinstance(n.ctx, ast.Store) else loads.append(n.id))
    return [t for t in dict.fromkeys(top) if t in loads and t not in local]


def _imports_for(src: str, body: str) -> str:
    """Import lines from the tested file that this listing actually uses."""
    import ast
    tree = ast.parse(src)
    out = []
    for node in tree.body:
        if isinstance(node, ast.Import):
            for a in node.names:
                name = a.asname or a.name.split(".")[0]
                if re.search(rf"\b{re.escape(name)}\b", body) and f"import {a.name}" not in body:
                    out.append(f"import {a.name}" + (f" as {a.asname}" if a.asname else ""))
        elif isinstance(node, ast.ImportFrom):
            used = [a.name for a in node.names
                    if re.search(rf"\b{re.escape(a.asname or a.name)}\b", body)]
            if used and f"from {node.module} import" not in body:
                line = f"from {node.module} import {', '.join(used)}"
                if len(line) > 56:
                    inner = ",\n    ".join(used)
                    line = f"from {node.module} import (\n    {inner},\n)"
                out.append(line)
    std = [l for l in out if l.split()[1].split(".")[0] in _STDLIB]
    third = [l for l in out if l not in std]
    return "\n".join(std + ([""] if std and third else []) + third)


_STDLIB = {"asyncio", "time", "json", "random", "os", "re", "html", "math", "logging",
           "collections", "itertools", "typing", "dataclasses", "datetime", "urllib",
           "pathlib", "functools"}


def fonts_css() -> str:
    out = []
    for w in (400, 500, 600, 700, 800):
        f = FONTS / f"lexend-latin-{w}-normal.woff2"
        out.append(f"@font-face{{font-family:Lexend;font-weight:{w};"
                   f"src:url('{f.resolve().as_uri()}') format('woff2');}}")
    for w in (400, 500, 700):
        f = FONTS / f"jetbrains-mono-latin-{w}-normal.woff2"
        out.append(f"@font-face{{font-family:JBM;font-weight:{w};"
                   f"src:url('{f.resolve().as_uri()}') format('woff2');}}")
    return "\n".join(out)


CSS = """
.vf { display:inline-block; font-size: .78em; font-weight:700; color:#92400e; background:#fef3c7; border:.5pt solid #f59e0b; border-radius: 1mm; padding: 0 .9mm; line-height:1.35; vertical-align: .08em; letter-spacing:.02em; }

@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body { font-family: Lexend, 'Noto Sans', 'Noto Sans Telugu', 'Noto Sans Devanagari', sans-serif;
       color: #334155; font-size: 7.9pt; line-height: 1.38;
       -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 210mm; height: 297mm; position: relative; overflow: hidden;
        padding: 9.5mm 11mm 14.5mm 11mm; page-break-after: always;
        background: var(--bg); display: flex; flex-direction: column; }
.page.white { background: #fff; }
.hdr { display: flex; align-items: flex-start; gap: 3.2mm; padding-bottom: 2.2mm;
       border-bottom: 1.6pt solid var(--c); margin-bottom: 2.4mm; }
.hdr .num { width: 9.5mm; height: 9.5mm; border-radius: 50%; background: var(--c);
            color: #fff; font-weight: 700; font-size: 12pt; display: flex;
            align-items: center; justify-content: center; flex: none; margin-top: 1.5mm; }
.hdr .kick { font-size: 7pt; letter-spacing: .14em; font-weight: 600; color: var(--c);
             text-transform: uppercase; }
.hdr h1 { margin: .3mm 0 0; font-size: 16pt; color: #1e1b4b; font-weight: 700;
          letter-spacing: -.01em; line-height: 1.15; }
.hdr .ver { margin-left: auto; font-family: JBM, monospace; font-size: 7pt; color: #475569;
            white-space: nowrap; margin-top: 1mm; }
.body { flex: 1; display: flex; flex-direction: column; gap: 2.1mm; min-height: 0; }
.row { display: grid; gap: 2.1mm; grid-template-columns: 1fr 1fr; align-items: stretch; }
.row.c3 { grid-template-columns: 1fr 1fr 1fr; }
.row.w64 { grid-template-columns: 1.55fr 1fr; }
.row.w46 { grid-template-columns: 1fr 1.55fr; }
.row.w55 { grid-template-columns: 1.5fr 1fr; }
.col { display: flex; flex-direction: column; gap: 2.1mm; min-width: 0; }
.card { background: #fff; border: 1.1pt solid var(--line); border-radius: 2.6mm;
        padding: 1.9mm 2.6mm 2mm; min-width: 0; }
.card.fill { flex: 1; }
.card h3 { margin: 0 0 1.1mm; font-size: 8.9pt; color: #1e1b4b; font-weight: 600;
           display: flex; align-items: center; gap: 1.6mm; }
.tag { font-size: 6.3pt; font-weight: 700; letter-spacing: .08em; color: #fff;
       padding: .45mm 1.5mm; border-radius: 1mm; text-transform: uppercase; }
p { margin: 0 0 1.2mm; }
p:last-child { margin-bottom: 0; }
b, strong { color: #1e1b4b; font-weight: 600; }
code { font-variant-ligatures: none; font-feature-settings: 'calt' 0, 'liga' 0; font-family: JBM, monospace; font-size: 7.1pt; color: var(--c); }
pre { font-variant-ligatures: none; font-feature-settings: 'calt' 0, 'liga' 0; font-family: JBM, monospace; font-size: 6.6pt; line-height: 1.36; margin: 1mm 0;
      background: #f8f9fb; border-left: 1.4mm solid var(--line); padding: 1.6mm 2.2mm;
      white-space: pre; overflow: hidden; color: #1f2937; border-radius: 0 1.2mm 1.2mm 0; }
pre .cm { color: #64748b; font-style: normal; }
pre .kw { color: #7c3aed; }
pre .st { color: #0f766e; }
pre .nb { color: #b45309; }
pre.out { background: #0f172a; color: #e2e8f0; border-left-color: var(--c); }
pre.out .cm { color: #94a3b8; }
.tested { font-size: 5.8pt; letter-spacing: .1em; font-weight: 700; color: #15803d;
          margin-left: auto; }
table { width: 100%; border-collapse: collapse; font-size: 7.3pt; }
th { text-align: left; color: var(--c); font-weight: 600; font-size: 7pt;
     border-bottom: .8pt solid var(--line); padding: .7mm 1.2mm .7mm 0; }
td { border-bottom: .5pt solid #e5e7eb; padding: .75mm 1.2mm .75mm 0; vertical-align: top; }
tr:last-child td { border-bottom: none; }
td.k { font-family: JBM, monospace; color: var(--c); font-size: 6.9pt; white-space: nowrap; }
td.kw { font-family: JBM, monospace; color: var(--c); font-size: 6.9pt; }
.mm { border-left: 1.2mm solid var(--c); padding: 1.6mm 2.6mm; background: #fff;
      border-radius: 0 2mm 2mm 0; font-size: 8.1pt; }
.note { font-size: 7.2pt; color: #475569; }
ul.t { margin: 0; padding-left: 3.6mm; }
ul.t li { margin: 0 0 .7mm; }
ol.t { margin: 0; padding-left: 4mm; }
ol.t li { margin: 0 0 .7mm; }
.flow { display: flex; align-items: stretch; gap: 1.2mm; flex-wrap: nowrap; margin: 1mm 0; }
.flow .bx { border: 1pt solid var(--c); border-radius: 1.6mm; padding: 1mm 1.6mm;
            text-align: center; background: #fff; min-width: 0; flex: 1;
            display: flex; flex-direction: column; justify-content: center; }
.flow .bx b { display: block; font-size: 7.4pt; }
.flow .bx span { display: block; font-size: 6.4pt; color: #475569; line-height: 1.25; }
.flow .bx.hi { background: var(--c); }
.flow .bx.hi b, .flow .bx.hi span { color: #fff; }
.flow .bx.warn { border-color: #c2410c; background: #fff7ed; }
.flow .bx.bad { border-color: #b91c1c; background: #fef2f2; }
.flow .ar { align-self: center; color: #64748b; font-size: 9pt; flex: none; }
.pill { display: inline-block; border: 1pt solid var(--c); color: var(--c); border-radius: 3mm;
        padding: .2mm 1.6mm; font-size: 6.6pt; font-weight: 600; margin: 0 .6mm .6mm 0; }
.ok { color: #15803d; font-weight: 700; }
.no { color: #b91c1c; font-weight: 700; }
.ftr { position: absolute; left: 11mm; right: 11mm; bottom: 6mm; display: flex;
       align-items: center; gap: 2mm; border-top: .6pt solid #d6d9e0; padding-top: 2mm; }
.ftr img { height: 5mm; }
.brand { font-weight: 700; color: #1e1b4b; font-size: 8.4pt; }
.brand i { font-style: normal; color: #4338ca; }
.chips { margin-left: auto; display: flex; gap: .8mm; }
a { color: inherit; text-decoration: none; }
.ref { color: var(--c); font-weight: 600; white-space: nowrap; }
a.chip { text-decoration: none; }
.sref { display: inline-block; background: var(--c); color: #fff; font-weight: 600;
        border-radius: 1mm; padding: 0 1.2mm; font-size: 6.4pt; white-space: nowrap; }
.see { font-size: 6.9pt; color: #475569; margin-top: 1mm; }
.chip { border: 1pt solid var(--cc); color: var(--cc); border-radius: 3mm;
        padding: .2mm 1.6mm; font-size: 6.5pt; font-weight: 600; }
.chip.on { background: var(--cc); color: #fff; }
.pno { font-family: JBM, monospace; font-size: 7.2pt; color: #475569; margin-left: 4mm; }
.big { font-size: 8.4pt; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 1.4mm 3mm; }
.mini { font-size: 6.8pt; color: #475569; }
.qa b { display: block; }
.dense td { font-size: 6.7pt; padding-top: .45mm; padding-bottom: .45mm; }
.dense td.kw { font-size: 6.5pt; }
.timeline { position: relative; height: 4.4mm; margin: .6mm 0; }
.timeline .bar { position: absolute; top: 0; height: 4.2mm; border: .9pt dashed var(--c);
                 border-radius: 1mm; font-size: 6.4pt; padding-left: 1mm; line-height: 4mm;
                 color: #1e1b4b; background: #fff; }
"""

_KW = r"\b(def|class|return|async|await|for|in|if|elif|else|try|except|finally|with|import|from|as|while|raise|yield|not|and|or|is|None|True|False|lambda|break|continue|pass)\b"


def hl(code: str) -> str:
    """Tiny highlighter: comments, strings, keywords."""
    out = []
    for line in code.split("\n"):
        # split off comment (naive: first # not inside quotes)
        cpos, q = -1, None
        for i, ch in enumerate(line):
            if q:
                if ch == q:
                    q = None
            elif ch in "\"'":
                q = ch
            elif ch == "#":
                cpos = i
                break
        code_part, com = (line, "") if cpos < 0 else (line[:cpos], line[cpos:])
        esc = html.escape(code_part, quote=False)
        parts = re.split(r"(\"[^\"]*\"|'[^']*')", esc)
        res = []
        for j, p in enumerate(parts):
            if j % 2:
                res.append(f'<span class="st">{p}</span>')
            else:
                res.append(re.sub(_KW, r'<span class="kw">\1</span>', p))
        s = "".join(res)
        if com:
            s += f'<span class="cm">{html.escape(com, quote=False)}</span>'
        out.append(s)
    return "\n".join(out)


def code(file: str, region: str) -> str:
    return f"<pre>{hl(snippet(file, region))}</pre>"


def raw(text: str, out: bool = False) -> str:
    cls = ' class="out"' if out else ""
    return f"<pre{cls}>{hl(text) if not out else html.escape(text)}</pre>"


def card(title: str, body: str, tag: str | None = None, cls: str = "",
         tested: bool = False) -> str:
    t = (f'<span class="tag" style="background:{TAGS[tag]}">{tag}</span>'
         if tag else "")
    tst = '<span class="tested">✓ TESTED</span>' if tested else ""
    return f'<div class="card {cls}"><h3>{t}<span>{title}</span>{tst}</h3>{body}</div>'


def row(*cols: str, cls: str = "") -> str:
    return f'<div class="row {cls}">{"".join(cols)}</div>'


def col(*items: str) -> str:
    return f'<div class="col">{"".join(items)}</div>'


def tbl(rows: list, head: list | None = None, key: bool = True,
        wrapkey: bool = False) -> str:
    h = ""
    if head:
        h = "<tr>" + "".join(f"<th>{x}</th>" for x in head) + "</tr>"
    body = []
    for r in rows:
        cells = []
        for i, c in enumerate(r):
            cl = (' class="kw"' if wrapkey else ' class="k"') if (key and i == 0) else ""
            cells.append(f"<td{cl}>{c}</td>")
        body.append("<tr>" + "".join(cells) + "</tr>")
    return f"<table>{h}{''.join(body)}</table>"


def flow(items: list, hi: tuple = (), warn: tuple = (), bad: tuple = ()) -> str:
    parts = []
    for i, it in enumerate(items):
        name, sub = it if isinstance(it, tuple) else (it, "")
        cl = "hi" if i in hi else "warn" if i in warn else "bad" if i in bad else ""
        parts.append(f'<div class="bx {cl}"><b>{name}</b>'
                     + (f"<span>{sub}</span>" if sub else "") + "</div>")
        if i < len(items) - 1:
            parts.append('<div class="ar">→</div>')
    return f'<div class="flow">{"".join(parts)}</div>'


def ul(items: list) -> str:
    return '<ul class="t">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def ol(items: list) -> str:
    return '<ol class="t">' + "".join(f"<li>{i}</li>" for i in items) + "</ol>"


def mm(text: str) -> str:
    return f'<div class="mm"><b>Mental model:</b> {text}</div>'


LOGO = (ASSETS / "logo.png").resolve().as_uri()


def footer(ch: int | None, pno: int, total: int) -> str:
    chips = []
    for n, (name, c, _, _) in CHAPTERS.items():
        on = " on" if n == ch else ""
        chips.append(f'<a class="chip{on}" style="--cc:{c}" href="#pg-{CH_START[n]}">{n} {name}</a>')
    return (f'<div class="ftr"><a href="#pg-cover" aria-label="Back to the cover"><img src="{LOGO}" alt="phani ai journey logo"></a><span class="brand">phani <i>ai</i> journey</span>'
            f'<div class="chips">{"".join(chips)}</div>'
            f'<span class="pno">{pno} / {total}</span></div>')


def page(pid: str, ch: int | None, kicker: str, title: str, ver: str,
         body: str, white: bool = False, num: str | None = None) -> dict:
    return {"id": pid, "ch": ch, "kicker": kicker, "title": title,
            "ver": ver, "body": body, "white": white, "num": num}


def ref(pid: str, label: str = "") -> str:
    lab = f"{label} " if label else ""
    return f'<a class="ref" href="#pg-{pid}">{lab}p.&nbsp;{{{{p:{pid}}}}}</a>'


def sheet(n: int) -> str:
    return (f'<a class="sref" href="#pg-s{n}">Diagram&nbsp;p.&nbsp;{{{{p:s{n}}}}}</a>')


def see(*parts: str) -> str:
    return f'<div class="see">{" ".join(parts)}</div>'


def render_page(p: dict, pno: int, total: int) -> str:
    if "html" in p:
        return p["html"].replace("{{PNO}}", str(pno)).replace("{{TOTAL}}", str(total))
    ch = p["ch"]
    if ch:
        _, c, bg, line = CHAPTERS[ch]
    else:
        c, bg, line = "#4338ca", "#f8f9fc", "#c7cbe8"
    num = p["num"] or (str(ch) if ch else "★")
    style = f"--c:{c};--bg:{'#fff' if p['white'] else bg};--line:{line}"
    return (f'<section id="pg-{p["id"]}" class="page {p.get("cls", "")}" style="{style}">'
            f'<div class="hdr"><div class="num">{num}</div><div>'
            f'<div class="kick">{p["kicker"]}</div><h1>{p["title"]}</h1></div>'
            f'<div class="ver">{p["ver"]}</div></div>'
            f'<div class="body">{p["body"]}</div>'
            f'{footer(ch, pno, total)}</section>')


def vf() -> str:
    """Inline badge for fast-changing facts."""
    return ' <span class="vf">verify</span>'
