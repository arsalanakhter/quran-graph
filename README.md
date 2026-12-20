# Quran Knowledge Graph

An open, Obsidian-style graph that links ayahs of the Quran by topic, so anyone can
pick a topic, see its ayahs, and move from ayah to ayah through what connects them.

**Status:** early. Three draft topics (Patience, Mercy, Gratitude), awaiting review.

## How it is laid out

- `topics/` one note per topic. Each line links an ayah with a short reason: `- [[2-153]] ...`
- `ayahs/` one note per ayah, named `surah-ayah.md`. Arabic and translation are filled
  automatically from Quran.com. Notes may list related ayahs, each with a reason.
- `scripts/` sync, validate, and graph-building scripts (Python 3, no dependencies).

Open the folder in [Obsidian](https://obsidian.md) as a vault to see the graph locally.

## Website

Built from this repo on every change to `main` and served free by GitHub Pages at
https://arsalanakhter.github.io/quran-graph/

## Working on it

```
python3 scripts/sync_ayahs.py     # create notes for newly linked ayahs
python3 scripts/validate.py       # check links before opening a pull request
python3 scripts/build_graph.py    # write site/graph.json
python3 scripts/build_site.py     # build the website into site/
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to suggest changes.

## Text source

Arabic text and translation come from [Quran.com](https://quran.com). The terms for
storing translation text in this repo still need to be confirmed before the first
public build.
