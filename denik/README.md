# Globální deník přes projekty (L3)

- `journal/<projekt>.jsonl` — kopie `.std/journal.jsonl` z každého projektu, přepisuje se na konci sešny.
- `global.md` — GENERATED: `python3 scripts/std.py digest --global denik/journal --out denik/global.md`.
- `lessons.md` — kurátorské lekce platné ve více projektech (max 40 řádků, každý s rozsahem a důkazem).

Pravidlo: téma, které selhalo ve 2 a více projektech (sekce „Opakované problémy“ v `global.md`), je kandidát na nový standard, antipattern nebo zpřísnění meze ve skillu. Zobecňuje se až po druhém projektu.

Podrobnosti: `references/denik.md`.
