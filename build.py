"""Builds the Everything AI static site from src/*.html fragments.
Run:  python build.py
"""
import re, json, html
from pathlib import Path

ROOT = Path(__file__).parent
SRC, OUT = ROOT / "src", ROOT
SITE = "https://acolyer13.github.io/everything-ai/"
HOME_TITLE = "Everything AI · A study guide from Python to generative AI"
HOME_DESC = (
    "A study guide covering Python, data science, machine learning, "
    "deep learning and generative AI, with later pages on tools, models, hardware and history."
)
OG_IMAGE = SITE + "assets/screenshot-home.png"

NAV_GROUPS = [
    ("Learn", ["python", "data-science", "machine-learning", "deep-learning", "generative-ai"]),
    ("Practice", ["playbook", "case-studies", "loops"]),
    ("Build", ["tools", "mcp", "slms", "models", "hardware", "llm", "fine-tuning"]),
    ("Reference", ["history", "pioneers", "llm-pioneers", "glossary"]),
]

PAGES = [
    ("index", "Home", "🏠", HOME_DESC),
    ("python", "Python", "🐍", "The language of AI: syntax, functions, OOP, threads"),
    ("data-science", "Data Science", "📊", "NumPy, linear algebra, statistics, probability, pandas, visualization"),
    ("machine-learning", "Machine Learning", "🤖", "Regression, classification, clustering, ensembles, recommenders"),
    ("deep-learning", "Deep Learning", "🧠", "Neural nets, optimizers, CNNs, RNNs, transformers, PyTorch"),
    ("generative-ai", "Generative AI", "✨", "LLMs, prompt engineering, APIs, limits and cost"),
    ("playbook", "Project Playbook", "🧭", "A practical checklist for taking a dataset to a trusted model"),
    ("case-studies", "Case Studies", "🗂️", "All 14 projects and how AI solves each one"),
    ("tools", "Tools", "🛠️", "Claude, Grok, Cursor, Antigravity, ChatGPT, OpenClaw, OpenCode, Hugging Face and Unsloth"),
    ("mcp", "MCP", "🔌", "How Anthropic's Model Context Protocol works, where it came from, and example connectors"),
    ("slms", "SLMs", "🔬", "Small language models: what they are, why they matter, and the future, including a model etched into a chip"),
    ("models", "Models", "🖥️", "Enterprise NVIDIA, big local machines, a 16 GB GPU, model types and BenchLM"),
    ("hardware", "Hardware", "⚙️", "Memory bandwidth and the best use of B200, RTX 5080, DGX, Apple M5 and M6"),
    ("llm", "Creating an LLM", "🏗️", "Build a language model from scratch on one GPU"),
    ("fine-tuning", "Finetuning an LLM", "🎛️", "A LoRA pipeline for improving a local LLM on one 16 GB GPU"),
    ("loops", "Loops", "🔁", "Repeatable loops for agents, engineering, research and writing"),
    ("history", "History of AI", "📜", "Eight eras from 1943 to today: symbolists vs connectionists, winters, deep learning, transformers"),
    ("pioneers", "AI Pioneers", "🧬", "The fathers of AI: Turing, McCarthy, Minsky, Hinton, Bengio and LeCun"),
    ("llm-pioneers", "LLM Pioneers", "🧠", "The fathers of LLMs: Goodfellow, Karpathy, Radford and more, plus a tour of Karpathy's GitHub"),
    ("glossary", "Glossary", "📖", "Searchable definitions"),
]

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", s).lower()).strip("-")

def strip_tags(s):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))).strip()

def wrap_tables(body):
    return re.sub(
        r"<table\b[^>]*>.*?</table>",
        lambda m: f'<div class="table-wrap">{m.group(0)}</div>',
        body,
        flags=re.S | re.I,
    )

def page_url(key):
    return SITE if key == "index" else SITE + f"{key}.html"

def page_file(key):
    return "index.html" if key == "index" else f"{key}.html"

index = []
rendered = {}
for i, (key, title, icon, desc) in enumerate(PAGES):
    body = (SRC / f"{key}.html").read_text(encoding="utf-8")
    heads = []
    def add_id(m):
        text = m.group(2)
        hid = slug(text)
        heads.append((hid, strip_tags(text)))
        return f'<h2 id="{hid}">{text}</h2>'
    body = re.sub(r"<h2>(\s*)(.*?)</h2>", add_id, body, flags=re.S)
    seen = {h for h, _ in heads} | set(re.findall(r'id="([^"]+)"', body))
    subs = []
    def add_sub_id(m):
        tag, text = m.group(1), m.group(2)
        base = slug(text) or tag
        hid, n = base, 2
        while hid in seen:
            hid, n = f"{base}-{n}", n + 1
        seen.add(hid)
        subs.append((hid, strip_tags(text)))
        return f'<{tag} id="{hid}">{text}</{tag}>'
    body = re.sub(r"<(h3|h4)>(.*?)</\1>", add_sub_id, body, flags=re.S)
    body = wrap_tables(body)
    rendered[key] = (body, heads)
    page_subs = subs
    url = page_file(key)
    index.append({"t": title, "u": url, "p": desc, "x": strip_tags(body)[:300]})
    for hid, ht in heads:
        # include the following paragraph text as searchable context
        m = re.search(rf'<h2 id="{hid}">.*?</h2>(.*?)(?=<h2 |$)', body, flags=re.S)
        ctx = strip_tags(m.group(1))[:400] if m else ""
        index.append({"t": ht, "u": f"{url}#{hid}", "p": title, "x": ctx})
    for hid, ht in page_subs:
        m = re.search(rf'<h[34] id="{re.escape(hid)}">.*?</h[34]>(.*?)(?=<h[234] |$)', body, flags=re.S)
        index.append({"t": ht, "u": f"{url}#{hid}", "p": title, "x": strip_tags(m.group(1))[:300] if m else ""})

(OUT / "assets" / "search-index.js").write_text("window.SEARCH_INDEX=" + json.dumps(index) + ";", encoding="utf-8")

def page(i):
    key, title, icon, desc = PAGES[i]
    body, heads = rendered[key]
    titles = {k: t for k, t, _, _ in PAGES}
    nav_parts = []
    for group, keys in NAV_GROUPS:
        links = []
        current = key in keys
        for k in keys:
            href = page_file(k)
            label = titles[k]
            if k == key:
                links.append(f'<a href="{href}" class="active" aria-current="page">{label}</a>')
            else:
                links.append(f'<a href="{href}">{label}</a>')
        nav_parts.append(
            f'<details class="nav-group{" current" if current else ""}">'
            f"<summary>{group}</summary>"
            f'<div class="nav-group-links">{"".join(links)}</div>'
            "</details>"
        )
    nav = "".join(nav_parts)
    toc = ""
    if heads and key != "index":
        links = "".join(f'<a href="#{h}">{t}</a>' for h, t in heads)
        toc = (
            '<aside class="toc">'
            '<details class="toc-panel">'
            "<summary>On this page</summary>"
            f'<nav aria-label="On this page">{links}</nav>'
            "</details></aside>"
        )
    single = " single" if (not toc) else ""
    pager = ""
    if key not in ("index",):
        prev = PAGES[i - 1] if i > 1 else None
        nxt = PAGES[i + 1] if i + 1 < len(PAGES) else None
        pager = '<div class="pager">' + (f'<a href="{prev[0]}.html">← {prev[1]}</a>' if prev else "<span></span>") + (f'<a href="{nxt[0]}.html">{nxt[1]} →</a>' if nxt else "<span></span>") + "</div>"
    doc_title = HOME_TITLE if key == "index" else f"{title} · Everything AI"
    canon = page_url(key)
    safe_title = html.escape(doc_title)
    safe_desc = html.escape(desc)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{safe_title}</title>
<meta name="description" content="{safe_desc}">
<link rel="canonical" href="{canon}">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Everything AI">
<meta property="og:title" content="{safe_title}">
<meta property="og:description" content="{safe_desc}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{OG_IMAGE}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{safe_title}">
<meta name="twitter:description" content="{safe_desc}">
<meta name="twitter:image" content="{OG_IMAGE}">
<link rel="stylesheet" href="assets/style.css">
</head><body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="bar">
<a class="logo" href="index.html">Everything <b>AI</b></a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
<button class="search-btn" type="button" aria-expanded="false" aria-controls="q">Search</button>
<nav class="main" id="site-nav" aria-label="Site">{nav}</nav>
<div class="search"><label class="visually-hidden" for="q">Search</label><input id="q" type="search" placeholder="Search  ( / )" autocomplete="off"><div id="results"></div></div>
</div></header>
<div class="wrap{single}">{toc}<main id="main">{body}{pager}</main></div>
<footer>Everything AI · a study guide to Python, data science, machine learning, deep learning and generative AI. · <a href="https://github.com/AColyer13/everything-ai">GitHub</a></footer>
<script src="assets/search-index.js"></script><script src="assets/app.js"></script>
</body></html>"""

for i, (key, *_ ) in enumerate(PAGES):
    (OUT / page_file(key)).write_text(page(i), encoding="utf-8")
print("built", len(PAGES), "pages,", len(index), "search entries")
