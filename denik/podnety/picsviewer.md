# Podněty z projektu PicsViewer (Python 3.12 + PySide6, desktop pro Windows)

První proutek na desktopové aplikaci v Pythonu (ne JS/Three.js). 2026-12-07, sešna 1.

## Falešné poplachy (heuristiky hledají jen vzory z JS)

- **D3 Platné ukončení** – desktop Qt má řízený konec v `closeEvent` (uloží nastavení, zastaví vlákna, zavře zdroje).
  Návrh: v Pythonu hledat `def closeEvent`, `aboutToQuit`, `atexit.register`, `.shutdown(`, `.stop()` ve třídě okna.
- **E3 Vývojářský režim** – diagnostika desktopu je přepínač příkazové řádky (`--selftest`, `--debug`) a log.
  Návrh: v Pythonu hledat `argparse` s `--debug|--dev|--selftest|--diag`.
- **H2 O aplikaci při buildu** – `tools/build.py` volá `subprocess.check_output(['git', 'rev-parse', ...])` (seznam,
  ne řetězec) a zapisuje `BUILD.json` do balíku; regex `git\s+rev-parse` to nenajde. Návrh: `['"]git['"],\s*['"]rev-parse`
  a `BUILD\.json` ve zdrojácích.
- **I5 Integrita distribuce** – `.sha256` vzniká při buildu a jde do GitHub Release, v repu není. Návrh: uznat skript,
  který `.sha256`/`SHA256SUMS` zapisuje (grep `sha256` + `write` v build skriptu).
- **I2** – GPL v credits u binární závislosti (x265 v pillow-heif), zdroj MIT. Návrh: rozlišit „kód projektu“ a
  „binární balík“ (pole `distribution_license` v project.json?).

## Chybějící kontroly (z reálných chyb)

- **Vyloučení modulů v PyInstalleru** tiše vypnulo funkci (DICOM: `pydicom/__init__` importuje `pydicom.examples`).
  Kandidát na antipattern: „vylučovat moduly z balíku bez testu importů v hotovém exe“. Náprava: samotest exe
  importuje všechny volitelné moduly (`OPTIONAL_MODULES`).
- **`set -e` v GitHub Actions** (bash `-eo pipefail`) ukončí krok testů při první chybě, výsledky se nenahrají.
  Kandidát do G1/G2: CI krok s testy musí mít `set +e` a zapsat návratový kód, publikaci výsledků `if: always()`.
- **`assert` v samotestu sestaveného programu**: PyInstaller s `optimize=1` (jako `python -O`) vyhodí celé příkazy
  `assert` i s voláním uvnitř (`assert print_to_pdf(...)` se vůbec nezavolá). Samotest exe pak hlásí nesmysly nebo
  tiše nic neověřuje. Kandidát na antipattern: kontroly v produkčním/samotestovacím kódu přes `assert`; náprava:
  vlastní `need(cond, msg)` a build bez `-O`.

## Co se osvědčilo (kandidáti do lekcí po potvrzení ve 2. projektu)

- Samotest hotového programu přepínačem (`--selftest out.json`) + větev `ci-results` s JSON a snímky obrazovky:
  z Linuxu bez Windows šlo ověřit hotové exe ve skutečném okně Windows (3 nalezené chyby, které testy ze zdrojáků neviděly).
- Test cyklu okna (D2) v Qt: `deleteLater()` se při `processEvents()` neprovede – nutné
  `sendPostedEvents(None, QEvent.DeferredDelete)`, jinak test hlásí falešný únik (335 % místo 0,9 % RSS).

## Drobnosti nástroje

- `std map` u Pythonu nebere účel z docstringu modulu (`"""…"""` na 1. řádku) – v MAP.md je u všech `.py` „—“.
- Atestace D2 v desktopu: RSS celého procesu za 10 cyklů okna (0,94 %) + test haldy Pythonu v KB na cyklus; procento
  z haldy Pythonu je zavádějící (malý základ ~150 KB), lepší je sklon v KB/cyklus.

## 2026-12-11 (sešna 3, verze 1.2.0)

- `denik/lessons.md` má 67 řádků při deklarovaném maximu 40; projektová sešna ho jen doplnila o jednu lekci, sloučení
  podobných lekcí (PyInstaller ×2, CI Windows ×2, deník) patří hlavní sešně.
- Nápad na kontrolu (kategorie E, aplikace s registrem kláves): hledat v kódu okna zkratky zadané mimo registr
  (`setShortcut(` / `QKeySequence(` mimo modul registru) a hlásit je jako neevidované – viz nová lekce o Ctrl+1…9.

