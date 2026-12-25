"""Kontroly kategorie K (pravdivost): kód dělá to, co na první pohled slibuje.

K1 importy a jména existují, K2 kopírované bloky, K3 spolknuté chyby, K6 náhoda a čas v simulaci,
K7 zástupný kód. Schváleno 2026-12-07 (docs/PLAN_1.4_pravdivost.md); K4 a K5 přijdou ve verzi 1.5.
"""
import ast
import os
import re

import deps
import pylang
from chk_code import res, stripped
from chk_lang import LANG_EXT, modules, product
from scan import CS_EXT, JS_EXT, PY_EXT, STD_LIBS


# ---------------------------------------------------------------- K1 importy a jména
def K1(repo, ctx):
    js = [f for f in repo.source_files(JS_EXT | {'.html', '.htm'}) if repo.parts(f)[-1] not in STD_LIBS]
    py = repo.source_files(PY_EXT)
    if not js and not py:
        return res({}, na='C#: neexistující jména hlídá překladač' if repo.source_files(CS_EXT) else 'žádný kód s importy')
    missing, api, notes = [], [], []
    if js:
        a, b, c = deps.js_problems(repo, js)
        missing, api, notes = missing + a, api + b, notes + c
    if py:
        a, b, c = deps.py_problems(repo, modules(repo, ctx), py)
        missing, api, notes = missing + a, api + b, notes + c
    return res({'unresolved_imports': len(missing), 'unknown_api': len(api)}, missing[:5] + api[:5] + notes[:3])


# ---------------------------------------------------------------- K2 kopírované bloky
WINDOW = 6            # nejmenší kopie: šest významných řádků pod sebou
MIN_CHARS = 150       # a aspoň 150 znaků, ať se nehlásí samé závorky a krátká volání
SKIP_LINE = re.compile(r'^(?:import\b|from\b|using\b|export\s*[*{]|#include|namespace\b|package\b|\W*$|else\b.{0,2}$|try\b.{0,2}$|'
                       r'finally\b.{0,2}$|break;?$|return;?$|pass$|[\[\]{}(),;:\s\d.\'"+\-#xXeE]*$)')


def _lines(repo, f):
    """Významné řádky souboru: [(číslo řádku, text bez komentářů a s jednou mezerou)]."""
    skip = pylang.docstring_lines(repo, f) if f.endswith('.py') else ()
    out = []
    for i, line in enumerate(stripped(repo, f, True).split('\n'), 1):
        s = ' '.join(line.split())
        if s and i not in skip and not SKIP_LINE.match(s):
            out.append((i, s))
    return out


def copied_blocks(repo, files):
    """[(délka, místo kopie, místo vzoru)]: doslova stejné bloky; kopie se počítá jednou, i když je dlouhá."""
    seen, out = {}, []
    rows = {f: _lines(repo, f) for f in files}
    for f in files:
        mine = rows[f]
        i = 0
        while i + WINDOW <= len(mine):
            key = '\n'.join(s for _, s in mine[i:i + WINDOW])
            hit = seen.get(key) if len(key) >= MIN_CHARS else None
            if not hit or (hit[0] == f and hit[1] + WINDOW > i):
                if len(key) >= MIN_CHARS:
                    seen.setdefault(key, (f, i))
                i += 1
                continue
            g, j = hit
            n = WINDOW
            while i + n < len(mine) and j + n < len(rows[g]) and mine[i + n][1] == rows[g][j + n][1] and (g != f or j + n < i):
                n += 1
            out.append((n, f'{f}:{mine[i][0]}', f'{g}:{rows[g][j][0]}'))
            i += n
    return sorted(out, reverse=True)


def K2(repo, ctx):
    files = [f for f in product(repo, LANG_EXT) if repo.parts(f)[-1] not in STD_LIBS]
    kloc = sum(len(_lines(repo, f)) for f in files) / 1000
    if kloc < 0.2:
        return res({}, na='pod 200 řádků kódu')
    dup = copied_blocks(repo, files)
    return res({'dup_blocks_per_kloc': round(len(dup) / max(1.0, kloc), 2)},
               [f'{n} stejných řádků: {a} = {b}' for n, a, b in dup[:6]] + ([f'celkem {len(dup)} bloků'] if len(dup) > 6 else []))


# ---------------------------------------------------------------- K3 spolknuté chyby
JS_CATCH = re.compile(r'\bcatch\s*(?:\([^)]*\))?\s*\{')
JS_PROMISE = re.compile(r'\.catch\s*\(\s*(?:(?:\(\s*\w*\s*\)|\w+)\s*=>\s*(?:\{\s*\}|null|undefined|false|0|console\.\w+\([^()]*\))|'
                        r'console\.\w+|noop)\s*\)')
ONLY_PRINT = re.compile(r'^(?:\s*console\.\w+\s*\([^;]*\)\s*;?\s*)+$')
CS_CATCH = re.compile(r'\bcatch\s*(?:\(\s*(?:System\.)?Exception\b[^)]*\)\s*)?\{(\s*)\}')
WIDE = {'Exception', 'BaseException'}


def _block(code, brace):
    """Konec bloku, který začíná složenou závorkou na pozici brace."""
    depth = 0
    for m in re.compile(r'[{}]').finditer(code, brace):
        depth += 1 if m.group() == '{' else -1
        if depth == 0:
            return m.start()
    return len(code)


def _has_comment(repo, f, a, b):
    """Je v úseku komentář s důvodem? (V kódu bez komentářů zmizí, v původním textu je.)"""
    return bool(re.search(r'\w', ''.join(x for x, y in zip(repo.text(f)[a:b], stripped(repo, f, True)[a:b]) if x != y)))


def _js_swallowed(repo, f):
    code = stripped(repo, f)
    line = lambda pos: code.count('\n', 0, pos) + 1
    out = []
    for m in JS_CATCH.finditer(code):
        end = _block(code, m.end() - 1)
        body = code[m.end():end]
        if (not body.strip() or ONLY_PRINT.match(body)) and not _has_comment(repo, f, m.start(), end + 1):
            out.append((line(m.start()), 'prázdný catch' if not body.strip() else 'catch jen vypíše do konzole'))
    for m in JS_PROMISE.finditer(code):
        if not _has_comment(repo, f, m.start(), m.end()):
            out.append((line(m.start()), 'zahozená chyba slibu (.catch)'))
    return out


def _py_swallowed(repo, f):
    lines = repo.text(f).split('\n')
    out = []
    noted = lambda a, b: any('#' in x and re.search(r'#.*\w', x) for x in lines[a - 1:b])
    for h in pylang.nodes(repo, f, ast.ExceptHandler):
        kinds = h.type.elts if isinstance(h.type, ast.Tuple) else [h.type]
        wide = any(k is None or getattr(k, 'id', getattr(k, 'attr', '')) in WIDE for k in kinds)
        silent = all(isinstance(s, (ast.Pass, ast.Continue)) or isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant)
                     or _is_call(s, {'print'}) for s in h.body)
        if wide and silent and not noted(h.lineno, h.body[-1].end_lineno):
            out.append((h.lineno, 'except Exception bez reakce a bez důvodu'))
    for w in pylang.nodes(repo, f, ast.With):
        for item in w.items:
            call = item.context_expr
            if isinstance(call, ast.Call) and getattr(call.func, 'id', getattr(call.func, 'attr', '')) == 'suppress' \
                    and any(getattr(a, 'id', '') in WIDE for a in call.args) and not noted(w.lineno, w.lineno):
                out.append((w.lineno, 'suppress(Exception) bez důvodu'))
    return out + _ignored_results(repo, f)


def _is_call(stmt, names):
    f = getattr(getattr(stmt, 'value', None), 'func', None) if isinstance(stmt, ast.Expr) else None
    return getattr(f, 'id', getattr(f, 'attr', '')) in names


def _ignored_results(repo, f):
    """Zápisy, které chybu nehází, jen vrátí False: cv2.imwrite, QImage.save a QPixmap.save."""
    out = []
    qt = 'PySide' in repo.text(f) or 'PyQt' in repo.text(f)
    for fn in pylang.nodes(repo, f, *pylang.FUNCS):
        images = {n.targets[0].id for n in ast.walk(fn) if qt and isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
                  and re.search(r"id='Q(Image|Pixmap)'|attr='(toImage|grab|toPixmap)'", ast.dump(n.value))}
        for s in ast.walk(fn):
            if not isinstance(s, ast.Expr) or not isinstance(s.value, ast.Call) or not isinstance(s.value.func, ast.Attribute):
                continue
            owner = getattr(s.value.func.value, 'id', '')
            if s.value.func.attr == 'imwrite' and owner == 'cv2' or s.value.func.attr == 'save' and owner in images:
                out.append((s.lineno, f'{owner}.{s.value.func.attr} při chybě jen vrátí False a výsledek nikdo nečte'))
    return out


def _cs_swallowed(repo, f):
    code, raw = stripped(repo, f), repo.text(f)
    line_end = lambda i: raw.find('\n', i) if '\n' in raw[i:] else len(raw)          # důvod smí stát i za závorkou na témže řádku
    return [(code.count('\n', 0, m.start()) + 1, 'prázdný catch bez důvodu') for m in CS_CATCH.finditer(code)
            if not _has_comment(repo, f, m.start(), line_end(m.end()))]


def K3(repo, ctx):
    files = product(repo, LANG_EXT)
    if not files:
        return res({}, na='žádný kód')
    found = []
    for f in files:
        ext = repo.ext(f)
        one = _js_swallowed if ext in JS_EXT else _py_swallowed if ext in PY_EXT else _cs_swallowed
        if ext in JS_EXT and repo.is_tool(f):
            continue                                              # nástroj smí chybu jen vypsat
        found += [f'{f}:{ln} {what}' for ln, what in one(repo, f)]
    kloc = max(1.0, sum(repo.text(f).count('\n') for f in files) / 1000)
    return res({'swallowed_per_kloc': round(len(found) / kloc, 2)}, [f'celkem {len(found)}'] * bool(found) + found[:7])


# ---------------------------------------------------------------- K6 determinismus simulace
RANDOM = {'js': r'\bMath\.random\s*\(|\bDate\.now\s*\(|\bnew\s+Date\s*\(\s*\)|\bperformance\.now\s*\(|\bset(?:Timeout|Interval)\s*\(',
          'py': r'(?<![\w.])random\.\w+\s*\(|\btime\.(?:time|monotonic|perf_counter)\s*\(|\bdatetime\.(?:now|utcnow)\s*\(|\bnp\.random\.\w+\s*\(',
          'cs': r'\bnew\s+Random\s*\(\s*\)|\bDateTime\.(?:Now|UtcNow)\b|\bGuid\.NewGuid\s*\('}


def K6(repo, ctx):
    dirs = ctx['std'].get('sim_dirs')
    if not dirs:
        return res({}, na='simulace není deklarovaná (project.json → std.sim_dirs)')
    dirs = tuple(d.rstrip('/') for d in ([dirs] if isinstance(dirs, str) else dirs))
    hits = []
    for f in product(repo, LANG_EXT):
        if not any(f == d or f.startswith(d + '/') for d in dirs):
            continue
        lang = 'js' if repo.ext(f) in JS_EXT else 'py' if repo.ext(f) in PY_EXT else 'cs'
        code = stripped(repo, f)
        hits += [f'{f}:{code.count(chr(10), 0, m.start()) + 1} {m.group(0).strip(" (")}' for m in re.finditer(RANDOM[lang], code)]
    return res({'nondeterminism_in_sim': len(hits)}, hits[:8])


# ---------------------------------------------------------------- K7 zástupný kód
NOT_DONE = re.compile(r'''throw\s+new\s+Error\s*\(\s*['"`](?:not\s+implemented|todo\b|neimplement|zatím\s+není)|\bNotImplementedException\b|'''
                      r'''lorem\s+ipsum''', re.I)
STAND_IN = re.compile(r'\b(?:function|def|const|let|var|class|static\s+\w+)\s+((?:mock|fake|stub)[A-Z_]\w*|dummy_?(?:data|result|response|value)s?)\b', re.I)
MARKER = re.compile(r'(?://|#|/\*|\*)\s*.*\b(TODO|FIXME|XXX)\b')
CONSTANT = re.compile(r'^\s*(?:return\s+(?:true|false|null|undefined|none|0|1|-1|""|\'\'|\[\]|\{\})\s*;?|pass|return;?)\s*(?://.*|#.*)?$', re.I)


def _abstract(repo, mods, f, node):
    """raise NotImplementedError v základní třídě, kterou v repu někdo dědí, je rozhraní, ne nedodělek."""
    for c in pylang.nodes(repo, f, ast.ClassDef):
        if any(node is x for x in ast.walk(c)):
            heirs = any(getattr(b, 'id', getattr(b, 'attr', '')) == c.name for g in mods.files
                        for d in pylang.nodes(repo, g, ast.ClassDef) for b in d.bases)
            return heirs or any('ABC' in ast.dump(b) or 'Protocol' in ast.dump(b) for b in c.bases)
    return False


def K7(repo, ctx):
    files = product(repo, LANG_EXT)
    if not files:
        return res({}, na='žádný kód')
    hits = []
    for f in files:
        if repo.is_tool(f) and repo.ext(f) not in PY_EXT:
            continue
        lines = repo.text(f).split('\n')
        code = stripped(repo, f, True).split('\n')
        for i, line in enumerate(code):
            if NOT_DONE.search(line) and not re.search(r're\.compile|RegExp|r\'', line):
                hits.append(f'{f}:{i + 1} {line.strip()[:60]}')
            elif STAND_IN.search(line):
                hits.append(f'{f}:{i + 1} zástupné {STAND_IN.search(line).group(1)}')
            elif MARKER.search(lines[i]) and line != lines[i] and any(CONSTANT.match(x) for x in code[i:i + 3]):
                hits.append(f'{f}:{i + 1} {MARKER.search(lines[i]).group(1)} u pevné návratové hodnoty')
        if f.endswith('.py'):
            mods = modules(repo, ctx)
            hits += [f'{f}:{n.lineno} NotImplementedError' for n in pylang.nodes(repo, f, ast.Raise)
                     if n.exc is not None and 'NotImplementedError' in ast.dump(n.exc) and not _abstract(repo, mods, f, n)]
    return res({'placeholders': len(hits)}, hits[:8])


CHECKS = {k: v for k, v in globals().items() if re.fullmatch(r'K\d', k)}
