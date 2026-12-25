# STANDARDS: pravidla pro každou sešnu

Repo je skill `sw-standardy` (kořen repa = kořen skillu) a globální deník přes projekty (`denik/`). Návod k použití je v `SKILL.md`; tady jsou pravidla pro práci **na** repu.

## Na začátku

1. Přečti `denik/lessons.md` a sekci Varování v `.std/digest.md`.
2. `python3 scripts/std.py session start "co dnes" --repo .`

## Kde co je

| Otázka | Soubor |
|---|---|
| Standardy, meze, úrovně | `standards.json` (jediný zdroj; verze skillu = `version` tady) |
| Jak se kontroly počítají | `scripts/chk_code.py` (A, C, D), `chk_lang.py` (B), `chk_app.py` (E–J), `chk_truth.py` (K), `chk_desktop.py` (typ desktop, D6, F6), `audit.py` (skóre, křivka, ráčna) |
| Čtení jazyků | `scripts/scan.py` (JS), `pylang.py` (Python), `cslang.py` (C#), `deps.py` (importy a závislosti) |
| Proč je to takhle, kalibrace, předchůdci | `references/proc.md` |
| Mapa souborů | `docs/MAP.md` (generuje `std.py map`) |
| Schválený plán | `docs/PLAN_1.4_pravdivost.md` (1.4 hotová, K4 a K5 čekají na 1.5) |
| Deník tohoto repa | `.std/journal.jsonl`, výtah `.std/digest.md` |
| Deníky ostatních projektů | `denik/journal/<projekt>.jsonl`, výtah `denik/global.md` |

## Pravidla

- Změna kontroly → `python3 scripts/selftest.py` a `node scripts/test_shell.cjs`; obojí musí projít. Nový falešný poplach = nový případ v samotestu.
- Změna meze nebo nový standard → zvednout `version` v `standards.json`, záznam do `CHANGELOG.md` a `references/proc.md`, kalibrace aspoň na dvou reálných repech.
- Lekci do `denik/lessons.md` zapisovat až po ověření v datech (`.std/out/last.json`, deníky), s rozsahem a důkazem.
- Moduly do 600 řádků; jen standardní knihovna Pythonu; šablony JS bez závislostí a bez `innerHTML`.
- Repo dodržuje vlastní standardy na etapě S2: před commitem `python3 scripts/std.py check . --ratchet`.
- Commity jako `Kristína (Claude) <noreply@anthropic.com>`.

## Souběžné sešny (od 2026-12-05)

| Kdo | Smí měnit ve STANDARDS |
|---|---|
| **hlavní sešna STANDARDS** (ladění skillu) | vše: `scripts/`, `standards.json`, `SKILL.md`, `references/`, `templates/`, verze |
| **projektová sešna** (Screenshoter, FireLab, …) | jen `denik/journal/<projekt>.jsonl`, `denik/lessons.md` (ověřené lekce), `denik/global.md` (generovaný), `denik/podnety/<projekt>.md` |

- Projektová sešna nástroj nemění, i když najde chybu: falešný poplach obejde v projektu výjimkou (`std waive`) a zapíše podnět.
- `denik/.gitattributes`: deníky, lekce a podněty se slučují spojením řádků. `denik/global.md` se při konfliktu nespojuje,
  ale vygeneruje znovu (`std.py digest --global denik/journal --out denik/global.md`).
- Před pushem `git pull --rebase`; push jen do `main` (repo je interní, nic se nezveřejňuje).

## Na konci

`python3 scripts/std.py session end "shrnutí" --repo .`, případně `std.py accept .`, commit, push.
