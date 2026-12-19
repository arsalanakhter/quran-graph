"""Check the vault. Exits non-zero on any problem so CI blocks the change.

Checks: every link points to a real ayah or an existing topic; ayah note names and
frontmatter match; every ayah linked from a topic carries a short reason on the same line;
every explicit ayah-to-ayah link carries a reason.
"""
import sys

from quran import AYAHS, TOPICS, ayah_exists, links, parse_ayah, read_note

errors = []
topic_names = {p.stem for p in TOPICS.glob("*.md")}
ayah_names = {p.stem for p in AYAHS.glob("*.md")}


def check_line_links(path, line, need_reason):
    for name in links(line):
        parsed = parse_ayah(name)
        if parsed:
            if not ayah_exists(*parsed):
                errors.append(f"{path.name}: [[{name}]] is not a real ayah")
            elif name not in ayah_names:
                errors.append(f"{path.name}: [[{name}]] has no note yet (run scripts/sync_ayahs.py)")
            elif need_reason and len(line.split("]]", 1)[1].strip()) < 3:
                errors.append(f"{path.name}: [[{name}]] needs a short reason after the link")
        elif name not in topic_names:
            errors.append(f"{path.name}: [[{name}]] is neither an ayah nor a topic")


for path in sorted(TOPICS.glob("*.md")):
    meta, body = read_note(path)
    if meta.get("type") != "topic" or not meta.get("title"):
        errors.append(f"{path.name}: needs type: \"topic\" and a title")
    for line in body.splitlines():
        check_line_links(path, line, need_reason=line.lstrip().startswith("- [["))

for path in sorted(AYAHS.glob("*.md")):
    meta, body = read_note(path)
    parsed = parse_ayah(path.stem)
    if not parsed or not ayah_exists(*parsed):
        errors.append(f"{path.name}: file name is not a real ayah key like 2-153")
        continue
    if meta.get("key") != f"{parsed[0]}:{parsed[1]}":
        errors.append(f"{path.name}: key in frontmatter does not match the file name")
    for line in body.splitlines():
        check_line_links(path, line, need_reason=line.lstrip().startswith("- [["))

if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"ok: {len(topic_names)} topics, {len(ayah_names)} ayahs")
