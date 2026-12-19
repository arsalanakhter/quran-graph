"""Write site/graph.json: nodes (topics, ayahs) and edges (topic-ayah, ayah-ayah, topic-topic)."""
import json

from quran import AYAHS, ROOT, TOPICS, links, parse_ayah, read_note

nodes, edges = [], set()
for path in sorted(TOPICS.glob("*.md")):
    meta, body = read_note(path)
    nodes.append({"id": path.stem, "type": "topic", "label": meta.get("title", path.stem)})
    for name in links(body):
        kind = "topic-ayah" if parse_ayah(name) else "topic-topic"
        edges.add((path.stem, name, kind))
for path in sorted(AYAHS.glob("*.md")):
    meta, body = read_note(path)
    nodes.append({"id": path.stem, "type": "ayah", "label": meta.get("key"),
                  "translation": meta.get("translation", "")})
    for name in links(body):
        edges.add((path.stem, name, "ayah-ayah"))

out = ROOT / "site" / "graph.json"
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps({"nodes": nodes, "edges": [
    {"source": s, "target": t, "type": k} for s, t, k in sorted(edges)]}, ensure_ascii=False, indent=1))
print(f"graph.json: {len(nodes)} nodes, {len(edges)} edges")
