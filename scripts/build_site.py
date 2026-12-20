"""Build the static website into site/ from topics/ and ayahs/.

    python3 scripts/build_site.py

Pages: index (whole graph), one page per topic, one page per ayah. Each topic and ayah
page has a small graph of its neighborhood. Links between pages are relative, so the
site works at any address (for example a GitHub Pages project URL).
"""
import html
import json
import re
import shutil
from collections import defaultdict
from urllib.parse import quote

from quran import AYAHS, ROOT, TOPICS, links, parse_ayah, read_note

REPO = "arsalanakhter/quran-graph"
SITE = ROOT / "site"
VIS = "https://unpkg.com/vis-network@9.1.9/standalone/umd/vis-network.min.js"
E = html.escape

# ---------- load the vault ----------
topics, ayahs = {}, {}
for p in sorted(TOPICS.glob("*.md")):
    meta, body = read_note(p)
    items, related, desc = [], [], []
    for line in body.splitlines():
        s = line.strip()
        if s.startswith("- [["):
            name = links(s)[0]
            why = s.split("]]", 1)[1].strip()
            if parse_ayah(name):
                items.append((name, why))
        elif s.lower().startswith("related topics:"):
            related = [n for n in links(s) if not parse_ayah(n)]
        elif s and not s.startswith("#"):
            desc.append(s)
    topics[p.stem] = {"title": meta.get("title", p.stem), "status": meta.get("status", ""),
                      "desc": " ".join(desc), "items": items, "related": related}

for p in sorted(AYAHS.glob("*.md"), key=lambda p: parse_ayah(p.stem)):
    meta, body = read_note(p)
    rel = []
    for line in body.splitlines():
        s = line.strip()
        if s.startswith("- [["):
            name = links(s)[0]
            if parse_ayah(name):
                rel.append((name, s.split("]]", 1)[1].strip()))
    ayahs[p.stem] = {"key": meta.get("key", p.stem.replace("-", ":")), "arabic": meta.get("arabic", ""),
                     "translation": meta.get("translation", ""), "related": rel}

ayah_topics = defaultdict(list)
for slug, t in topics.items():
    for name, why in t["items"]:
        ayah_topics[name].append((slug, why))


# ---------- helpers ----------
def url(node_id, depth):
    up = "../" * depth
    return f"{up}topics/{node_id}.html" if node_id in topics else f"{up}ayahs/{node_id}.html"


def node(node_id, depth):
    if node_id in topics:
        return {"id": node_id, "label": topics[node_id]["title"].split(" (")[0], "type": "topic",
                "url": url(node_id, depth)}
    a = ayahs.get(node_id, {})
    return {"id": node_id, "label": a.get("key", node_id), "type": "ayah", "url": url(node_id, depth),
            "hover": (a.get("translation") or "")[:160]}


def graph_div(ids, edges, depth, focus=None, big=False):
    ids = [i for i in dict.fromkeys(ids) if i in topics or i in ayahs]
    keep = set(ids)
    data = {"nodes": [node(i, depth) for i in ids], "focus": focus,
            "edges": [{"source": s, "target": t, "type": k} for s, t, k in sorted(edges)
                      if s in keep and t in keep]}
    cls = "graph big" if big else "graph"
    return (f'<div class="{cls}" data-graph="{E(json.dumps(data, ensure_ascii=False))}"></div>'
            '<p class="legend"><span class="dot" style="background:var(--topic)"></span>Topic'
            '<span class="dot" style="background:var(--ayah)"></span>Ayah'
            ' · dashed lines are direct ayah-to-ayah links · click a dot to open it</p>')


def all_edges():
    edges = set()
    for slug, t in topics.items():
        for name, _ in t["items"]:
            edges.add((slug, name, "topic-ayah"))
        for r in t["related"]:
            if r in topics and (r, slug, "topic-topic") not in edges:
                edges.add((slug, r, "topic-topic"))
    for name, a in ayahs.items():
        for r, _ in a["related"]:
            if (r, name, "ayah-ayah") not in edges:
                edges.add((name, r, "ayah-ayah"))
    return edges


EDGES = all_edges()


def page(title, body, depth):
    up = "../" * depth
    nav = "".join(f'<a href="{up}topics/{s}.html">{E(t["title"].split(" (")[0])}</a>'
                  for s, t in topics.items())
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} · Quran Knowledge Graph</title>
<meta name="description" content="An open graph linking ayahs of the Quran by topic.">
<link rel="stylesheet" href="{up}style.css">
</head><body>
<header class="top"><a class="brand" href="{up}index.html">Quran Knowledge Graph</a><nav>{nav}</nav></header>
<main>{body}</main>
<script src="{VIS}"></script><script src="{up}graph.js"></script>
</body></html>
"""


def ayah_text(a):
    ar = f'<p class="ar" lang="ar">{E(a["arabic"])}</p>' if a.get("arabic") else ""
    tr = (f'<p class="tr">{E(a["translation"])}</p>' if a.get("translation")
          else '<p class="tr pending">Text not filled in yet.</p>')
    return ar + tr


def actions(path_in_repo, suggest_ayah=""):
    q = f"&ayah={quote(suggest_ayah)}" if suggest_ayah else ""
    return (f'<div class="actions"><a href="https://github.com/{REPO}/issues/new?template=suggest-link.yml{q}">'
            f'Suggest a link</a><a href="https://github.com/{REPO}/edit/main/{path_in_repo}">Edit on GitHub</a>'
            f'<a href="https://github.com/{REPO}">About this project</a></div>')


# ---------- write ----------
if SITE.exists():
    shutil.rmtree(SITE)
(SITE / "topics").mkdir(parents=True)
(SITE / "ayahs").mkdir()
for f in ("style.css", "graph.js"):
    shutil.copy(ROOT / "web" / f, SITE / f)

# index
cards = "".join(
    f'<div class="ayah"><a class="key" href="topics/{s}.html">{E(t["title"])}</a>'
    f'<p class="why">{E(t["desc"])}</p><span class="muted">{len(t["items"])} ayahs</span></div>'
    for s, t in topics.items())
index = (f'<h1>Quran Knowledge Graph</h1><p class="muted">Topics link to ayahs, and ayahs link to each other. '
         f'Pick a topic or click any dot to explore. The topic lists are early drafts under review, and '
         f'anyone can suggest a link.</p>'
         + graph_div(list(topics) + list(ayahs), EDGES, 0, big=True) + "<h2>Topics</h2>" + cards
         + actions("README.md"))
(SITE / "index.html").write_text(page("Home", index, 0), encoding="utf-8")

# topic pages: the topic, its ayahs, those ayahs' other topics and direct links
for slug, t in topics.items():
    mine = [n for n, _ in t["items"]]
    ids = [slug] + mine + t["related"]
    for n in mine:
        ids += [s for s, _ in ayah_topics[n]] + [r for r, _ in ayahs.get(n, {}).get("related", [])]
    body = (f'<h1>{E(t["title"])}</h1><p>{E(t["desc"])}</p>'
            + (f'<p class="muted">Status: {E(t["status"])}</p>' if t["status"] else "")
            + graph_div(ids, EDGES, 1, focus=slug))
    for n, why in t["items"]:
        a = ayahs.get(n, {"key": n})
        others = "".join(f'<a class="chip" href="{s}.html">{E(topics[s]["title"].split(" (")[0])}</a>'
                         for s, _ in ayah_topics[n] if s != slug)
        body += (f'<div class="ayah"><a class="key" href="../ayahs/{n}.html">{E(a["key"])}</a>'
                 f'<p class="why">{E(why)}</p>{ayah_text(a)}'
                 + (f'<div class="chips"><span class="muted">Also in:</span>{others}</div>' if others else "")
                 + "</div>")
    body += actions(f"topics/{slug}.md")
    (SITE / "topics" / f"{slug}.html").write_text(page(t["title"], body, 1), encoding="utf-8")

# ayah pages: the ayah, its topics, direct links, and ayahs sharing a topic
for name, a in ayahs.items():
    my_topics = [s for s, _ in ayah_topics[name]]
    direct = [r for r, _ in a["related"]]
    siblings = [n for s in my_topics for n, _ in topics[s]["items"] if n != name]
    ids = [name] + my_topics + direct + siblings
    chips = "".join(f'<a class="chip" href="../topics/{s}.html">{E(topics[s]["title"])}</a>'
                    for s in my_topics)
    s_num, a_num = parse_ayah(name)
    body = (f'<h1>Ayah {E(a["key"])}</h1>{ayah_text(a)}'
            f'<p class="muted"><a href="https://quran.com/{s_num}/{a_num}">Read on Quran.com</a></p>'
            + (f'<div class="chips"><span class="muted">Topics:</span>{chips}</div>' if chips else "")
            + graph_div(ids, EDGES, 1, focus=name))
    if a["related"]:
        body += "<h2>Directly linked ayahs</h2>" + "".join(
            f'<div class="ayah"><a class="key" href="{r}.html">{E(ayahs[r]["key"])}</a>'
            f'<p class="why">{E(why)}</p>{ayah_text(ayahs[r])}</div>' for r, why in a["related"] if r in ayahs)
    body += actions(f"ayahs/{name}.md", a["key"])
    (SITE / "ayahs" / f"{name}.html").write_text(page(f'Ayah {a["key"]}', body, 1), encoding="utf-8")

(SITE / ".nojekyll").write_text("")
print(f"site: {1 + len(topics) + len(ayahs)} pages in {SITE}")
