# Changelog

Formát podle Keep a Changelog, verze podle SemVer. Verze skillu = `version` v `standards.json`.

## [1.0.0] – 2026-12-05

### Přidáno
- Katalog 50 standardů v 10 kategoriích, etapy S0–S3, křivky, brány, měkké a tvrdé meze.
- `scripts/std.py`: check, accept (ráčna), init, list, map, stats, log, session, digest, waive, attest.
- HTML report na jednu stránku a krátký textový výstup.
- `templates/std-core.js` a `std-shell.js`: nastavení se schématem a migrací, registr kláves s kolizemi, disposer, smyčka s ořezem dt, detekce profilu, kontrola při startu, ovládací panel, test cyklu.
- Deník s výtahy L1–L3 a podmíněnými neúspěchy (`revisit`).
- Reference: deník, 42 antipatternů, konfigurace, životní cyklus, licence, škálování, zdůvodnění.
- Samotesty: 35 kontrol nástroje, 18 kontrol panelu v Chromiu.
- Kalibrace na repech xEngine, SlunecniSoustava2026 a FireClaudeOpus5.5.
