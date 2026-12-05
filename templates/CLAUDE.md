# Pravidla pro každou sešnu

Krátké schválně. Podrobnosti v `docs/`.

## Na začátku

1. Přečti `.std/lessons.md` a sekci Varování v `.std/digest.md` (výtah deníku). Pak `TODO.md`.
2. `python3 <skill>/scripts/std.py session start "co dnes"`.

## Kde co je

| Otázka | Soubor |
|---|---|
| Co se dělá teď | `TODO.md` |
| Kde je který modul | `docs/MAP.md` (generuje `std.py map`) |
| Proč je to takhle | `.std/journal.jsonl` (záznamy `dec`), `docs/DECISIONS.md` |
| Co nefungovalo a za jakých podmínek | `.std/digest.md` → Varování, Znovu zvážit |

## Pravidla

- Zdroj je `src/`; `dist/` se needituje ručně.
- Nová nastavitelná hodnota jde do schématu nastavení, ne do kódu.
- Co se vytvoří, vlastní disposer.
- Pokus, rozhodnutí, chyba s příčinou → `std.py log …` hned, ne na konci.
- Před commitem: `npm test` a `std.py check --ratchet`.

## Na konci

`std.py session end "shrnutí"`; nové lekce do `.std/lessons.md` (max 40 řádků celkem).
