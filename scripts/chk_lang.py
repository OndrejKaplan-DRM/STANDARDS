"""Kontroly kategorie B: délky souborů a funkcí, mapa repa, cykly importů, mrtvý kód. JS, Python a C#.

JS se měří odhadem z textu (přesně s --eslint), Python ze syntaktického stromu, C# lexerem.
"""
import os
import re

import cslang
import pylang
from chk_code import res, stripped
from scan import CS_EXT, FN_START, JS_EXT, PY_EXT, function_lengths

LANG_EXT = JS_EXT | PY_EXT | CS_EXT
LONG_LINE = 160


def modules(repo, ctx):
    """Moduly Pythonu v repu; sestaví se jednou za audit."""
    if '_modules' not in ctx:
        ctx['_modules'] = pylang.Modules(repo)
        pylang.taken_names(repo, ctx['_modules'])
    return ctx['_modules']


def product(repo, exts):
    """Ručně psaný kód bez testů."""
    return [f for f in repo.source_files(exts) if not repo.is_test(f)]


# ---------------------------------------------------------------- B1 délka souboru
def B1(repo, ctx):
    rows = sorted(((repo.text(f).count('\n') + 1, f) for f in repo.source_files()), reverse=True)
    if not rows:
        return res({}, na='žádný zdrojový kód')
    over = [r for r in rows if r[0] > 600]
    total, wide = 0, []
    for f in repo.source_files(LANG_EXT):
        lines = repo.text(f).split('\n')
        total += len(lines)
        n = sum(1 for x in lines if len(x) > LONG_LINE)
        if n:
            wide.append((n, f))
    wide.sort(reverse=True)
    pct = round(100 * sum(n for n, _ in wide) / total, 1) if total else None
    return res({'max_lines': rows[0][0], 'files_over_soft': len(over), 'long_lines_pct': pct},
               [f'{f}: {n} ř.' for n, f in rows[:4]] + [f'{f}: {n} řádků nad {LONG_LINE} znaků' for n, f in wide[:3]])


# ---------------------------------------------------------------- B2 délka a složitost funkcí
def _js_functions(repo, ctx):
    """[(délka, místo)] funkcí JS, složitosti [(složitost, místo)] nebo None bez ESLintu, počet vynechaných obalů modulu."""
    files = product(repo, JS_EXT)
    allf, wrappers, wrap_at = [], 0, set()
    for f in files:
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
    if not (es and es['ok']):
        return allf, None, wrappers
    sm = __import__('eslint_bridge').summary(es, set(files))
    exact = [(n, w) for n, w in sm['fn_len'] if not _is_wrapper(repo, n, w, wrap_at)]
    return exact, sm['complex'], wrappers + len(sm['fn_len']) - len(exact)


def _is_wrapper(repo, n, where, wrap_at):
    """Obal modulu s víceřádkovým podpisem, který odhad z textu nenašel."""
    f, _, ln = where.rpartition(':')
    if (f, int(ln)) in wrap_at:
        return True
    st = stripped(repo, f)
    code = sum(1 for x in st.split('\n') if x.strip())
    starts = [st.count('\n', 0, m.start()) + 1 for m in FN_START.finditer(st)]
    inner = sum(1 for x in starts if int(ln) < x <= int(ln) + n * 1.5)
    return code >= 120 and n >= 0.5 * code and inner >= 3


def B2(repo, ctx):
    """Testy se nepočítají: scénář zkoušky smí být dlouhý, délku souboru hlídá B1."""
    lengths, wrappers, sources = [], 0, []
    hard, measured = [], []                                       # funkce se složitostí nad 20 a soubory, kde se měřila
    if product(repo, JS_EXT):
        js, cx, wrappers = _js_functions(repo, ctx)
        lengths += js
        sources.append('JS ' + ('ESLint' if cx is not None else 'odhad z textu'))
        if cx is not None:
            hard += cx
            measured += product(repo, JS_EXT)
    for exts, lang, name in ((PY_EXT, pylang, 'Python strom'), (CS_EXT, cslang, 'C# lexer')):
        files = product(repo, exts)
        for f in files:
            for fn in lang.functions(repo, f):
                lengths.append((fn.lines, f'{f}:{fn.line} {fn.name}'))
                if fn.complexity > 20:
                    hard.append((fn.complexity, f'{f}:{fn.line} {fn.name}'))
        if files:
            sources.append(name)
            measured += files
    if not lengths:
        return res({}, na='žádné funkce')
    lengths.sort(reverse=True)
    hard.sort(reverse=True)
    kloc = sum(repo.text(f).count('\n') for f in measured) / 1000
    det = [f'zdroj: {", ".join(sources)}'] + [f'{w}: {n} ř.' for n, w in lengths[:5]] + [f'složitost {c}: {w}' for c, w in hard[:4]]
    if wrappers:
        det.append(f'obalů modulu vynecháno: {wrappers}')
    return res({'max_fn_lines': lengths[0][0], 'fns_over_soft': sum(1 for n, _ in lengths if n > 80),
                'complex_per_kloc': round(len(hard) / max(1.0, kloc), 2) if measured else None}, det)


# ---------------------------------------------------------------- B3 mapa repa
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


# ---------------------------------------------------------------- B4 cykly importů
IMPORT_RE = re.compile(r'''(?:import|export)\s[^;'"]*?from\s*['"](\.{1,2}/[^'"]+)['"]|'''
                       r'''import\s*\(\s*['"](\.{1,2}/[^'"]+)['"]|import\s*['"](\.{1,2}/[^'"]+)['"]''')


def _js_graph(repo):
    files = set(repo.source_files(JS_EXT))
    graph = {}
    for f in files:
        deps = []
        for m in IMPORT_RE.finditer(repo.text(f)):
            rel = next(g for g in m.groups() if g)
            base = os.path.normpath(os.path.join(os.path.dirname(f), rel)).replace(os.sep, '/')
            for cand in (base, base + '.js', base + '.mjs', base + '.ts', base + '/index.js'):
                if cand in files:
                    deps.append(cand)
                    break
        graph[f] = deps
    return graph


def cycles(graph):
    """Silně souvislé složky se dvěma a více moduly (Tarjan, bez rekurze)."""
    index, low, on, st, sccs = {}, {}, set(), [], []
    for v0 in graph:
        work = [] if v0 in index else [(v0, 0)]
        while work:
            v, i = work.pop()
            if i == 0:
                index[v] = low[v] = len(index)
                st.append(v)
                on.add(v)
            step = _next_edge(graph.get(v, ()), i, index, on, low, v)
            if step:
                work += [(v, step[0]), (step[1], 0)]
                continue
            if work:
                low[work[-1][0]] = min(low[work[-1][0]], low[v])
            if low[v] == index[v]:
                comp = st[st.index(v):]
                del st[st.index(v):]
                on.difference_update(comp)
                if len(comp) > 1:
                    sccs.append(comp)
    return sccs


def _next_edge(targets, i, index, on, low, v):
    """Další nenavštívený soused jako (kde pokračovat, soused), nebo None; cestou snižuje low."""
    for j in range(i, len(targets)):
        w = targets[j]
        if w not in index:
            return j + 1, w
        if w in on:
            low[v] = min(low[v], index[w])
    return None


def B4(repo, ctx):
    graph = _js_graph(repo)
    py = repo.source_files(PY_EXT)
    if py:
        mods = modules(repo, ctx)
        graph.update({f: mods.deps(f) for f in py})
    if not graph:
        return res({}, na='žádné moduly' if not repo.source_files(CS_EXT) else 'C#: soubory jednoho sestavení se neimportují')
    found = cycles(graph)
    return res({'cycle_modules': sum(len(c) for c in found)}, ['cyklus: ' + ' ↔ '.join(sorted(c)[:4]) for c in found[:4]])


# ---------------------------------------------------------------- B5 mrtvý kód
CODE_LINE = {
    'js': re.compile(r'[;{}]\s*$|^\s*(const|let|var|if|for|while|return|function|import|export|this\.|await)\b|'
                     r'^\s*[\w.$\[\]]+\s*[+\-*/]?=\s*[^=]|^\s*[\w.$]+\([^)]*\);?\s*$'),
    'py': re.compile(r'^\s*(if|elif|for|while|with|def|class|except|try|else)\b.*:\s*$|^\s*(return|import|from|raise|del|yield)\s+\w[\w.(]*|'
                     r'^\s*[\w.\[\]\'"]+\s*[+\-*/|&]?=\s*[^=]|^\s*[\w.]+\(.*\)\s*$'),
}
CODE_LINE['cs'] = CODE_LINE['js']
MARK = {'js': '//', 'py': '#', 'cs': '//'}


def lang_of(f):
    ext = os.path.splitext(f)[1].lower()
    return 'js' if ext in JS_EXT else 'py' if ext in PY_EXT else 'cs' if ext in CS_EXT else None


def commented_blocks(text, lang):
    """[(první řádek, délka)] souvislých komentářů, které jsou z většiny kód."""
    out, run, code = [], 0, 0
    codeish, mark = CODE_LINE[lang], MARK[lang]
    lines = text.split('\n') + ['']
    bare = lambda x: x.strip().lstrip(mark[0]).strip()
    for i, line in enumerate(lines):
        if line.strip().startswith(mark):
            run += 1
            code += bool(codeish.search(bare(line)))
            continue
        if run >= 6 and code >= 0.6 * run:
            first = i - run + 1
            block = lines[i - run:i]
            prose = any(len(bare(x).split()) >= 4 and not codeish.search(bare(x)) for x in block)
            usage = re.search(r'(?i)example|usage|použití|např\.|ukázka|e\.g\.', '\n'.join(block))
            if not usage and not (first <= 5 and prose):          # hlavička s ukázkou použití je dokumentace
                out.append((first, run))
        run = code = 0
    return out


def unused_symbols(repo, ctx):
    """Nepoužité importy, místní proměnné a jména, na která nikdo neodkazuje: (počet nebo None, [text])."""
    n, det, measured = 0, [], False
    es = ctx.get('eslint')
    if es and es['ok']:
        count = __import__('eslint_bridge').summary(es, set(repo.source_files(JS_EXT)))['unused']
        det.append(f'ESLint: nepoužitých proměnných a importů {count}')
        n, measured = n + count, True
    library = ctx['std'].get('type') == 'library'                 # veřejné funkce knihovny volají jiná repa
    py = repo.source_files(PY_EXT)
    if py:
        mods = modules(repo, ctx)
        found = [f'{f}:{ln} {what}' for f in py for ln, what in pylang.unused(repo, mods, f)]
        dead = [] if library else pylang.never_called(repo, mods, product(repo, PY_EXT))
        found += [f'{f}:{ln} nikdo nevolá {name}' for f, ln, name in dead]
        det += found[:6]
        n, measured = n + len(found), True
    cs = product(repo, CS_EXT)
    if cs:
        texts = [f for f in repo.files if repo.ext(f) in ('.cs', '.csproj', '.json', '.yml', '.py', '.ps1', '.bat')]
        found = [f'{f}:{ln} nikdo nepoužívá: {what}' for f, ln, what in cslang.unused(repo, cs, texts)]
        det += found[:6]
        n, measured = n + (0 if library else len(found)), True
    return (n if measured else None), det


def B5(repo, ctx):
    where = []
    for f in repo.source_files(LANG_EXT):
        where += [f'{f}:{ln} ({n} ř.)' for ln, n in commented_blocks(repo.text(f), lang_of(f))]
    unused, det = unused_symbols(repo, ctx)
    return res({'commented_blocks': len(where), 'unused_symbols': unused}, [f'zakomentovaný kód {w}' for w in where[:4]] + det)


CHECKS = {k: v for k, v in globals().items() if re.fullmatch(r'B\d', k)}
