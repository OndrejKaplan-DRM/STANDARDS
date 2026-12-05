# Podněty z projektu FireLab

## 2026-12-05 · proutek 1.2 (projektová sešna)
- **B5 – text opravy „Smazat“:** 4 z 13 nepoužitých symbolů v `src/` byly vazby na volání s vedlejším účinkem
  (`const pre = fx.addSource(…)`). Smazat se smí jen vazba, ne volání. Návrh: do `fix` u B5 doplnit „u volání s vedlejším
  účinkem smazat jen `const x =`“. (ověřeno: `src/scenarios/iter7.js:414–415, 530`, `index.js:232`)
- **B5 – počet:** `std check --eslint` hlásil 18 nepoužitých symbolů, ESLint 9 nad `src/**/*.js` se stejným pravidlem 13;
  po opravě std hlásí 5. Zbylých 5 je zřejmě mimo `src/` (std.src_dirs = ["src"]) – **neověřeno**, stojí za kontrolu, které
  složky most do ESLintu bere.
- **Typ hybridního projektu:** FireLab je prohlížeč (app) i knihovna pro xEngine (`src/index.js` → `dist/firelab.module.js`).
  Zvolen `app`. Nápad: `std.library_entry` (vstup knihovny) – D3, E1, panel by se hodnotily jen u aplikace, I5 a H3 u obou.
