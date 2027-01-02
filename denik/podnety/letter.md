# Podněty z projektu Letter

Textový editor pro Windows: okno PySide6 nad jádrem LibreOffice (UNO, samostatný proces), sestavení v GitHub Actions bez PyInstalleru.

- 2027-01-02 · **K1 falešný poplach u programů uvnitř LibreOffice.** Hlásí `uno`, `unohelper` a `com.sun.star` jako nevyřešené importy (12 míst) a shodí bránu S2. Ty moduly přináší Python uvnitř LibreOffice, na PyPI nejsou (balík `uno` tam je cizí a nesouvisí). Návrh: přidat `uno`, `unohelper`, `com` do `HOST_MODULES` ve `scripts/deps.py:234`. V projektu obejito výjimkou do 2027-07-01.
- 2027-01-02 · **nápad ke kontrole C1 (nastavení) pro programy, které předávají volby cizímu programu.** Letter zapisuje 43 voleb do profilu LibreOffice. Ve Windows jich poslední část neplatila, protože čtení souboru skončilo u jedné položky a zbytek jádro tiše přeskočilo; v Linuxu platily všechny. Kontrola schématu to nevidí. Návrh do `references/konfigurace.md`: volby zapsané do cizího programu po startu přečíst zpátky a porovnat (`src/letter/selftest.py`, krok `profile`).
