"""Kontroly pro typ desktop (okenní aplikace v Pythonu + Qt nebo C# WinForms/WPF).

Nahrazují kontroly C1, C3, D1, D3, E1–E4 z webu, které v takovém repu nic neviděly, a přidávají D6 (práce uživatele
se neztratí) a F6 (start do rozpočtu). Zadání Ondřeje 2026-12-24: náběh do 1 s, nic omylem nepřepsat ani nesmazat.
"""
import ast
import os
import re

import pylang

from chk_code import attest_values, res, stripped
from chk_lang import product
from scan import CS_EXT, PY_EXT

# scénář → co se stane, když chybí (podrobně references/bezpeci-dat.md)
SAFETY = {
    'vicestrankovy': 'vícestránkový nebo vrstvený soubor se neuloží jako jediná strana',
    'existujici_cil': 'uložení, přejmenování a přesun nepřepíše existující soubor bez dotazu',
    'zmena_zvenci': 'soubor, který mezitím změnil jiný program, se tiše nepřepíše',
    'selhani_zapisu': 'plný disk nebo zamčený cíl: originál zůstane celý a hotová práce se neztratí',
    'pad_programu': 'rozdělaná práce se po pádu nabídne',
    'neulozena_prace': 'zavření, jiný soubor i nové zpracování se zeptá na neuloženou práci',
    'stejny_soubor': 'zdroj a cíl je tentýž soubor (jiná cesta, jiná velikost písmen)',
    'udaje_souboru': 'údaje, které program neukazuje (EXIF, přílohy, odkazy), uložení přežijí nebo program varuje',
}


def _files(repo):
    """Kód aplikace: bez testů, nástrojů a sestavení."""
    return [f for f in product(repo, PY_EXT | CS_EXT)
            if not repo.is_tool(f) and repo.parts(f)[0] != 'packaging' and not re.fullmatch(r'(build|setup)\w*\.py', f)]


def _grep(repo, pattern, flags=0):
    rx = re.compile(pattern, flags)
    return [f for f in _files(repo) if rx.search(stripped(repo, f, True))]


STORAGE = r'\bQSettings\s*\(|\bConfigParser\s*\(|\bRegistry\.\w+\s*\.|\bIsolatedStorage'
SCHEMA_FILE = re.compile(r'(?i)(^|/)(settings|config|nastaveni|options|prefs)\w*\.(py|cs)$')


def C1(repo, ctx):
    """Nastavení na jednom místě: soubor nastavení se schématem nebo tabulkou výchozích hodnot; ostatní čtou přes něj."""
    declared = ctx['std'].get('settings_schema')
    owner = [f for f in _files(repo) if SCHEMA_FILE.search(f) and re.search(r'\b(SCHEMA|Schema|DEFAULTS|Defaults)\b', repo.text(f))]
    owner = [declared] if declared and repo.exists(declared) else owner
    direct = [f for f in _grep(repo, STORAGE) if f not in owner]
    if not owner and not direct and not _grep(repo, r'[\w-]+\.ini\b|(?:settings|config|nastaveni)\w*\.json'):
        return res({}, na='aplikace nic neukládá')
    return res({'storage_files': len(direct), 'no_schema': 0 if owner else 1},
               [f'schéma: {owner[0] if owner else "nenalezeno"}', f'úložiště mimo něj: {", ".join(direct[:5]) or "nikde"}'])


def _guarded(fn):
    """Uzly funkce, které leží v těle try."""
    return {id(n) for t in ast.walk(fn) if isinstance(t, ast.Try) for b in t.body for n in ast.walk(b)}


def C3(repo, ctx):
    """Poškozený soubor s nastavením nebo daty nesmí shodit start: json.load mimo try je past."""
    bad, seen = [], 0
    for f in _files(repo):
        if not f.endswith('.py'):
            continue
        safe = set().union(*[_guarded(fn) for fn in pylang.nodes(repo, f, *pylang.FUNCS)] or [set()])
        for c in pylang.nodes(repo, f, ast.Call):
            if ast.unparse(c.func) in ('json.load', 'json.loads', 'tomllib.load', 'tomllib.loads'):
                seen += 1
                if id(c) not in safe:
                    bad.append(f'{f}:{c.lineno}')
    if not seen:
        return res({}, na='čtení uložených dat kontrola nevidí (umí json a toml v Pythonu)')
    return res({'unguarded_storage': len(bad)}, bad[:6])


PAIRS = [('vlákna', r'\bQThread\s*\(', r'\.(?:wait|quit)\s*\('),
         ('časovače', r'\b(?:QTimer|new Timer)\s*\(', r'\.(?:stop|Stop|Dispose)\s*\(|setSingleShot'),
         ('dočasné složky', r'\bmkdtemp\s*\(', r'\brmtree\s*\('),
         ('otevřená PDF', r'\b(?:fitz|pymupdf)\.open\s*\(|\bPdfDocument\s*\(', r'\.close\s*\('),
         ('procesy', r'\bPopen\s*\(|\bProcess\.Start\s*\(', r'\.(?:wait|communicate|terminate|kill|WaitForExit|Dispose)\s*\(|\busing\s*\('),
         ('grafika GDI+', r'\bnew (?:Bitmap|Pen|SolidBrush)\s*\(|\bGraphics\.FromImage\s*\(', r'\.Dispose\s*\(|\busing\s*\(')]


def D1(repo, ctx):
    files = _files(repo)
    count = {k: [sum(len(re.findall(rx, stripped(repo, f))) for f in files) for rx in (make, free)] for k, make, free in PAIRS}
    bad = [f'{k}: {made}× vytvořeno, 0× uvolněno' for k, (made, freed) in count.items() if made and not freed]
    return res({'unreleased_kinds': len(bad)}, bad)


def D3(repo, ctx):
    ok = _grep(repo, r'\bdef\s+closeEvent\b|aboutToQuit|\bOnFormClosing\b|\bFormClosing\s*\+=|\bOnClosing\b')
    return res({'has_quit': 1 if ok else 0}, [f'konec v: {ok[0]}'] if ok else ['okno nemá obsluhu zavření (closeEvent, OnFormClosing)'])


def D6(repo, ctx):
    """Každý scénář ztráty dat má v repu existující zkoušku, nebo zapsaný důvod, proč se programu netýká."""
    claims = ctx['std'].get('data_safety') or {}
    done, det = 0, []
    for key, what in SAFETY.items():
        c = str(claims.get(key, '')).strip()
        if re.match(r'(?i)net[ýy]k[áa] se\s*:\s*\S{3}', c):
            done += 1
            continue
        path, _, name = c.partition('::')
        if not c:
            det.append(f'{key}: bez zkoušky ({what})')
        elif not repo.exists(path):
            det.append(f'{key}: soubor {path} neexistuje')
        elif name and not re.search(r'\b' + re.escape(name.split('::')[-1]) + r'\b', repo.text(path)):
            det.append(f'{key}: v {path} není zkouška {name}')
        elif not name:
            det.append(f'{key}: uveď i jméno zkoušky (soubor::jméno)')
        else:
            done += 1
    return res({'data_safety_pct': round(100 * done / len(SAFETY))}, [f'{done} z {len(SAFETY)} scénářů'] + det)


def E1(repo, ctx):
    feats = {
        'nastavení': r'Nastavení|Možnosti|Předvolby|[\'"]&?(?:Settings|Options|Preferences)',
        'o aplikaci': r'O aplikaci|O programu|[\'"]&?About',
        'nápověda nebo přehled kláves': r'Nápověda|[Kk]lávesové zkratky|Přehled kláves|[\'"]&?(?:Help|Shortcuts)',
        'konec': r'[\'"&](?:Konec|Ukončit|Zavřít program|Exit|Quit)\b',
        'okno si pamatuje místo': r'restoreGeometry|saveGeometry|RestoreBounds|RememberWindow|WindowState\s*=.*Settings',
    }
    found = [k for k, rx in feats.items() if _grep(repo, rx)]
    missing = [k for k in feats if k not in found]
    return res({'panel_features': len(found)}, [f'má: {", ".join(found) or "nic"}', f'chybí: {", ".join(missing) or "nic"}'])


REGISTRY = re.compile(r'(?i)(^|/)(keys|keymap|shortcuts|commands|actions|klavesy|zkratky)\.(py|cs)$')


def E2(repo, ctx):
    """Klávesy v jednom registru; Ctrl+Alt je na české klávesnici AltGr (píše znaky), proto se nemá používat."""
    users = _grep(repo, r'\bQShortcut\s*\(|\.setShortcuts?\s*\(|\bShortcutKeys\s*=')
    scatter = [f for f in users if not REGISTRY.search(f)]
    altgr = _grep(repo, r'Ctrl\+Alt\+\w|Keys\.Control\s*\|\s*Keys\.Alt\s*\|\s*Keys\.\w')
    return res({'key_scatter_files': len(scatter), 'reserved_keys': len(altgr)},
               [f'klávesy mimo registr: {", ".join(scatter[:5]) or "nikde"}'] + [f'Ctrl+Alt (AltGr) v: {f}' for f in altgr[:3]])


def E3(repo, ctx):
    ok = _grep(repo, r'--(?:selftest|debug|diag|dev|verbose)\b')
    return res({'has_dev_mode': 1 if ok else 0}, [f'přepínač v: {ok[0]}'] if ok else ['chybí přepínač --selftest nebo --debug'])


def E4(repo, ctx):
    persist = _grep(repo, r'QSettings\s*\(|[\w-]+\.ini\b|(?:settings|config|nastaveni)\w*\.json|Settings\.Save\s*\(')
    reset = _grep(repo, r'(?i)(?:obnovit|vrátit|zpět na)\s+(?:\w+\s+)?výchozí|výchozí\s+(?:nastavení|hodnoty|klávesy)|restore\s*defaults')
    return res({'persist_reset': (1 if persist else 0) + (1 if reset else 0)},
               [f'ukládání: {persist[0] if persist else "ne"}', f'obnovení výchozích: {reset[0] if reset else "ne"}'])


def F6(repo, ctx):
    vals, note = attest_values(ctx, 'F6', ['start_ms'])
    if vals:
        return res(vals, [note])
    budgets = ctx['project'].get('budgets') or {}
    declared = [k for k in budgets if re.match(r'(?i)start', k)]
    tool = [f for f in repo.files if re.search(r'(?i)start[_-]?(budget|probe|time)|startup', os.path.basename(f))
            or repo.ext(f) in ('.yml', '.py') and re.search(r'startup-probe|start_budget|start\.txt', repo.text(f))]
    if declared or tool:
        return res({'start_ms': None}, [f'rozpočet: {", ".join(declared) or "není"}, měření: {tool[0] if tool else "není"}',
                                        'výsledek nezapsaný: std attest F6 440 --key start_ms --note "CI Windows, teplý start"'], cap=0.5)
    return res({'start_ms': None}, ['start nikdo neměří a nemá rozpočet'])


CHECKS = {k: v for k, v in globals().items() if re.fullmatch(r'[A-K]\d', k)}
