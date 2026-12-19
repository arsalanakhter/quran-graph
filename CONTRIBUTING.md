# Suggesting changes

There are two ways to help.

1. **No Git needed:** open an issue with the "Suggest a link" form. Give the ayah, the
   topic or second ayah, and why they are connected.
2. **With Git:** edit a topic or ayah note and open a pull request. Run
   `python3 scripts/sync_ayahs.py` and `python3 scripts/validate.py` first.

## Rules for links

- Every link needs a short reason on the same line.
- A source (tafsir, scholar, hadith) makes review faster and is encouraged.
- Never edit the `arabic` or `translation` fields; they come from Quran.com.
- Every suggestion is reviewed by a maintainer before it is merged.
