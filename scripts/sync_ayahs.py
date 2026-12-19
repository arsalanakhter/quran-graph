"""Create a note for every linked ayah, and (with --fetch) fill in Arabic text and translation.

    python3 scripts/sync_ayahs.py            # create missing ayah notes only
    python3 scripts/sync_ayahs.py --fetch    # also fill text from the Quran.com API

Fetched text is cached in data/text-cache.json so each ayah is fetched once.
Contributors edit links and notes; they never edit the arabic/translation fields.
"""
import json
import re
import sys
import time
import urllib.request

from quran import AYAHS, ROOT, TOPICS, ayah_exists, links, parse_ayah, read_note, write_note

CONFIG = json.loads((ROOT / "data" / "config.json").read_text())
CACHE_PATH = ROOT / "data" / "text-cache.json"


def linked_ayahs():
    keys = set()
    for folder in (TOPICS, AYAHS):
        for path in folder.glob("*.md"):
            for name in links(path.read_text(encoding="utf-8")):
                parsed = parse_ayah(name)
                if parsed and ayah_exists(*parsed):
                    keys.add(parsed)
    return sorted(keys)


def fetch(surah, ayah):
    url = (f"{CONFIG['api_base']}/verses/by_key/{surah}:{ayah}"
           f"?translations={CONFIG['translation_id']}&fields={CONFIG['arabic_field']}")
    req = urllib.request.Request(url, headers={"User-Agent": "quran-graph-build"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        verse = json.load(resp)["verse"]
    translation = verse["translations"][0]["text"] if verse.get("translations") else ""
    # Quran.com translations can carry footnote markup like <sup foot_note=...>1</sup>.
    translation = re.sub(r"<sup[^>]*>.*?</sup>", "", translation)
    translation = re.sub(r"<[^>]+>", "", translation).strip()
    return {"arabic": verse.get(CONFIG["arabic_field"], ""), "translation": translation}


def main():
    do_fetch = "--fetch" in sys.argv
    cache = json.loads(CACHE_PATH.read_text()) if CACHE_PATH.exists() else {}
    created = filled = 0
    for surah, ayah in linked_ayahs():
        path = AYAHS / f"{surah}-{ayah}.md"
        if path.exists():
            meta, body = read_note(path)
        else:
            meta, body = {}, "\nRelated:\n"
            created += 1
        meta = {
            "type": "ayah",
            "key": f"{surah}:{ayah}",
            "surah": surah,
            "ayah": ayah,
            "arabic": meta.get("arabic", ""),
            "translation": meta.get("translation", ""),
            "source": f"https://quran.com/{surah}/{ayah}",
        }
        key = f"{surah}:{ayah}"
        if do_fetch and key not in cache:
            cache[key] = fetch(surah, ayah)
            time.sleep(0.2)
        if key in cache:
            meta["arabic"], meta["translation"] = cache[key]["arabic"], cache[key]["translation"]
            filled += 1
        write_note(path, meta, body)
    if do_fetch:
        CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    print(f"ayah notes: {len(linked_ayahs())}, created: {created}, with text: {filled}")


if __name__ == "__main__":
    main()
