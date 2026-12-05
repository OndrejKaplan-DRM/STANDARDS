# STANDARDS — engineering standards for small AI-assisted web apps and games

A Claude skill plus a zero-dependency command-line tool that gives small web apps and games (Three.js, JavaScript, single-file builds, built with AI) a professional structure, and learns from mistakes across projects. Internal experiment; documentation is primarily in Czech.

- **50 standards** in 10 categories (`standards.json`), each with a soft target and a hard limit; fulfilment falls linearly between them.
- **Stages S0–S3** (sketch, prototype, product, release): strictness grows with the stage, so early ideas are not slowed down.
- **Curve 25/50/75** for stage S2: at least 25 % of counted standards fully met, 50 % at ≥ 75 %, 75 % at ≥ 50 %; plus **gates** that must not fail.
- **Ratchet**: once a baseline is accepted, nothing may get worse.
- **Control panel** for apps (`templates/std-shell.js`): settings generated from a schema, audio (music and effects separately), key bindings with collision check, about, fullscreen, dev mode (`?dev=1` or `#dev`), quit with cleanup, and a start/stop leak test.
- **Experiment journal** (`.std/journal.jsonl`): append-only, derived digests, failures recorded together with the environment they failed in and a condition to revisit them; a cross-project journal lives in `denik/`.

## Quick start

```text
python3 scripts/std.py check ../MyGame --stage S2            audit → text + ../MyGame/.std/out/report.html
python3 scripts/std.py check ../MyGame --stage S2 --eslint   exact numbers from ESLint (built-in rules only, via npx)
python3 scripts/std.py init  ../MyGame --stage S1 --shell --docs
python3 scripts/std.py init  ../Repo --minimal               only project.json and .std/ (repos with area owners)
python3 scripts/std.py list                                  catalogue of standards
```

Python 3.9+ standard library only. An audit takes 1–2 s per repository (a few seconds more with `--eslint`) and never executes code from the audited repository.

## Layout

```text
SKILL.md            instructions for Claude (the "magic wand" workflow, principles, commands) — Czech
standards.json      50 standards: metrics, limits, levels per stage, remedy
scripts/            std.py (CLI), checks, ESLint bridge, journal, report, self-tests
templates/          std-core.js, std-shell.js, demo.html, templates for project.json, README, CLAUDE.md, credits.json
references/         journal, anti-patterns, configuration, lifecycle, licences, scaling, rationale — Czech
denik/              cross-project journal: journal/<project>.jsonl, lessons.md, global.md
.std/               this repository's own journal and baseline (the repo follows its own standards)
```

## Tests

```text
python3 scripts/selftest.py        46 checks on planted, clean and false-positive fixtures (ESLint part skipped without npx)
node scripts/test_shell.cjs        19 checks of the control panel in headless Chromium (Playwright)
```

## Status

Calibrated on three real repositories of the author (xEngine, SlunecniSoustava2026, FireClaudeOpus5.5) and used for two "wand" passes (FireLab: S2 reached; xEngine: S2 reached, fixes proposed to the area owners). Heuristic checks (`heur`) are estimates from source text; verify a finding in the code before fixing it.

## Licence

MIT (`LICENSE`). Concept and review: Ondřej Kaplan; design and code: Kristína (Claude Opus 5.5, Anthropic), December 2026.
