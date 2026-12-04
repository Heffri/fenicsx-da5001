#!/usr/bin/env python3
"""Build the FEniCSx site. Reads parts/chNN.html and parts/errors_*.json,
writes index.html, chNN.html, errors.html in this folder, then link-checks.
Stdlib only. Usage: python build.py"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PARTS = ROOT / "parts"
SITE = "FEniCSx for DA5001"
SITE_FULL = "FEniCSx for DA5001 Numerical Analysis II"
CDN = "https://cdn.jsdelivr.net/npm/"
CH_RE = re.compile(r"^ch(\d\d)\.html$")


def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def head(title, desc):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{CDN}katex@0.16.11/dist/katex.min.css">
<link rel="stylesheet" href="assets/site.css">
<script>try{{var t=localStorage.getItem("fenicsx-site-theme");if(t)document.documentElement.setAttribute("data-theme",t)}}catch(e){{}}</script>
<script src="assets/site.js" defer></script>
</head>
<body>
"""


def header(current):
    def a(href, label, key):
        cur = ' aria-current="page"' if key == current else ""
        return f'<a href="{href}"{cur}>{label}</a>'
    return f"""<header class="site-head"><div class="inner">
<a class="brand" href="index.html">{SITE}</a>
<nav aria-label="Main">{a("index.html", "Home", "home")}{a("setup/", "Setup", "setup")}{a("index.html#chapters", "Chapters", "chapters")}{a("errors.html", "Common errors", "errors")}</nav>
<button class="theme-toggle" type="button" aria-label="Switch between light and dark theme">Light / dark</button>
</div></header>
"""


FOOT = """<footer class="site-foot band"><div class="wrap">
<p>Unofficial study material for DA5001 Numerical Analysis II. Code runs on your own computer in the <code>fenicsx-env</code> environment (dolfinx 0.11, Python 3.12). Not affiliated with the course page or compendium.</p>
</div></footer>
</body>
</html>
"""


def read_chapters():
    chs = []
    for f in sorted(PARTS.glob("ch[0-9][0-9].html")):
        m = CH_RE.match(f.name)
        if not m:
            continue
        frag = f.read_text(encoding="utf-8")
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", frag, re.S)
        lead = re.search(r'<p class="lead"[^>]*>(.*?)</p>', frag, re.S)
        secs = re.findall(r'<section[^>]*\bid="([^"]+)"[^>]*>\s*<h2[^>]*>(.*?)</h2>', frag, re.S)
        chs.append({
            "n": int(m.group(1)), "file": f.name, "frag": frag,
            "title_html": h1.group(1).strip() if h1 else f"Chapter {int(m.group(1))}",
            "title": strip_tags(h1.group(1)) if h1 else f"Chapter {int(m.group(1))}",
            "lead_html": lead.group(1).strip() if lead else "",
            "lead": strip_tags(lead.group(1)) if lead else "",
            "secs": secs,
            "warn": [] if h1 and lead else ["missing <h1> or <p class=\"lead\">"],
        })
    return chs


OFFICIAL_BASE = "https://jsdokken.com/dolfinx-tutorial/stable/"
# Matching pages of the official FEniCSx tutorial (J. S. Dokken), per chapter.
OFFICIAL = {
    1: [("Solving the Poisson equation", "chapter1/fundamentals.html"),
        ("Implementation", "chapter1/fundamentals_code.html"),
        ("An overview of the FEniCS Project", "fem.html")],
    2: [("Implementation of the Poisson problem (plotting with pyvista)", "chapter1/fundamentals_code.html"),
        ("Deflection of a membrane: evaluating a function at points", "chapter1/membrane_code.html")],
    3: [("Combining Dirichlet and Neumann conditions", "chapter3/neumann_dirichlet_code.html"),
        ("Setting multiple Dirichlet conditions", "chapter3/multiple_dirichlet.html"),
        ("Setting multiple Dirichlet, Neumann, and Robin conditions", "chapter3/robin_neumann_dirichlet.html"),
        ("Singular Poisson problem (pure Neumann)", "chapter2/singular_poisson.html")],
    4: [("Error control: computing convergence rates", "chapter4/convergence.html")],
    5: [("Deflection of a membrane: making a mesh with Gmsh", "chapter1/membrane_code.html"),
        ("Defining subdomains for different materials (reading meshes and tags)", "chapter3/subdomains.html"),
        ("Using ParaView for visualization", "chapter1/membrane_paraview.html")],
    6: [("The heat equation", "chapter2/heat_equation.html"),
        ("Diffusion of a Gaussian function", "chapter2/diffusion_code.html"),
        ("A known analytical solution", "chapter2/heat_code.html")],
}


def official_box(n):
    links = OFFICIAL.get(n)
    if not links:
        return ""
    items = "".join(f'<li><a href="{OFFICIAL_BASE}{u}">{t}</a></li>' for t, u in links)
    return ('\n<aside class="note official"><p><strong>In the official FEniCSx tutorial.</strong> '
            "The same topics, with complete programs and more examples, are in the official tutorial by J. S. Dokken. "
            "It is the reference to keep after this course. This chapter explains the ideas for DA5001; the official pages show the full code:</p>"
            f"<ul>{items}</ul></aside>\n")


def build_chapter(ch, prev, nxt):
    n = ch["n"]
    title = f"Chapter {n}: {ch['title']} | {SITE}"
    out = [head(title, ch["lead"][:200]), header("chapters")]
    out.append('<main class="band"><div class="wrap">\n')
    out.append(f'<span class="chapter-label">Chapter {n}</span>\n')
    frag = ch["frag"]
    toc = ""
    if ch["secs"]:
        items = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in ch["secs"])
        toc = f'<nav class="toc" aria-label="On this page"><b>On this page</b><ol>{items}</ol></nav>\n'
    # insert the table of contents after the lead paragraph (or after the h1)
    m = re.search(r'<p class="lead"[^>]*>.*?</p>', frag, re.S) or re.search(r"</h1>", frag)
    if m and toc:
        frag = frag[:m.end()] + "\n" + toc + frag[m.end():]
    elif toc:
        frag = toc + frag
    out.append(frag)
    out.append(official_box(n))
    out.append(f'\n<div class="done-row"><label><input type="checkbox" data-done="ch{n:02d}"> Mark chapter {n} as done (saved in this browser only)</label></div>\n')
    out.append('<div class="pager">')
    if prev:
        out.append(f'<a class="prev" href="{prev["file"]}"><small>Previous</small>Chapter {prev["n"]}: {prev["title_html"]}</a>')
    if nxt:
        out.append(f'<a class="next" href="{nxt["file"]}"><small>Next</small>Chapter {nxt["n"]}: {nxt["title_html"]}</a>')
    else:
        out.append('<a class="next" href="errors.html"><small>Next</small>Common errors</a>')
    out.append("</div>\n</div></main>\n")
    out.append(FOOT)
    (ROOT / ch["file"]).write_text("".join(out), encoding="utf-8")


def build_index(chs):
    out = [head(SITE_FULL, "FEniCSx explained line by line for the finite element exercises of DA5001."), header("home")]
    out.append(f"""<section class="hero band"><div class="wrap">
<h1>{SITE_FULL}</h1>
<p>FEniCSx explained line by line, for the finite element exercises of the course. Each chapter starts from a small problem, shows the maths, then goes through the FEniCSx calls one at a time: what each one does, what it returns and why it is there. You write the program yourself, in your own file.</p>
<p>You do not need to have used FEniCSx before. Every term is defined when it first appears.</p>
</div></section>
<main class="band"><div class="wrap">
<aside class="note"><p><strong>Where the code runs.</strong> The programs run on your own computer, in the <code>fenicsx-env</code> environment from the setup guide. They do not run in the browser. The tutorial explains; you write your own code, line by line, in your own files.</p></aside>
<h2 id="start">Start here</h2>
<ol class="start">
<li><b>Install</b><p>Install FEniCSx and run a test problem. Follow the <a href="setup/">setup guide</a> first.</p></li>
<li id="chapters"><b>Work through the chapters</b><p>In order. Each one builds on the last. The tick shows what you marked as done in this browser.</p>
""")
    if chs:
        out.append('<div class="cards">')
        for c in chs:
            out.append(f'<a class="card" data-chapter="ch{c["n"]:02d}" href="{c["file"]}"><span class="tick" aria-label="done">&#10003;</span><span class="num">Chapter {c["n"]}</span><b>{c["title_html"]}</b><span class="sum">{c["lead_html"]}</span></a>')
        out.append("</div>")
    else:
        out.append("<p>Chapters will appear here.</p>")
    out.append("""</li>
<li><b>Look up an error</b><p>Stuck on an error message? Search the <a href="errors.html">common errors</a> page.</p></li>
<li><b>Go further</b><p>The <a href="https://jsdokken.com/dolfinx-tutorial/stable/">official FEniCSx tutorial</a> by J. S. Dokken is the reference: complete programs, many more problems, kept up to date with new FEniCSx versions. This site explains the parts the course needs; each chapter ends with links to the matching official pages.</p></li>
</ol>
</div></main>
""")
    out.append(FOOT)
    (ROOT / "index.html").write_text("".join(out), encoding="utf-8")


def inline_md(s):
    s = html.escape(s)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", s)


def build_errors(chs):
    items = []
    for f in sorted(PARTS.glob("errors_*.json")):
        m = re.search(r"errors_ch(\d+)", f.name)
        chn = int(m.group(1)) if m else None
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"PROBLEM: cannot read {f.name}: {e}")
            continue
        if not isinstance(data, list):
            print(f"PROBLEM: {f.name} is not a list")
            continue
        for d in data:
            if isinstance(d, dict) and d.get("error"):
                items.append((chn, d))
    out = [head(f"Common errors | {SITE}", "Error messages students hit with FEniCSx, with cause and fix."), header("errors")]
    out.append('<main class="band"><div class="wrap">\n<h1>Common errors</h1>\n<p class="lead">Messages you are likely to meet, what causes them and how to fix them. Type part of the message to filter.</p>\n')
    out.append('<label for="err-filter" class="count">Filter</label><br><input id="err-filter" class="filter" type="search" placeholder="e.g. mesh, Constant, ufl, MPI" autocomplete="off">\n<p class="count" id="err-count"></p>\n')
    if not items:
        out.append("<p>No entries yet.</p>")
    for chn, d in items:
        sec = str(d.get("section", "") or "").strip()
        link = ""
        if sec:
            mm = re.match(r"^(?:ch(\d+)(?:\.html)?)?#?([\w\-]*)$", sec)
            if re.match(r"^ch\d+(\.html)?#", sec):
                href = re.sub(r"^(ch\d+)(\.html)?#", r"\1.html#", sec)
            elif chn is not None:
                href = f"ch{chn:02d}.html#{sec.lstrip('#')}"
            else:
                href = ""
            if href:
                label = f"Chapter {int(re.match(r'ch(\d+)', href).group(1))}"
                link = f'<p class="where">Explained in <a href="{html.escape(href, quote=True)}">{label}</a></p>'
        out.append(f'<article class="err"><div class="msg">{html.escape(str(d["error"]))}</div><dl><dt>Cause</dt><dd>{inline_md(str(d.get("cause","")))}</dd><dt>Fix</dt><dd>{inline_md(str(d.get("fix","")))}</dd></dl>{link}</article>')
    out.append("</div></main>\n")
    out.append(FOOT)
    (ROOT / "errors.html").write_text("".join(out), encoding="utf-8")
    return len(items)


def check_links(pages):
    problems = []
    ids = {}
    for p in pages:
        txt = (ROOT / p).read_text(encoding="utf-8")
        ids[p] = set(re.findall(r'\bid="([^"]+)"', txt))
    for p in pages:
        txt = (ROOT / p).read_text(encoding="utf-8")
        for href in re.findall(r'\bhref="([^"]*)"', txt):
            if re.match(r"^(https?:|mailto:|//|javascript:)", href) or href == "":
                continue
            path, _, frag = href.partition("#")
            if path == "":
                if frag and frag not in ids[p]:
                    problems.append(f"{p}: missing anchor #{frag}")
                continue
            if path.startswith("setup/") or path == "setup":
                continue  # placed by someone else
            target = ROOT / path
            if not target.exists():
                problems.append(f"{p}: broken link {href}")
            elif frag:
                if path in ids:
                    if frag not in ids[path]:
                        problems.append(f"{p}: missing anchor {href}")
                elif target.suffix == ".html":
                    t = target.read_text(encoding="utf-8")
                    if f'id="{frag}"' not in t:
                        problems.append(f"{p}: missing anchor {href}")
        for attr in ("src",):
            for v in re.findall(rf'\b{attr}="([^"]+)"', txt):
                if re.match(r"^(https?:|//|data:)", v):
                    continue
                if not (ROOT / v).exists():
                    problems.append(f"{p}: missing {attr} {v}")
    return problems


def main():
    chs = read_chapters()
    for c in chs:
        for w in c["warn"]:
            print(f"WARNING: {c['file']}: {w}")
    for i, c in enumerate(chs):
        build_chapter(c, chs[i - 1] if i else None, chs[i + 1] if i + 1 < len(chs) else None)
    build_index(chs)
    ne = build_errors(chs)
    pages = ["index.html", "errors.html"] + [c["file"] for c in chs]
    print(f"Built {len(chs)} chapter(s), {ne} error entries.")
    expected = {f"ch{i:02d}.html" for i in range(1, 7)}
    missing = sorted(expected - {c["file"] for c in chs})
    if missing:
        print("Note: no fragment yet for", ", ".join(missing))
    problems = check_links(pages)
    for pr in problems:
        print("PROBLEM:", pr)
    print("Link check:", "OK" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
