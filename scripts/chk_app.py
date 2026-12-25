"""Kontroly kategorií E–J: panel, výkon, testy, identita, licence, deník."""
import datetime as dt
import json
import os
import re

from chk_code import WEBGL_RE, attest_values, res, runtime, stripped
from scan import CS_EXT, PY_EXT

SHELL = r'mountShell\s*\('


def _rt(repo):
    return repo.runtime_js()


# ---------------------------------------------------------------- E: ovládání
def E1(repo, ctx):
    files = _rt(repo)
    if not files:
        return res({}, na='žádné UI')
    if repo.grep_files(SHELL, files):
        return res({'panel_features': 5}, ['std-shell (mountShell)'])
    feats = {
        'celá obrazovka': r'requestFullscreen',
        'nastavení': r'Nastavení|Možnosti|Předvolby|>\s*(Settings|Options)\s*<|[\'"](Settings|Options)[\'"]',
        'o aplikaci': r'O aplikaci|O programu|O hře|Autoři|[\'"](About|Credits)[\'"]|>\s*(About|Credits)\s*<',
        'konec': r'[\'">]\s*(Konec|Ukončit|Quit|Exit)\b',
    }
    audio = repo.grep_files(r'AudioContext|new Audio\s*\(|<audio|Howl', files)
    if audio:
        feats['hudba a efekty zvlášť'] = None
    found = []
    for name, rx in feats.items():
        if rx is None:
            m = repo.grep_files(r'(music|hudb)\w*\s*[\w.]*(vol|hlasit)|(vol|hlasit)\w*\.(music|hudb)', files, re.I)
            s = repo.grep_files(r'(sfx|efekt|effects?|zvuk)\w*\s*[\w.]*(vol|hlasit)|(vol|hlasit)\w*\.(s?fx|efekt|effect|zvuk)', files, re.I)
            if m and s:
                found.append(name)
        elif repo.grep_files(rx, files):
            found.append(name)
    val = round(5 * len(found) / len(feats))
    missing = [k for k in feats if k not in found]
    return res({'panel_features': val}, [f'má: {", ".join(found) or "nic"}', f'chybí: {", ".join(missing) or "nic"}'])


KEY_RE = r'\.(key|code)\s*===?\s*[\'"]|case\s+[\'"](Key[A-Z]|Digit\d|Arrow\w+|Escape|Space|Enter|F\d+)[\'"]'
REGISTRY_RE = re.compile(r'(?i)(keymap|keys|bindings|keybind\w*|ovladani|klavesy|zkratky|shortcuts|controls|input)\.(m?js|ts)$')


def E2(repo, ctx):
    # registr sám (std-core.js, vlastní keymap modul) obsahuje tabulku rezervovaných kláves: nepočítá se
    files = [f for f in _rt(repo) if not re.search(r'export\s+function\s+createKeymap|function\s+mountShell', repo.text(f))]
    users = repo.grep_files(KEY_RE, files)
    uses_registry = repo.grep_files(r'createKeymap\s*\(', files)
    if not users and not uses_registry and not repo.grep_files(r'keydown|keyup', files):
        return res({}, na='nečte klávesnici')
    reg = [f for f in users if REGISTRY_RE.search(f)] or repo.grep_files(r'createKeymap\s*\(', files)
    reg += [f for f in _rt(repo) if f not in files]
    scatter = [f for f in users if f not in reg]
    reserved = repo.count(r'[\'"](F5|F11|F12)[\'"]', files)
    reserved += repo.count(r'ctrlKey[^;\n]{0,60}[\'"](KeyW|KeyT|KeyN|KeyQ|Tab|w|t|n|q)[\'"]', files)
    if repo.grep_files(r'requestPointerLock', files) and repo.grep_files(r'[\'"]Escape[\'"]', files) \
            and not repo.grep_files(r'pointerlockchange', files):
        reserved += 1
    det = [f'registr: {", ".join(reg[:2]) or "není"}', f'klávesy mimo registr: {", ".join(scatter[:6])}']
    return res({'key_scatter_files': len(scatter), 'reserved_keys': reserved}, det)


def E3(repo, ctx):
    files = _rt(repo)
    ok = repo.grep_files(r'[?&#](dev|debug|diag)\b|\.(dev|debug|diag)\s*===?|(get|has|includes)\(\s*[\'"](dev|debug|diag)[\'"]\s*\)|'
                         r'devMode|isDev|__std\.dev|' + SHELL, files)
    det = [f'dev režim v: {ok[0]}'] if ok else []
    if repo.grep_files(r'(?i)(dev|debug)\w*\s*(===?|==)\s*[\'"][^\'"]{6,}[\'"]\s*&&|password|heslo', files):
        det.append('pozor: dev režim za heslem v klientu není zabezpečení')
    return res({'has_dev_mode': 1 if ok else 0}, det)


def E4(repo, ctx):
    files = _rt(repo)
    if repo.grep_files(SHELL + r'|createSettings\s*\(', files):
        return res({'persist_reset': 2}, ['createSettings'])
    persist = repo.grep_files(r'(localStorage|indexedDB)[\s\S]{0,300}(settings|nastaven|prefs|config|options)', files, re.I)
    reset = repo.grep_files(r'(?i)reset\w*(settings|defaults)|(settings|nastaveni|prefs|config)\w*\.reset\w*\s*\(|restoreDefaults|'
                            r'obnovit výchozí|výchozí nastavení', files)
    if not persist and not reset and not repo.grep_files(r'Nastavení|Settings', files):
        return res({}, na='nemá nastavení')
    return res({'persist_reset': (1 if persist else 0) + (1 if reset else 0)},
               [f'ukládání: {"ano" if persist else "ne"}', f'obnovení: {"ano" if reset else "ne"}'])


def E5(repo, ctx):
    css = [f for f in repo.source_files() if repo.ext(f) in ('.css', '.html', '.htm', '.js', '.mjs')
           and not repo.is_test(f) and not repo.is_tool(f)]
    n, det = 0, []
    for f in css:
        t = repo.text(f)
        if re.search(r'outline\s*:\s*(none|0)\b', t) and ':focus-visible' not in t:
            n += 1; det.append(f'{f}: outline:none bez :focus-visible')
        small = [x for x in re.findall(r'font-size\s*:\s*(\d+(?:\.\d+)?)px', t) if float(x) < 11]
        if small:
            n += 1; det.append(f'{f}: písmo {min(small, key=float)} px')
        n += len(re.findall(r'tabindex\s*=\s*[\'"]?[1-9]', t))
    return res({'a11y_issues': n}, det[:5])


# ---------------------------------------------------------------- F: výkon
def F1(repo, ctx):
    files = _rt(repo)
    prof = ctx['project'].get('profiles') or {}
    declared = 1 if (isinstance(prof, (dict, list)) and len(prof) >= 2) else 0
    if not declared and [f for f in repo.files if re.search(r'(?i)rozpoc|budget|profil', f) and f.endswith('.md')]:
        declared = 1
    det_code = repo.grep_files(r'deviceMemory|hardwareConcurrency|UNMASKED_RENDERER|getGPUTier|detectProfile|'
                               r'(quality|profil\w*|tier)\s*[:=]\s*[\'"](low|high|nizk|nízk|vysok)', files, re.I)
    if not files:
        return res({}, na='žádný běhový kód')
    return res({'profiles': declared + (1 if det_code else 0)},
               [f'deklarace: {"ano" if declared else "ne"}', f'detekce: {det_code[0] if det_code else "ne"}'])


def _attest_or_presence(repo, ctx, sid, keys, presence_rx):
    vals, note = attest_values(ctx, sid, keys)
    if vals:
        return res(vals, [note])
    if not repo.grep_files(WEBGL_RE + r'|requestAnimationFrame', _rt(repo)):
        return res({}, na='není to vykreslovací aplikace')
    pool = _rt(repo) if sid == 'F2' else [f for f in repo.source_files() if not f.startswith('.std/')]
    pres = repo.grep_files(presence_rx, pool, re.I)
    if pres:
        return res({k: None for k in keys}, [f'nástroj existuje ({pres[0]}), měření nezapsáno'], cap=0.5)
    return res({k: None for k in keys}, ['bez měření'])


def F2(repo, ctx):
    return _attest_or_presence(repo, ctx, 'F2', ['frame_p95_ms_low'],
                               r'[?&]bench\b|xbench|frameTime|p95|percentil')


def F3(repo, ctx):
    return _attest_or_presence(repo, ctx, 'F3', ['draw_calls_low', 'tris_low_k'],
                               r'renderer\.info\.render|drawCalls|budget|rozpoč')


def F4(repo, ctx):
    dist = [f for f in repo.files if repo.in_dist(f)]
    if not dist:
        for d in ('dist', 'build', 'out'):
            p = os.path.join(repo.root, d)
            if os.path.isdir(p):
                for base, _, fs in os.walk(p):
                    for x in fs:
                        rel = os.path.relpath(os.path.join(base, x), repo.root).replace(os.sep, '/')
                        repo.sizes[rel] = os.path.getsize(os.path.join(base, x))
                        dist.append(rel)
    if not dist:
        return res({}, na='výstup nenalezen (spusť build)')
    entry = [f for f in dist if repo.ext(f) in ('.html', '.htm', '.js', '.mjs')]
    mb = lambda b: round(b / 1048576, 1)
    biggest = max(entry, key=lambda f: repo.sizes.get(f, 0)) if entry else None
    return res({'entry_mb': mb(repo.sizes.get(biggest, 0)) if biggest else None,
                'dist_mb': mb(sum(repo.sizes.get(f, 0) for f in dist)), 'dist_files': len(dist)},
               [f'vstup: {biggest}'] if biggest else [])


def F5(repo, ctx):
    files = _rt(repo)
    if not repo.grep_files(WEBGL_RE, files):
        return res({}, na='není to vykreslovací aplikace')
    ok = repo.grep_files(r'setPixelRatio\s*\([^)]*(scale|factor|dyn|ratio\s*\*)|dynamicRes|adaptiv|autoQuality|'
                         r'resolutionScale|renderScale', files, re.I)
    return res({'adaptive': 1 if ok else 0}, [ok[0]] if ok else [])


# ---------------------------------------------------------------- G: testy
def G1(repo, ctx):
    pkg = repo.read_json('package.json') or {}
    t = (pkg.get('scripts') or {}).get('test', '')
    has_script = bool(t) and 'no test specified' not in t
    lost = [x for x in re.findall(r'[\w./-]+\.(?:m?js|cjs|ts|py)\b', t) if not repo.exists(x)]   # skript míří na soubor, který není
    declared = ctx['std'].get('test')
    tests = [f for f in repo.files if repo.is_test(f) and repo.ext(f) in ('.js', '.mjs', '.cjs', '.py', '.ts', '.cs')]
    ok = (has_script and not lost) or bool(tests) or bool(declared)
    return res({'smoke': 1 if ok else 0},
               [f'příkaz: {declared or (("npm test" if has_script else "není"))}', f'souborů testů: {len(tests)}']
               + [f'npm test míří na soubor, který není: {x}' for x in lost[:2]])


def G2(repo, ctx):
    pkg = repo.read_json('package.json') or {}
    declared = ctx['std'].get('build')
    found = next((f for f in repo.files if re.fullmatch(
        r'(?:(?:tools|scripts|packaging)/)?build[\w-]*\.(?:mjs|js|cjs|sh|py|ps1|bat|cmd)|Makefile|\w+\.(?:sln|csproj)', f)), None)
    script = 'npm run build' if (pkg.get('scripts') or {}).get('build') else declared if declared != 'none' and declared else found
    if not script and not pkg and declared == 'none':
        return res({}, na='projekt bez buildu (deklarováno)')
    readme = next((f for f in repo.files if f.lower() == 'readme.md'), None)
    doc = bool(readme and re.search(r'(?i)build|sestav', repo.text(readme)))
    return res({'build_cmd': int(bool(script)) + int(doc)}, [f'příkaz: {script or "není"}', f'README: {"ano" if doc else "ne"}'])


def G3(repo, ctx):
    bugs = [e for e in ctx['journal'] if e.get('k') == 'bug']
    if not bugs:
        return res({}, na='v deníku nejsou chyby')
    ok = sum(1 for e in bugs if e.get('test') or re.search(r'test', str(e.get('ref', '')), re.I))
    return res({'bugs_with_test_pct': round(100 * ok / len(bugs))}, [f'{ok}/{len(bugs)} chyb má test'])


def G4(repo, ctx):
    files = _rt(repo)
    if not repo.grep_files(WEBGL_RE, files):   # 2D plátno (snímek, graf) není vykreslovací aplikace (podnět Screenshoter)
        return res({}, na='není to vykreslovací aplikace')
    ok = repo.grep_files(r'checkCapabilities\s*\(|isWebGL2?Available|selfTest|selftest|bootCheck|WebGL\s*(není|nejde|not\s+(available|supported))|'
                         r'getContext\s*\(\s*[\'"]webgl2[\'"]\s*(?:,[^)]*)?\)\s*\)?\s*;?\s*(if|\?|\|\|)|!\s*\w*gl\b', files, re.I)
    return res({'boot_check': 1 if ok else 0}, [ok[0]] if ok else [])


PRINTS = r'console\.(?:log|debug)\s*\(|(?<![\w.])print\s*\(|\b(?:Console|Debug)\.WriteLine\s*\('
PRINT_OK = re.compile(r'(?i)(^|/)(\w*cli|__main__|selftest\w*|app)\.py$')   # příkazová řádka a samotest vypisují schválně


def G5(repo, ctx):
    files = [f for f in (_rt(repo) if ctx['std'].get('type') == 'tool' else runtime(repo)) if not PRINT_OK.search(f)]
    if not files:
        return res({}, na='žádný běhový kód')
    per = sorted(((len(re.findall(PRINTS, stripped(repo, f))), f) for f in files), reverse=True)
    total = sum(n for n, _ in per)
    es = ctx.get('eslint')
    if es and es['ok']:
        other = sum(n for n, f in per if repo.ext(f) in PY_EXT | CS_EXT)
        total = __import__('eslint_bridge').summary(es, set(files))['console'] + other
    return res({'console_calls': total}, [f'{f}: {n}' for n, f in per[:3] if n])


# ---------------------------------------------------------------- H: identita
def H1(repo, ctx):
    pkg = repo.read_json('package.json') or {}
    pj = ctx['project']
    have = {
        'name': pj.get('name') or pkg.get('name'),
        'version': pj.get('version') or pkg.get('version'),
        'stage': pj.get('stage'),
        'author': pj.get('author') or pkg.get('author'),
        'license': pj.get('license') or pkg.get('license') or next((f for f in repo.files if re.fullmatch(r'(?i)licen[cs]e(\.\w+)?', f)), None),
        'repo': pj.get('repo') or pkg.get('repository'),
        'ai': pj.get('ai'),
    }
    miss = [k for k, v in have.items() if not v]
    return res({'manifest_fields': 7 - len(miss)}, [f'chybí: {", ".join(miss) or "nic"}'])


def H2(repo, ctx):
    cand = [f for f in repo.source_files() if re.search(r'(?i)build', f) or not repo.is_test(f)]
    ok = repo.grep_files(r'__BUILD__|__VERSION__|BUILD_INFO|buildInfo|git\s+rev-parse|[\'"]git[\'"]\s*,\s*[\'"]rev-parse|'
                         r'GITHUB_SHA|GIT_HASH|std\.py.*stats', cand)
    return res({'build_info': 1 if ok else 0}, [ok[0]] if ok else [])


def H3(repo, ctx):
    pkg = repo.read_json('package.json') or {}
    v = ctx['project'].get('version') or pkg.get('version') or ''
    if not v and repo.exists('VERSION'):
        v = repo.text('VERSION').strip()
    semver = bool(re.fullmatch(r'\d+\.\d+\.\d+(?:[-+][\w.]+)?', str(v)))
    mapped = ctx['std'].get('changelog')   # adopce: vlastní záznam verzí (např. docs/STATE.md v xEngine)
    cl = bool(mapped and repo.exists(mapped)) or any(f.upper() in ('CHANGELOG.MD', 'CHANGELOG', 'DOCS/CHANGELOG.MD') for f in repo.files)
    return res({'version_changelog': int(semver) + int(cl)}, [f'verze: {v or "není"}', f'CHANGELOG: {(mapped or "ano") if cl else "ne"}'])


def H4(repo, ctx):
    return res({'stats_fresh': 1 if repo.exists('.std/stats.json') else 0})


def H5(repo, ctx):
    readme = next((f for f in repo.files if f.lower() == 'readme.md'), None)
    t = repo.text(readme) if readme else ''
    ai = next((f for f in repo.files if f in ('CLAUDE.md', 'AGENTS.md', '.claude/CLAUDE.md')), None)
    items = {
        'README': bool(readme),
        'spuštění': bool(re.search(r'(?i)spu[sš]t|run|start|otev[řr]', t)),
        'build/test': bool(re.search(r'(?i)build|test|sestav', t)),
        'struktura': bool(re.search(r'(?i)struktur|structure|kde co je|map|soubory|files|layout', t + (repo.text(ai) if ai else ''))),
        'soubor pro AI': bool(ai),
    }
    return res({'docs_items': sum(items.values())}, [f'chybí: {", ".join(k for k, v in items.items() if not v) or "nic"}'])


# ---------------------------------------------------------------- I: licence a bezpečnost
CREDIT_FILE_RE = re.compile(r'(?i)(^|/)(credits?|licen[cs]es?|license|copying|attribution|zdroje|autori|autoři|'
                            r'notice|pack)(\.\w+)?$')


SAMPLES = {'assets/models/barrel.glb', 'assets/textures/brick_*', 'assets/sfx/door.ogg'}     # řádky ze šablony credits.json


def _credits_json(repo, f):
    """Díla z credits.json bez ukázky ze šablony (klíč example, do verze 1.3 ukázkové řádky přímo v items)."""
    data = repo.read_json(f)
    if not isinstance(data, dict):
        return repo.text(f)
    items = data.get('items')
    if isinstance(items, list):
        data = {**data, 'items': [i for i in items if not (isinstance(i, dict) and i.get('path') in SAMPLES and not repo.exists(i['path']))]}
    return json.dumps({k: v for k, v in data.items() if k != 'example'}, ensure_ascii=False)


def _credits_text(repo):
    files = [f for f in repo.files if CREDIT_FILE_RE.search(f) and repo.ext(f) in ('.md', '.json', '.txt', '')]
    return files, '\n'.join(_credits_json(repo, f) if repo.ext(f) == '.json' else repo.text(f) for f in files)


def I1(repo, ctx):
    assets = [f for f in repo.tracked() if repo.is_asset(f) and not repo.in_dist(f) and not repo.is_vendor(f)]
    dist_assets = [f for f in repo.tracked() if repo.is_asset(f) and repo.in_dist(f)]
    assets = assets or dist_assets
    if not assets:
        return res({}, na='žádné assety')
    cfiles, text = _credits_text(repo)
    cdirs = {os.path.dirname(f) for f in cfiles}
    cov = 0
    for a in assets:
        dirs = ['/'.join(repo.parts(a)[:i]) for i in range(1, len(repo.parts(a)))]
        if os.path.basename(a) in text or a in text or any(d in cdirs or (d + '/') in text for d in dirs):
            cov += 1
    return res({'asset_credit_pct': round(100 * cov / len(assets))},
               [f'credits: {", ".join(cfiles[:4]) or "žádné"}', f'pokryto {cov}/{len(assets)}'])


def I2(repo, ctx):
    cfiles, text = _credits_text(repo)
    assets = [f for f in repo.tracked() if repo.is_asset(f)]
    if not assets and not cfiles:
        return res({}, na='žádné assety ani credits')
    det, n = [], 0
    commercial = str(ctx['project'].get('distribution', '')).lower() == 'commercial'
    if re.search(r'(?i)CC[\s-]?BY[\s-]?(SA[\s-]?)?NC|NonCommercial', text):
        det.append('asset s NC (jen nekomerčně)')
        n += 1 if commercial else 0
    if re.search(r'(?i)CC[\s-]?BY[\s-]?(NC[\s-]?)?ND|NoDerivatives', text):
        det.append('asset s ND (bez úprav)'); n += 1
    if re.search(r'\bGPL|\bAGPL', text) and not re.search(r'(?i)GPL', str(ctx['project'].get('license', ''))):
        det.append('GPL v credits a projekt GPL není: ověř, zda jde o kód (problém) nebo data'); n += 1
    if not any(re.fullmatch(r'(?i)licen[cs]e(\.\w+)?', f) for f in repo.files):
        declared = ctx['project'].get('license') or (repo.read_json('package.json') or {}).get('license')
        if declared:
            det.append(f'licence {declared} je jen v manifestu: přidej soubor LICENSE s plným textem'); n += 0.5
        else:
            det.append('projekt nemá licenci'); n += 1
    shown = r'O aplikaci|O programu|About|credits|Autoři|[Pp]ůvod dat|[Zz]droje dat|CC[ -]BY|©|' + SHELL
    if re.search(r'(?i)CC[\s-]?BY(?![\s-]?NC)', text) and not repo.grep_files(shown, runtime(repo)):
        det.append('CC BY bez uvedení autorů v aplikaci'); n += 1
    return res({'license_problems': n}, det)


def I3(repo, ctx):
    n, det = 0, []
    pkg = repo.read_json('package.json')
    if pkg and (pkg.get('dependencies') or pkg.get('devDependencies')) and not any(
            repo.exists(x) for x in ('package-lock.json', 'pnpm-lock.yaml', 'yarn.lock')):
        n += 1; det.append('chybí lockfile')
    html = [f for f in repo.files if repo.ext(f) in ('.html', '.htm') and not repo.is_vendor(f)]
    for f in html:
        for tag in re.findall(r'<script[^>]+src\s*=\s*["\']https?://[^>]*>', repo.text(f)):
            if 'integrity=' not in tag:
                n += 1; det.append(f'{f}: CDN bez integrity')
    url_imp = repo.grep_files(r'import\s[^;]*from\s*[\'"]https?://|import\s*\(\s*[\'"]https?://', repo.source_files())
    n += len(url_imp)
    det += [f'import z URL: {f}' for f in url_imp[:3]]
    return res({'dep_problems': n}, det[:6])


def I4(repo, ctx):
    files = _rt(repo)
    hard = repo.count(r'\beval\s*\(|new\s+Function\s*\(|document\.write\s*\(', files)
    es = ctx.get('eslint')
    if es and es['ok']:   # ESLint pozná i setTimeout('kód') a nemýlí se v komentářích
        hard = __import__('eslint_bridge').summary(es, set(files))['evals'] + repo.count(r'document\.write\s*\(', files)
    code = [f for f in runtime(repo) if f.endswith('.py')]
    hard += sum(len(re.findall(r'(?<![\w.])(?:eval|exec)\s*\(|\bshell\s*=\s*True|\bpickle\.loads?\s*\(|\bos\.system\s*\(',
                               stripped(repo, f))) for f in code)
    inner = sum(len(re.findall(r'\.(?:innerHTML|outerHTML)\s*\+?=\s*`[^`]*\$\{|\.(?:innerHTML|outerHTML)\s*\+?=\s*[a-zA-Z_$]',
                               repo.text(f))) for f in files)
    msg = 0
    for f in repo.grep_files(r'addEventListener\s*\(\s*[\'"]message[\'"]', files):
        if '.origin' not in repo.text(f):
            msg += 1
    score = round(hard + msg + 0.1 * inner, 1)
    return res({'unsafe_score': score}, [f'eval, exec, shell=True, write: {hard}', f'innerHTML s daty: {inner}',
                                         f'message bez origin: {msg}'])


def I5(repo, ctx):
    ok = [f for f in repo.files if re.search(r'(?i)sha256sums|\.sha256$', f) or f == 'BUILD.json' or f.endswith('/BUILD.json') and repo.in_dist(f)]
    if not ok:                                                    # součty vyrábí sestavení nebo CI, v repu nejsou
        makers = [f for f in repo.files if f.startswith('.github/workflows/') or re.search(r'(?i)(build|release|vydani)[\w-]*\.\w+$', f)]
        ok = repo.grep_files(r'(?i)sha256sum|Get-FileHash|hashlib\.sha256|createHash\(.sha256|std\.py.*--release', makers)
    declared = ctx['std'].get('dist_integrity')
    return res({'dist_integrity': 1 if ok or declared else 0}, [declared] if declared else ok[:2])


# ---------------------------------------------------------------- J: deník
def J1(repo, ctx):
    if ctx['journal']:
        bad = ctx['journal_invalid']
        return res({'journal': 2 if not bad else 1}, [f'{len(ctx["journal"])} záznamů, neplatných {len(bad)}'] + bad[:3])
    legacy = [f for f in repo.files if re.search(r'(?i)(^|/)(decisions|denik|deník|lab[_-]?notes|journal)\w*\.md$', f)]
    return res({'journal': 1 if legacy else 0}, [f'starý deník: {legacy[0]}'] if legacy else ['deník nenalezen'])


def J2(repo, ctx):
    fails = [e for e in ctx['journal'] if e.get('r') in ('fail', 'dead')]
    if not fails:
        return res({}, na='žádné neúspěchy v deníku')
    ok = sum(1 for e in fails if e.get('env') and e.get('revisit'))
    return res({'fails_conditioned_pct': round(100 * ok / len(fails))}, [f'{ok}/{len(fails)} s podmínkou'])


def J3(repo, ctx):
    dec = sum(1 for e in ctx['journal'] if e.get('k') == 'dec')
    if any(re.search(r'(?i)(^|/)decisions\w*\.md$|(^|/)adr/', f) for f in repo.files):
        dec = max(dec, 3)
    return res({'decisions': dec})


def J4(repo, ctx):
    if not ctx['journal']:
        return res({}, na='bez deníku')
    meta = repo.read_json('.std/digest.json') or {}
    return res({'unsummarized': len(ctx['journal']) - int(meta.get('entries', 0))})


def J5(repo, ctx):
    w = ctx['waivers']
    if not w:
        return res({}, na='žádné výjimky')
    today = dt.date.today().isoformat()
    bad = [k for k, v in w.items() if not v.get('reason') or not v.get('until') or str(v['until']) < today]
    return res({'bad_waivers': len(bad)}, [f'vadná/prošlá výjimka: {k}' for k in bad])


CHECKS = {k: v for k, v in globals().items() if re.fullmatch(r'[E-J]\d', k)}
