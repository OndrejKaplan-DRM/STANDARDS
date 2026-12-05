# Licence, původ a šíření (standardy H1–H5, I1–I5)

Nejsem právnička; tohle je praktický přehled pro rozhodnutí, ne právní rada. U komerčního vydání si sporné body ověř.

## Zásada: vývoj se nebrzdí, vydání ano

Licence se **zapisují** od první etapy (je to levné a dodatečně to dohledáš draze nebo vůbec), ale **kontrolují** se až v etapách S2 a S3. Skica může použít cokoli; před sdílením se z manifestu hned pozná, co je potřeba vyměnit.

## Licence, které potkáš

| Licence | Smíš upravit | Komerčně | Povinnost | Pozor |
|---|---|---|---|---|
| CC0 | ano | ano | žádná | uvádět autora je slušnost |
| CC BY 4.0 | ano | ano | uvést autora, licenci, odkaz, změny | v aplikaci (O aplikaci), ne jen v repu |
| CC BY-SA | ano | ano | jako BY + odvozené dílo pod BY-SA | „nakazí“ upravený asset |
| CC BY-NC | ano | **ne** | uvést autora | komerční vydání = vyměnit |
| CC BY-ND | **ne** | ano | uvést autora | nesmíš ani zmenšit texturu |
| MIT, BSD, Apache-2.0 | ano | ano | ponechat text licence (Apache i NOTICE) | bundle musí nést licenční hlavičky |
| GPL, AGPL | ano | ano | celé odvozené dílo pod GPL, zdroj k dispozici | u dat (katalog hvězd) je výklad sporný: ověř |
| SIL OFL (písma) | ano | ano | písmo neprodávat samostatně | přejmenovat při úpravě |

Výstupy ze služeb AI: u Anthropicu podle spotřebitelských podmínek (účinné od 8. 10. 2025) Anthropic převádí na uživatele svá případná práva k výstupům, pokud dodržuje podmínky. Hudba a obrázky z jiných služeb mají vlastní podmínky podle tarifu (Suno: viz skill doom-suno). Do `credits.json` zapiš službu, tarif a datum ověření.

## Co bylo v původním návrhu promíchané

„Kontrola použitých formátů a přípon podle politiky Anthropicu“: formáty souborů s licencí nesouvisí. Omezení na formáty má hosting (artefakt, GitHub Pages, velikost souboru), ne autorské právo. Patří do F4 (rozpočet výstupu), ne do I.

## Manifest projektu a O aplikaci (H1, H2, H4)

- `project.json`: jméno, verze, etapa, autor, licence, repo, oficiální URL, šíření (`private`, `free`, `commercial`), AI (nástroje, modely, tokeny). Co je v `package.json`, se nekopíruje.
- `std.py stats` → `.std/stats.json`: commity, první a poslední commit, sešny a minuty z deníku, počet testů. U mělkého klonu se commity nevyplní (historie neúplná). **Tokeny a přesný čas modelu se nezjišťují, píše se „neznámé“; nic se neodhaduje.**
- Build vloží `stats.json` a `credits.json` do aplikace (esbuild `define` nebo import JSON); panel O aplikaci je zobrazí.

## Bezpečnost klientské aplikace (realistická verze tvého bodu 6)

| Tvůj požadavek | Co jde a co ne |
|---|---|
| Ochrana dat | aplikace nic neodesílá; ukládá jen do prohlížeče; to napiš do O aplikaci. Když začne odesílat, nastupuje GDPR (informace, souhlas, minimalizace). |
| Sdílení dat | export a import nastavení a uložené hry jako soubor JSON s verzí formátu |
| Kontrola proti cizím úpravám (malware, phishing) | **v klientovi nejde**: kdo upraví soubor, smaže i kontrolu. Dělá se u distribuce: oficiální URL, SHA-256 v `dist/BUILD.json` (`std.py stats --release`), podepsané commity, žádné skripty z CDN bez `integrity` (I3, I5). |
| Autodetekce úprav cizími autory | v gitu: chráněná větev, kontrola autorů commitů, revize PR. V aplikaci ne. |
| Autovalidace stavu | kontrola při startu (G4) a test cyklu (D2) |

Bezpečné vzory v kódu (I4): žádné `eval`, `new Function`, `document.write`; `textContent` místo `innerHTML` u cizích dat; `postMessage` vždy s kontrolou `origin`. `innerHTML` s vlastními daty je malé riziko, proto má v auditu nízkou váhu.
