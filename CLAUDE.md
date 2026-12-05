# STANDARDS: pravidla pro každou sešnu

Repo je skill `sw-standardy` (kořen repa = kořen skillu) a globální deník přes projekty (`denik/`). Návod k použití je v `SKILL.md`; tady jsou pravidla pro práci **na** repu.

## Na začátku

1. Přečti `denik/lessons.md` a sekci Varování v `.std/digest.md`.
2. `python3 scripts/std.py session start "co dnes" --repo .`

## Kde co je

| Otázka | Soubor |
|---|---|
| Standardy, meze, úrovně | `standards.json` (jediný zdroj; verze skillu = `version` tady) |
| Jak se kontroly počítají | `scripts/chk_code.py` (A–D), `scripts/chk_app.py` (E–J), `scripts/std.py` (skóre, křivka, ráčna) |
| Proč je to takhle, kalibrace, předchůdci | `references/proc.md` |
| Mapa souborů | `docs/MAP.md` (generuje `std.py map`) |
| Deník tohoto repa | `.std/journal.jsonl`, výtah `.std/digest.md` |
| Deníky ostatních projektů | `denik/journal/<projekt>.jsonl`, výtah `denik/global.md` |

## Pravidla

- Změna kontroly → `python3 scripts/selftest.py` a `node scripts/test_shell.cjs`; obojí musí projít. Nový falešný poplach = nový případ v samotestu.
- Změna meze nebo nový standard → zvednout `version` v `standards.json`, záznam do `CHANGELOG.md` a `references/proc.md`, kalibrace aspoň na dvou reálných repech.
- Lekci do `denik/lessons.md` zapisovat až po ověření v datech (`.std/out/last.json`, deníky), s rozsahem a důkazem.
- Moduly do 600 řádků; jen standardní knihovna Pythonu; šablony JS bez závislostí a bez `innerHTML`.
- Repo dodržuje vlastní standardy na etapě S2: před commitem `python3 scripts/std.py check . --ratchet`.
- Commity jako `Kristína (Claude) <noreply@anthropic.com>`.

## Na konci

`python3 scripts/std.py session end "shrnutí" --repo .`, případně `std.py accept .`, commit, push.
