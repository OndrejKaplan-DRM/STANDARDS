# STANDARDS — standardy softwarových projektů

[English](README.en.md) · interní experiment, zatím nezveřejňovat

Skill a nástroj, které dávají malým webovým aplikacím a hrám (Three.js, JavaScript, jednosouborové buildy, vývoj s AI) profesionální strukturu a učí se z chyb napříč projekty.

- **50 standardů** v 10 kategoriích (`standards.json`) s měkkými a tvrdými mezemi.
- **Etapy S0–S3** (skica, prototyp, produkt, vydání): přísnost roste s etapou, nápad se na začátku nebrzdí.
- **Křivka 25/50/75** pro etapu S2: aspoň 25 % standardů splněno na 100 %, 50 % aspoň na 75 %, 75 % aspoň na 50 %; k tomu brány, které nesmí padnout.
- **Ráčna**: po přijetí základny se nic nesmí zhoršit.
- **Ovládací panel** pro aplikace (`templates/std-shell.js`): nastavení, zvuk, klávesy s kontrolou kolizí, o aplikaci, celá obrazovka, dev režim, konec s úklidem a test cyklu.
- **Experimentální deník** s výtahy a podmíněnými slepými uličkami; globální deník přes projekty ve složce `denik/`.

## Rychlý start

```text
python3 scripts/std.py check ../MojeHra --stage S2     audit → text + ../MojeHra/.std/out/report.html
python3 scripts/std.py init  ../MojeHra --stage S1 --shell --docs
python3 scripts/std.py check ../MojeHra --stage S2 --eslint   přesná čísla z ESLintu (jen vestavěná pravidla, přes npx)
python3 scripts/std.py init  ../Repo --minimal                 jen project.json a .std/ (repa s vlastníky oblastí)
python3 scripts/std.py list                            katalog standardů
```

Jen standardní knihovna Pythonu 3.9+. Audit repa trvá 1–2 s a v auditovaném repu nic nespouští.

## Struktura

```text
SKILL.md            návod pro Claude (postup „mávnutí proutkem“, zásady, příkazy)
standards.json      50 standardů: metriky, meze, úrovně pro S0–S3, náprava
scripts/            std.py (CLI), kontroly, deník, report, samotesty
templates/          std-core.js, std-shell.js, demo.html, šablony project.json, README, CLAUDE.md, credits.json
references/         deník, antipatterny, konfigurace, životní cyklus, licence, škálování, proč
denik/              globální deník přes projekty: journal/<projekt>.jsonl, lessons.md, global.md
.std/               deník a základna tohoto repa (repo samo dodržuje vlastní standardy)
```

## Testy

```text
python3 scripts/selftest.py        46 kontrol: nastražené, čisté a falešně poplachové repo (část ESLint bez npx přeskočí)
node scripts/test_shell.cjs        19 kontrol panelu v headless Chromiu (Playwright)
```

## Jako skill v Claude

Složka repa je složka skillu (`SKILL.md` v kořeni). Zabalit: `zip -r sw-standardy.skill . -x '.git/*' '.std/out/*'`.

## Autor

Zadání a odborná kontrola Ondřej Kaplan; navrhla a napsala Kristína (Claude Opus 5.5, Anthropic), 2026-12-05. Licence MIT (`LICENSE`).
