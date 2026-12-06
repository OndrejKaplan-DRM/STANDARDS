"""Kontroly kategorií A–D: struktura repa, kód, konfigurace, životní cyklus.

Každá kontrola vrací dict: values {metrika: číslo nebo None}, detail [texty],
na (důvod, proč se netýká), cap (strop plnění pro poloautomatické kontroly).
"""
import collections
import hashlib
import os
import re

from scan import CODE_EXT, FN_START, JS_EXT, function_lengths, js_strip


def res(values, detail=None, na=None, cap=None):
    return {'values': values, 'detail': detail or [], 'na': na, 'cap': cap}


def _top(items, n=5):
    return [f'{a}: {b}' for a, b in items[:n]]


_STRIP_CACHE = {}


def stripped(repo, f):
    key = (repo.root, f)
    if key not in _STRIP_CACHE:
        _STRIP_CACHE[key] = js_strip(repo.text(f)) if repo.ext(f) in JS_EXT else repo.text(f)
    return _STRIP_CACHE[key]


# ---------------------------------------------------------------- A: struktura
def A1(repo, ctx):
    declared = ctx['std'].get('dist_committed')
    tracked = repo.tracked()
    dist = [f for f in tracked if repo.in_dist(f)]
    det = []
    n_dist = 0 if declared else len(dist)
    if dist:
        det.append(f'{len(dist)} verzovaných souborů ve výstupu' +
                   (f' (deklarováno: {declared})' if declared else ''))
    code_root = [f for f in repo.source_files() if '/' not in f and repo.ext(f) in JS_EXT]
    has_src = any(repo.exists(d) for d in ctx['std'].get('src_dirs', ['src', 'lib', 'app']))
    no_src = 1 if (not has_src and len(code_root) > 3) else 0
    if no_src:
        det.append(f'{len(code_root)} souborů kódu v kořeni a žádná složka src/')
    return res({'dist_tracked': n_dist, 'no_src': no_src}, det)


COPY_SUFFIX = re.compile(r'(?:^|[_\-. ])(old|bak|backup|copy|kopie|zaloha|záloha|final|finalni|tmp|temp|'
                         r'nove|novy|puvodni|původní|orig)\d*$|\(\d\)$|[ _-]v\d+[_-]?(final|fix|old)$', re.I)
COPY_DIR = re.compile(r'^(old|backup|backups|bak|kopie|zaloha|záloha|archiv\w*|archive|tmp|temp|_old)$', re.I)
DATE_RE = re.compile(r'20\d\d[-_.]?[01]\d[-_.]?[0-3]\d')
COPY_EXT = {'.bak', '.orig', '.old', '.tmp'}


def A2(repo, ctx):
    hits = []
    for f in repo.files:
        p = repo.parts(f)
        if p[0] in ('docs', 'doc', '.std') or repo.in_dist(f) or repo.is_vendor(f):
            continue
        stem, ext = os.path.splitext(p[-1])
        bad_dir = any(COPY_DIR.match(d) or DATE_RE.search(d) or COPY_SUFFIX.search(d) for d in p[:-1])
        bad_file = not repo.is_asset(f) and (ext.lower() in COPY_EXT or COPY_SUFFIX.search(stem) or DATE_RE.search(stem))
        if bad_dir or bad_file:
            hits.append(f)
    by_hash = collections.defaultdict(list)
    for f in repo.source_files():
        t = repo.text(f)
        if len(t) > 1000:
            by_hash[hashlib.sha1(t.encode('utf-8', 'replace')).hexdigest()].append(f)
    dups = [v for v in by_hash.values() if len(v) > 1]
    det = [f'kopie/datum: {h}' for h in hits[:6]] + [f'duplikát: {" = ".join(v[:3])}' for v in dups[:4]]
    return res({'copies': len(hits) + sum(len(v) - 1 for v in dups)}, det)


def A3(repo, ctx):
    tracked = repo.tracked()
    if not tracked:
        return res({'max_file_mb': None, 'tree_mb': None}, na='prázdné repo')
    big = sorted(((repo.sizes.get(f, 0), f) for f in tracked), reverse=True)
    mb = lambda b: round(b / 1048576, 1)
    det = [f'{f}: {mb(s)} MB' for s, f in big[:3]]
    return res({'max_file_mb': mb(big[0][0]), 'tree_mb': mb(sum(s for s, _ in big))}, det)


PORTABLE_RE = re.compile(r'^[A-Za-z0-9._-]+$')   # přenosná sada znaků POSIX


def A4(repo, ctx):
    files = [f for f in repo.files if not repo.in_dist(f) and not repo.is_vendor(f)]   # i nové, ještě nepřidané soubory
    if not files:
        return res({}, na='žádné soubory')
    code = [f for f in files if repo.ext(f) in CODE_EXT]
    data = [f for f in files if repo.ext(f) not in CODE_EXT and repo.ext(f) not in ('.md', '')]
    dep = lambda fs: max((len(repo.parts(f)) - 1 for f in fs), default=0)
    deepest = lambda fs: max(fs, key=lambda f: len(repo.parts(f)), default=None)
    per_dir = collections.Counter(os.path.dirname(f) for f in files)
    asset_share = collections.Counter(os.path.dirname(f) for f in files if repo.is_asset(f))
    code_w, asset_w = [], []
    for d, n in per_dir.items():
        (asset_w if asset_share[d] >= 0.6 * n else code_w).append((n, d or '.'))
    code_w.sort(reverse=True)
    asset_w.sort(reverse=True)
    # kořen = co je v repu vidět: verzované a neignorované položky bez teček (node_modules, .std, .gitignore se nepočítají)
    root = sorted({repo.parts(f)[0] for f in repo.files if not repo.parts(f)[0].startswith('.')})
    bad_names = [f for f in repo.files if not repo.is_vendor(f) and not all(PORTABLE_RE.match(x) for x in repo.parts(f))]
    det = [f'nejhlubší kód: {deepest(code)}' if code else 'kód: žádný',
           f'nejhlubší data: {deepest(data)}' if data else 'data: žádná']
    det += [f'nejširší složka: {d} ({n})' for n, d in code_w[:1]]
    if len(root) > 15:
        det.append('kořen: ' + ', '.join(root[:20]))
    det += [f'nepřenosné jméno: {f}' for f in bad_names[:3]]
    return res({'depth_code': dep(code), 'depth_data': dep(data),
                'dir_width': code_w[0][0] if code_w else 0,
                'asset_dir_width': asset_w[0][0] if asset_w else 0,
                'root_entries': len(root), 'files': len(files), 'nonportable_names': len(bad_names)}, det)


JUNK_RE = re.compile(r'(^|/)(node_modules/|\.DS_Store$|Thumbs\.db$|desktop\.ini$|__pycache__/|'
                     r'.*\.log$|.*\.swp$|\.env$|\.env\.local$|npm-debug)', re.I)
ABS_PATH_RE = re.compile(r'(?:[A-Za-z]:\\\\?Users\\\\?|/home/(?!claude\b)[a-z][\w-]*/|/Users/[A-Za-z][\w-]*/'
                         r'|/mnt/' + r'user-data/)')   # složeno z částí, aby kontrola nenašla sama sebe


def A5(repo, ctx):
    det, n = [], 0
    if repo.is_git and not repo.exists('.gitignore'):
        det.append('chybí .gitignore'); n += 1
    junk = [f for f in repo.tracked() if JUNK_RE.search(f)]
    if junk:
        det.append(f'smetí ve verzi: {", ".join(junk[:4])}'); n += 1
    abs_hits = [f for f in repo.source_files() if ABS_PATH_RE.search(repo.text(f))]
    if abs_hits:
        det.append(f'absolutní cesty: {", ".join(abs_hits[:4])}'); n += 1
    pkg = repo.read_json('package.json')
    if pkg and (pkg.get('dependencies') or pkg.get('devDependencies')):
        if not any(repo.exists(x) for x in ('package-lock.json', 'pnpm-lock.yaml', 'yarn.lock', 'bun.lockb')):
            det.append('package.json bez lockfile'); n += 1
    longest = max(repo.files, key=len, default='')
    if len(longest) > 120:
        det.append(f'nejdelší cesta {len(longest)} znaků: {longest}')
    return res({'junk': n, 'max_path_len': len(longest)}, det)


# ---------------------------------------------------------------- B: kód
def B1(repo, ctx):
    rows = sorted(((repo.text(f).count('\n') + 1, f) for f in repo.source_files()), reverse=True)
    if not rows:
        return res({}, na='žádný zdrojový kód')
    over = [r for r in rows if r[0] > 600]
    return res({'max_lines': rows[0][0], 'files_over_soft': len(over)},
               [f'{f}: {n} ř.' for n, f in rows[:5]])


def B2(repo, ctx):
    allf, wrappers, wrap_at = [], 0, set()
    for f in repo.source_files(JS_EXT):
        st = stripped(repo, f)
        total = st.count('\n') + 1
        fns = function_lengths(st)
        for lines, line_no, a, b in fns:
            inner = sum(1 for _, _, a2, _ in fns if a < a2 < b)
            if total >= 150 and lines >= 0.5 * total and inner >= 3:   # obal modulu createX(){…}; hlídá ho B1
                wrappers += 1
                wrap_at.update({(f, line_no - 1), (f, line_no), (f, line_no + 1)})
                continue
            allf.append((lines, f'{f}:{line_no}'))
    es = ctx.get('eslint')
    complex_n = None
    src = 'odhad z textu'
    if es and es['ok']:
        sm = __import__('eslint_bridge').summary(es, set(repo.source_files(JS_EXT)))
        def is_wrap(n, w):
            f, _, ln = w.rpartition(':')
            if (f, int(ln)) in wrap_at:
                return True
            st = stripped(repo, f)       # obal s víceřádkovým podpisem, který odhad z textu nenašel
            code = sum(1 for x in st.split('\n') if x.strip())
            starts = [st.count('\n', 0, m.start()) + 1 for m in FN_START.finditer(st)]
            inner = sum(1 for x in starts if int(ln) < x <= int(ln) + n * 1.5)
            return code >= 120 and n >= 0.5 * code and inner >= 3
        allf = [(n, w) for n, w in sm['fn_len'] if not is_wrap(n, w)]
        wrappers += len(sm['fn_len']) - len(allf)
        kloc = max(0.1, sum(repo.text(f).count('\n') for f in repo.source_files(JS_EXT)) / 1000)
        complex_n = round(len(sm['complex']) / kloc, 2)
        src = 'ESLint (strom, bez prázdných řádků a komentářů)'
    if not allf and complex_n is None:
        return res({}, na='žádné JS funkce')
    allf.sort(reverse=True)
    det = [f'zdroj: {src}'] + [f'{w}: {n} ř.' for n, w in allf[:5]] + ([f'obalů modulu vynecháno: {wrappers}'] if wrappers else [])
    if es and es['ok']:
        det += [f'složitost {c}: {w}' for c, w in sm['complex'][:3]]
    return res({'max_fn_lines': allf[0][0] if allf else 0, 'fns_over_soft': sum(1 for a in allf if a[0] > 80),
                'complex_per_kloc': complex_n}, det)


MAP_FILES = ['CLAUDE.md', 'AGENTS.md', 'SKILL.md', 'docs/MAP.md', 'ARCHITECTURE.md', 'docs/ARCHITECTURE.md',
             'README.md']


def B3(repo, ctx):
    docs = [f for f in repo.files if f in MAP_FILES or re.search(r'(?i)(architekt|architect|map)\w*\.md$', f)]
    src = [f for f in repo.source_files() if not repo.is_test(f)]
    if not src:
        return res({}, na='žádný zdrojový kód')
    text = '\n'.join(repo.text(d) for d in docs)
    covered = 0
    for f in src:
        name = os.path.basename(f)
        dirs = ['/'.join(repo.parts(f)[:i]) + '/' for i in range(1, len(repo.parts(f)))]
        if name in text or f in text or any(d in text for d in dirs[1:]) or \
                (len(dirs) == 1 and dirs[0] in text):
            covered += 1
    pct = round(100 * covered / len(src))
    det = [f'mapa: {", ".join(docs) or "žádná"}', f'pokryto {covered}/{len(src)} souborů']
    return res({'map_coverage': pct}, det)


IMPORT_RE = re.compile(r'''(?:import|export)\s[^;'"]*?from\s*['"](\.{1,2}/[^'"]+)['"]|'''
                       r'''import\s*\(\s*['"](\.{1,2}/[^'"]+)['"]|import\s*['"](\.{1,2}/[^'"]+)['"]''')


def B4(repo, ctx):
    files = set(repo.source_files(JS_EXT))
    graph = {}
    for f in files:
        deps = []
        for m in IMPORT_RE.finditer(repo.text(f)):
            rel = next(g for g in m.groups() if g)
            base = os.path.normpath(os.path.join(os.path.dirname(f), rel)).replace(os.sep, '/')
            for cand in (base, base + '.js', base + '.mjs', base + '.ts', base + '/index.js'):
                if cand in files:
                    deps.append(cand); break
        graph[f] = deps
    if not graph:
        return res({}, na='žádné moduly')
    # Tarjan SCC (iterativně)
    index, low, on, st, sccs, counter = {}, {}, set(), [], [], [0]
    for v0 in graph:
        if v0 in index:
            continue
        work = [(v0, 0)]
        while work:
            v, i = work.pop()
            if i == 0:
                index[v] = low[v] = counter[0]; counter[0] += 1; st.append(v); on.add(v)
            recurse = False
            for j in range(i, len(graph[v])):
                w = graph[v][j]
                if w not in index:
                    work.append((v, j + 1)); work.append((w, 0)); recurse = True; break
                if w in on:
                    low[v] = min(low[v], index[w])
            if recurse:
                continue
            if work:
                low[work[-1][0]] = min(low[work[-1][0]], low[v])
            if low[v] == index[v]:
                comp = []
                while True:
                    w = st.pop(); on.discard(w); comp.append(w)
                    if w == v:
                        break
                if len(comp) > 1:
                    sccs.append(comp)
    n = sum(len(c) for c in sccs)
    return res({'cycle_modules': n}, ['cyklus: ' + ' ↔ '.join(sorted(c)[:4]) for c in sccs[:4]])


CODEISH = re.compile(r'[;{}]\s*$|^\s*(const|let|var|if|for|while|return|function|import|export|'
                     r'this\.|await)\b|^\s*[\w.$\[\]]+\s*[+\-*/]?=\s*[^=]|^\s*[\w.$]+\([^)]*\);?\s*$')


def B5(repo, ctx):
    blocks, where = 0, []
    for f in repo.source_files(JS_EXT):
        run = code = 0
        lines = repo.text(f).split('\n') + ['']
        for i, line in enumerate(lines):
            s = line.strip()
            if s.startswith('//'):
                run += 1
                code += 1 if CODEISH.search(s[2:]) else 0
                continue
            first = i - run + 1
            block = '\n'.join(lines[i - run:i])
            prose = any(len(x.strip('/ ').split()) >= 4 and not CODEISH.search(x.strip('/ ')) for x in lines[i - run:i])
            header = re.search(r'(?i)example|usage|použití|např\.|ukázka|e\.g\.', block) or (first <= 5 and prose)
            if run >= 6 and code >= 0.6 * run and not header:   # hlavička s ukázkou použití je dokumentace
                blocks += 1
                where.append(f'{f}:{first} ({run} ř.)')
            run = code = 0
    unused = None
    es = ctx.get('eslint')
    if es and es['ok']:
        unused = __import__('eslint_bridge').summary(es, set(repo.source_files(JS_EXT)))['unused']
        where.append(f'ESLint: nepoužitých proměnných a importů {unused}')
    return res({'commented_blocks': blocks, 'unused_symbols': unused}, where[:6])


# ---------------------------------------------------------------- C: konfigurace
STORAGE_RE = r'\b(localStorage|sessionStorage)\b'


def C1(repo, ctx):
    files = repo.runtime_js()
    st = repo.grep_files(STORAGE_RE, files)
    schema_path = ctx['std'].get('settings_schema')
    has_schema = bool(schema_path and repo.exists(schema_path)) or bool(
        [f for f in repo.files if re.search(r'(?i)settings[._-]?schema|nastaveni[._-]?schema', f)]) or bool(
        repo.grep_files(r'createSettings\s*\(|SETTINGS_SCHEMA|settingsSchema|SCHEMA\s*=\s*\{', files))
    if not st and not has_schema:
        return res({}, na='aplikace nic neukládá')
    return res({'storage_files': len(st), 'no_schema': 0 if has_schema else 1},
               [f'úložiště v: {", ".join(st[:6])}', 'schéma: ' + ('ano' if has_schema else 'nenalezeno')])


NUM_RE = re.compile(r'(?<![\w.$])(\d+\.\d+|\d+)(?![\w.])')
COMMON = {128, 256, 512, 768, 1000, 1024, 1080, 1920, 2048, 4096, 8192, 65535, 65536, 0.001, 0.125, 0.375, 0.625, 0.875, 255, 360, 180, 120,
          100, 1e-3, 0.016, 16.67, 33.33, 1440, 3600, 86400, 60000}
PI_RE = re.compile(r'(?<![\w.])(3\.14\d*|6\.28\d*|1\.570\d*|0\.0174\d*|57\.29\d*)(?![\d])')
CONST_DEF = re.compile(r'^\s*(export\s+)?(const|let|var)\s+[A-Za-z_$][\w$]*\s*=\s*-?[\d.]+\s*[;,]?\s*$')


def _sig(x):
    """Počet platných číslic: 9.81 → 3, 0.016 → 2, 6371 → 4, 1000 → 1."""
    d = x.replace('.', '').lstrip('0')
    if '.' not in x:
        d = d.rstrip('0')
    return len(d)


def C2(repo, ctx):
    """Opakované „význačné“ konstanty (3+ platné číslice) ve 2+ souborech = stejná fyzikální či herní konstanta."""
    where = collections.defaultdict(set)
    pi = []
    for f in repo.runtime_js():
        if repo.ext(f) not in JS_EXT:
            continue
        for ln, line in enumerate(stripped(repo, f).split('\n'), 1):
            if PI_RE.search(line):
                pi.append(f'{f}:{ln}')
            if CONST_DEF.search(line):
                continue
            nums = NUM_RE.findall(line)
            if len(nums) >= 4:       # řádek dat/tabulky
                continue
            for x in nums:
                v = float(x)
                if _sig(x) >= 3 and v not in COMMON and not PI_RE.fullmatch(x):
                    where[v].add(f)
    shared = sorted(((len(fs), v) for v, fs in where.items() if len(fs) >= 2), reverse=True)
    det = [f'{v:g} v {n} souborech' for n, v in shared[:6]] + [f'π ručně: {p}' for p in pi[:3]]
    return res({'shared_literals': len(shared), 'pi_literals': len(pi)}, det)


def C3(repo, ctx):
    bad = []
    for f in repo.runtime_js():
        s = stripped(repo, f)
        if not re.search(STORAGE_RE, s):
            continue
        stack = []
        for m in re.finditer(r'\btry\s*\{|\{|\}|' + STORAGE_RE, s):
            tok = m.group(0)
            if tok.startswith('try'):
                stack.append('try')
            elif tok == '{':
                stack.append('x')
            elif tok == '}':
                if stack:
                    stack.pop()
            elif 'try' not in stack:
                bad.append(f'{f}:{s.count(chr(10), 0, m.start()) + 1}')
    if not repo.grep_files(STORAGE_RE, repo.runtime_js()):
        return res({}, na='aplikace nic neukládá')
    return res({'unguarded_storage': len(bad)}, bad[:6])


GLOBAL_RE = re.compile(r'\b(?:window|globalThis|self)\.([A-Za-z_$][\w$]*)\s*=(?!=)')
GLOBAL_OK = {'location', 'name', 'status', 'onerror', 'onload', 'onresize', 'onbeforeunload'}


def C4(repo, ctx):
    names = collections.Counter()
    for f in repo.runtime_js():
        for m in GLOBAL_RE.finditer(stripped(repo, f)):
            if m.group(1) not in GLOBAL_OK and not m.group(1).startswith('on'):
                names[m.group(1)] += 1
    return res({'globals': len(names)}, [', '.join(n for n, _ in names.most_common(10))] if names else [])


def _secret_res():
    parts = [r'gh' + r'p_[A-Za-z0-9]{36}', r'github' + r'_pat_[A-Za-z0-9_]{40,}',
             r'sk-' + r'ant-[A-Za-z0-9_\-]{20,}', r'\bsk-' + r'[A-Za-z0-9]{32,}',
             r'AKI' + r'A[0-9A-Z]{16}', r'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?' + r'PRIVATE KEY-----',
             r'xox' + r'[baprs]-[A-Za-z0-9-]{10,}', r'AIz' + r'a[0-9A-Za-z_\-]{35}']
    return re.compile('|'.join(parts))


SECRET_RE = _secret_res()


def C5(repo, ctx):
    hits = []
    for f in repo.files:
        if repo.is_vendor(f) or repo.sizes.get(f, 0) > 2_000_000:
            continue
        t = repo.text(f)
        if t and SECRET_RE.search(t):
            hits.append(f)
    return res({'secrets': len(hits)}, [f'tajemství v: {h}' for h in hits[:5]])


# ---------------------------------------------------------------- D: životní cyklus
PAIRS = [
    ('posluchače událostí', r'addEventListener\s*\(', r'removeEventListener\s*\(|AbortController|signal\s*:'),
    ('intervaly', r'\bsetInterval\s*\(', r'\bclearInterval\s*\('),
    ('GPU prostředky Three.js', r'new\s+(?:THREE\.)?\w*(?:Geometry|Material|Texture|RenderTarget)\s*\(', r'\.dispose\s*\('),
    ('object URL', r'createObjectURL\s*\(', r'revokeObjectURL\s*\('),
    ('AudioContext', r'new\s+(?:window\.)?(?:webkit)?AudioContext\s*\(', r'\.close\s*\(\s*\)'),
    ('workery', r'new\s+Worker\s*\(', r'\.terminate\s*\('),
]


def D1(repo, ctx):
    files = repo.runtime_js()
    if not files:
        return res({}, na='žádný běhový kód')
    bad = []
    for name, mk, rel in PAIRS:
        c = sum(len(re.findall(mk, stripped(repo, f))) for f in files)
        r = sum(len(re.findall(rel, stripped(repo, f))) for f in files)
        if c and not r:
            bad.append(f'{name}: {c}× vytvořeno, 0× uvolněno')
    return res({'unreleased_kinds': len(bad)}, bad)


def attest_values(ctx, sid, keys):
    """Atestace jako {metrika: hodnota}: číslo patří první metrice, slovník (std attest --key) se čte po klíčích."""
    a = ctx['attest'].get(sid)
    if not a:
        return None, None
    v = a['value']
    vals = {k: v.get(k) for k in keys} if isinstance(v, dict) else {keys[0]: v, **{k: None for k in keys[1:]}}
    return vals, f'atestace {a["date"]}: {a.get("note", "")}'


def D2(repo, ctx):
    vals, note = attest_values(ctx, 'D2', ['cycle_growth_pct'])
    if vals:
        return res(vals, [note])
    tests = [f for f in repo.files if repo.is_test(f) and (re.search(r'(?i)leak|cycle|cyklus|uklid|úklid', f)
             or re.search(r'cycleTest|renderer\.info\.memory', repo.text(f)))]
    if tests:
        return res({'cycle_growth_pct': None}, [f'test existuje ({tests[0]}), výsledek nezapsán'], cap=0.5)
    return res({'cycle_growth_pct': None}, ['test cyklu nenalezen'])


def D3(repo, ctx):
    files = repo.runtime_js()
    ok = repo.grep_files(r'mountShell|\b(quit|ukoncit|ukončit|shutdown|teardown|disposeAll)\s*\(|'
                         r'forceContextLoss', files)
    det = [f'konec v: {ok[0]}'] if ok else ['řízený konec nenalezen']
    wc = repo.grep_files(r'window\.close\s*\(', files)
    if wc:
        det.append(f'spoléhá na window.close(): {wc[0]}')
    return res({'has_quit': 1 if ok else 0}, det, cap=0.5 if (ok and wc) else None)


WEBGL_RE = r'WebGLRenderer|getContext\s*\(\s*[\'"](?:webgl2?|experimental-webgl)'


def D4(repo, ctx):
    files = repo.runtime_js()
    if not repo.grep_files(WEBGL_RE, files):
        return res({}, na='nepoužívá WebGL')
    ok = repo.grep_files(r'webglcontextlost', files)
    return res({'ctx_lost_missing': 0 if ok else 1}, [f'obsluha v: {ok[0]}'] if ok else [])


def D5(repo, ctx):
    """Ořez dt a ztlumení zvuku ve skryté kartě. requestAnimationFrame prohlížeč ve skryté kartě zastaví sám, zvuk ne."""
    files = repo.runtime_js()
    if not repo.grep_files(r'requestAnimationFrame|setAnimationLoop', files):
        return res({}, na='nemá smyčku snímků')
    det, miss = [], 0
    if not repo.grep_files(r'Math\.min\s*\(\s*[\w.]*dt|Math\.min\s*\([^)]*,\s*[\w.]*dt\b|\bdt\w*\s*=\s*Math\.min\s*\(|'
                           r'clamp\w*\([^)]*\bdt\b|MAX_?DT|maxDt|maxDelta|max_?frame|max_?(sub)?steps|makeLoop', files, re.I):
        miss += 1; det.append('chybí ořez dt')
    # jen trvalý zvuk (hudba, smyčka, ambient); jednorázové pípnutí na stisk uživatele ve skryté kartě nehraje (podnět Screenshoter)
    lasting = repo.grep_files(r'\.loop\s*=\s*true|\bloop\s*:\s*true|<audio[^>]*\bloop\b|\b(music|hudb\w*|ambient\w*|soundtrack)\b', files, re.I)
    if lasting and repo.grep_files(r'AudioContext|new Audio\s*\(|<audio|Howl', files) and \
            not repo.grep_files(r'visibilitychange|makeLoop', files):
        miss += 1; det.append('trvalý zvuk (hudba nebo smyčka) hraje i ve skryté kartě (chybí posluchač visibilitychange)')
    return res({'loop_hygiene_missing': miss}, det)


CHECKS = {k: v for k, v in globals().items() if re.fullmatch(r'[A-D]\d', k)}
