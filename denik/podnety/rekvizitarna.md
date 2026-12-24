# Podněty: Rekvizitárna

## 2026-12-24 · rekvizitarna · J2 · nápad
- Co audit řekl: J2 0,00 (0/3 neúspěchů s podmínkou), rada „env se doplní sám“.
- Co je v kódu: projekt typu tool nemá `package.json`, `journal.current_env` tedy vrátí prázdné `env` a neúspěchy s vyplněným
  `revisit` se nepočítají. Pomohlo doplnit verze nástrojů do `project.json` → `env` (Sculta, Blender, Python, three).
- Návrh: u J2 při prázdném `env` radit `project.json` → `env`, a `std log exp --res fail` bez `env` varovat hned při zápisu.
