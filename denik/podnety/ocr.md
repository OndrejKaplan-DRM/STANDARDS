# Podněty z OCR-boy (repo OndrejKaplan-DRM/OCR)

## 2026-12-09 · ocr · G3 · nápad
- Co audit řekl: `std check --ratchet` hlásil regresi G3 (chyby bez testu 2 ze 7), protože jsem zapsala `std log bug` bez `--ref`.
- Co je v kódu: `.std/journal.jsonl` OCR-boy, záznamy `k: bug` z 2026-12-08; opraveno doplněním pole `ref` na existující testy.
- Návrh: do SKILL.md §5 věta „`std log bug` bez `--ref` shodí G3 v ráčně; odkaz na test dávej hned, dodatečně jde doplnit pole `ref`
  v řádku deníku“. Případně by `std log bug` bez `--ref` mohl vypsat varování.
- Stav: otevřený (návrh úpravy uloženého skillu poslán Ondřejovi kartou 2026-12-09)

## 2026-12-09 · ocr · — · nápad
- Co se stalo: souběžná sešna PDF-boy zapsala lekci o barevnosti místo sytosti HSV do `denik/lessons.md` ve 23:07, OCR-boy ji
  hodinu znovu hledala, protože lekce četla jen na začátku sešny.
- Návrh: do SKILL.md (Když jsi projektová sešna) „před laděním `git pull` ve STANDARDS a znovu `denik/lessons.md`“.
- Stav: otevřený (návrh úpravy uloženého skillu poslán Ondřejovi kartou 2026-12-09)

## 2026-12-09 · ocr · — · nápad
- Co se stalo: regrese v měření (tichá čísla 19 → 24); tři kola hádání příčiny z čísel nic nenašla, porovnání výstupů starého a
  nového kódu řádek po řádku (`git worktree add /tmp/old HEAD`, symlink na modely, stejný skript s jiným `sys.path`) našlo příčinu
  napoprvé. Měření pouštěné přes `nohup … &` v sandboxu umřelo po 35 ze 40 stran.
- Návrh: do SKILL.md §8 Pasti dvě položky (A/B přes worktree; dlouhá měření v popředí s dlouhým timeoutem).
- Stav: otevřený (návrh úpravy uloženého skillu poslán Ondřejovi kartou 2026-12-09)
