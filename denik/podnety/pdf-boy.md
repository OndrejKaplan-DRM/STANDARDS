# Podněty z projektu PDF-boy

Desktopová aplikace pro Windows v Pythonu (Qt + PyMuPDF), sestavovaná PyInstallerem. První projekt mimo JS.

- 2026-12-07 · **chybí typ projektu „desktopová aplikace“ a kontroly pro Python.** S typem `tool` se z 50 standardů počítá 24; celé kategorie E (panel, klávesy) a F (výkon) jsou „netýká se“, přestože aplikace okno, klávesy i rozpočty má (schéma nastavení v `config.py`, registr příkazů v `ui/menus.py`, měření startu v CI). Verdikt „S2 splněna, průměr 1,00“ proto u PDF-boy říká méně než u webové hry. Návrh: typ `desktop` s kontrolami C1 (schéma nastavení v Pythonu), E2 (registr zkratek), F2 (atestace startu a první strany).
- 2026-12-07 · **A1 bere složku `build/` jako výstup.** V Pythonu je `build/` běžné místo pro sestavovací skripty; hlásilo to „4 verzované soubory ve výstupu“. Obešla jsem přejmenováním na `packaging/`. Návrh: výstupem je `build/` jen tehdy, když je v `.gitignore`.
- 2026-12-07 · **G2 radí „npm run build (esbuild)“ i u projektu bez package.json.** Text nápravy by měl jmenovat i `build.py` / `Makefile`, které kontrola sama uznává.
- 2026-12-07 · **I5 hledá otisky jen v repu.** U aplikace vydávané přes Releases jsou otisky ve vydání (poznámka k vydání, `SHA256SUMS` ve výsledcích CI), ne ve stromu. Návrh: uznat deklaraci `std.integrity: "release"`.
- 2026-12-07 · **B1 počítá i soubory Pythonu (dobře), ale B2/B4 (délka funkcí, složitost) ne** – pro Python by stačil modul `ast` ze standardní knihovny.
- 2026-12-07 · **nápad: větev `ci-results`** (výsledky sestavení a snímky z cizího systému čitelné přes git) se osvědčila u PicsVieweru i PDF-boy; stálo by za to ji popsat ve skillu jako vzor pro všechny desktopové projekty.
