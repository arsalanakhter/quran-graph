"""Shared helpers: ayah keys, verse counts, and a tiny frontmatter reader/writer."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOPICS = ROOT / "topics"
AYAHS = ROOT / "ayahs"

# Number of ayahs in each surah, 1..114 (standard Hafs count, total 6236).
VERSE_COUNTS = [
    7, 286, 200, 176, 120, 165, 206, 75, 129, 109, 123, 111, 43, 52, 99, 128, 111, 110, 98, 135,
    112, 78, 118, 64, 77, 227, 93, 88, 69, 60, 34, 30, 73, 54, 45, 83, 182, 88, 75, 85,
    54, 53, 89, 59, 37, 35, 38, 29, 18, 45, 60, 49, 62, 55, 78, 96, 29, 22, 24, 13,
    14, 11, 11, 18, 12, 12, 30, 52, 52, 44, 28, 28, 20, 56, 40, 31, 50, 40, 46, 42,
    29, 19, 36, 25, 22, 17, 19, 26, 30, 20, 15, 21, 11, 8, 8, 19, 5, 8, 8, 11,
    11, 8, 3, 9, 5, 4, 7, 3, 6, 3, 5, 4, 5, 6,
]
assert len(VERSE_COUNTS) == 114 and sum(VERSE_COUNTS) == 6236

# Wiki links: [[2-153]] for ayahs, [[topic-slug]] for topics, optional |alias.
LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
AYAH_RE = re.compile(r"^(\d{1,3})-(\d{1,3})$")


def parse_ayah(name):
    """Return (surah, ayah) if name looks like an ayah key such as '2-153', else None."""
    m = AYAH_RE.match(name.strip())
    return (int(m.group(1)), int(m.group(2))) if m else None


def ayah_exists(surah, ayah):
    return 1 <= surah <= 114 and 1 <= ayah <= VERSE_COUNTS[surah - 1]


def links(text):
    return [m.group(1).strip() for m in LINK_RE.finditer(text)]


def read_note(path):
    """Split a note into (frontmatter dict, body). Values are JSON scalars or bare strings."""
    text = Path(path).read_text(encoding="utf-8")
    meta, body = {}, text
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            for line in text[4:end].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    v = v.strip()
                    try:
                        meta[k.strip()] = json.loads(v)
                    except json.JSONDecodeError:
                        meta[k.strip()] = v
            body = text[end + 5:]
    return meta, body


def write_note(path, meta, body):
    lines = ["---"] + [f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in meta.items()] + ["---"]
    Path(path).write_text("\n".join(lines) + "\n" + body, encoding="utf-8")
