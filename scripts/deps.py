"""Závislosti pro K1: existují importované soubory, knihovny a jména? JS a Python, bez instalace a bez sítě.

Vymyšlená knihovna nebo funkce je typická chyba kódu od AI. Knihovna se počítá za existující, když ji repo
někde deklaruje (package.json, requirements, pyproject, pip install v CI nebo v README). Co ověřit nejde,
se hlásí jako poznámka, ne jako chyba.
"""
import json
import os
import re
import sys

import pylang
from chk_code import stripped
from scan import JS_EXT, git, js_strip

# ---------------------------------------------------------------- JavaScript
NODE_BUILTINS = set('assert async_hooks buffer child_process cluster console constants crypto dgram diagnostics_channel dns domain '
                    'events fs http http2 https inspector module net os path perf_hooks process punycode querystring readline repl '
                    'stream string_decoder sys timers tls trace_events tty url util v8 vm wasi worker_threads zlib test'.split())
JS_FROM = re.compile(r'''\b(?:import|export)\s+(?P<type>type\s+)?(?P<what>[^;'"`()=]*?)\s*from\s*(['"])(?P<spec>[^'"\n]+)\3''')
JS_PLAIN = re.compile(r'''\bimport\s*(['"])(?P<spec>[^'"\n]+)\1''')
JS_CALL = re.compile(r'''\b(?:import|require)\s*\(\s*(['"])(?P<spec>[^'"\n]+)\1\s*\)''')
JS_TRY = ('', '.js', '.mjs', '.cjs', '.ts', '.tsx', '.jsx', '.json', '/index.js', '/index.mjs', '/index.ts')
SCRIPT = re.compile(r'(?is)(<script\b(?![^>]*\bsrc\s*=)[^>]*>)(.*?)</script>')


def _script_only(repo, f):
    """HTML: kód vložených skriptů, zbytek stránky mezery (čísla řádků sedí). Mapa importů není kód."""
    t = repo.text(f)
    out = list(re.sub(r'[^\n]', ' ', t))
    for m in SCRIPT.finditer(t):
        if not re.search(r'(?i)type\s*=\s*["\'](?:importmap|application/json|x-shader|text/template)', m.group(1)):
            out[m.start(2):m.end(2)] = m.group(2)
    return ''.join(out)


def _js_code(repo, f):
    """(kód se řetězci, kód bez řetězců): druhý ukáže, že import není jen text uvnitř řetězce."""
    if repo.ext(f) in ('.html', '.htm'):
        t = _script_only(repo, f)
        return js_strip(t, True), js_strip(t)
    return stripped(repo, f, True), stripped(repo, f)


def js_imports(repo, f):
    """[(řádek, cesta nebo knihovna, text mezi import a from)]"""
    code, bare = _js_code(repo, f)
    in_page = re.search(r'\b(?:evaluate\w*|addInitScript)\s*\(', bare)   # test v prohlížeči: import('./x') hledá stránka
    out = []
    for rx in (JS_FROM, JS_PLAIN, JS_CALL):
        for m in rx.finditer(code):
            if bare[m.start():m.start() + 6] != code[m.start():m.start() + 6] or m.groupdict().get('type'):
                continue
            if not (rx is JS_CALL and in_page and m.group('spec')[0] in './'):
                out.append((code.count('\n', 0, m.start()) + 1, m.group('spec'), m.groupdict().get('what') or ''))
    return out


def _js_target(repo, f, spec):
    """Soubor repa, na který míří relativní nebo kořenová cesta; None = není."""
    rel = re.split(r'[?#]', spec)[0]
    bases = [os.path.join(os.path.dirname(f), rel)] if rel.startswith('.') else [rel.lstrip('/'), 'public' + rel, 'src' + rel]
    for base in bases:
        base = os.path.normpath(base).replace(os.sep, '/')
        for cand in [base + x for x in JS_TRY] + [re.sub(r'\.(m?)js$', r'.\1ts', base)]:
            if cand in repo.sizes:
                return cand
    return None


def _made_by_build(repo, path):
    """Soubor v repu není, ale .gitignore ho zná (vyrábí ho sestavení), nebo leží na disku."""
    path = os.path.normpath(path).replace(os.sep, '/')
    return repo.exists(path) or repo.is_git and bool(git(repo.root, 'check-ignore', path))


def _js_known(repo):
    """Knihovny deklarované v package.json (i vnořených), mapách importů a aliasech; None = repo nic nedeklaruje."""
    names, any_manifest = set(), False
    for f in repo.files:
        base = os.path.basename(f)
        if base == 'package.json' and not repo.is_vendor(f):
            pkg = repo.read_json(f) or {}
            any_manifest = True
            for k in ('dependencies', 'devDependencies', 'peerDependencies', 'optionalDependencies'):
                names.update(pkg.get(k) or {})
            names.update(x for x in (pkg.get('name'), *(pkg.get('imports') or {})) if x)
        elif repo.ext(f) in ('.html', '.htm'):
            for m in re.finditer(r'(?is)<script[^>]*importmap[^>]*>(.*?)</script>', repo.text(f)):
                try:
                    names.update((json.loads(m.group(1)).get('imports') or {}))
                    any_manifest = True
                except ValueError:
                    any_manifest = True
        elif re.search(r'(?i)build|vite\.config|webpack|rollup|tsconfig', base):
            for block in re.findall(r'(?s)(?:alias|paths|external)\W{0,4}[\[{](.*?)[\]}]', repo.text(f)):
                names.update(x.rstrip('/*') for x in re.findall(r'[\'"]([^\'"\n]+)[\'"]', block))
    return names if any_manifest else None


def _package(spec):
    p = spec.split('/')
    return '/'.join(p[:2]) if spec.startswith('@') else p[0]


EXPORT_DECL = re.compile(r'\bexport\s+(?:declare\s+|abstract\s+|async\s+)*(?:function\s*\*?|class|enum|interface|type|namespace)\s*([A-Za-z_$][\w$]*)')
EXPORT_VARS = re.compile(r'\bexport\s+(?:declare\s+)?(?:const|let|var)\s+')
STATEMENT = re.compile(r'\s*(?:(?:export|import|const|let|var|function|class|async|if|for|return)\b|$)')


def _declared(code, i):
    """Jména z deklarace proměnných od pozice i: a = 1, b = [2, 3], { c, d: e } = obj."""
    names, depth, naming, n = [], 0, True, len(code)
    while i < n:
        c = code[i]
        if naming and depth == 0 and re.match(r'[A-Za-z_$]', c):
            word = re.match(r'[\w$]+', code[i:]).group(0)
            names.append(word)
            naming, i = False, i + len(word)
            continue
        if naming and c in '{[':                                  # rozklad objektu nebo pole
            j = code.find('}' if c == '{' else ']', i)
            names += re.findall(r'[A-Za-z_$][\w$]*', re.sub(r'[\w$]+\s*:', '', code[i:j]))
            naming, i = False, j + 1
            continue
        depth += (c in '([{') - (c in ')]}')
        if depth == 0 and c == ',':
            naming = True
        if depth < 0 or depth == 0 and (c == ';' or c == '\n' and not naming and STATEMENT.match(code, i + 1)):
            break
        i += 1
    return names


def js_exports(repo, f, seen=()):
    """Jména, která modul vyváží, nebo None, když je nejde určit (CommonJS, export * z cizí knihovny)."""
    code, bare = _js_code(repo, f)
    if repo.ext(f) not in JS_EXT or f in seen or re.search(r'\bmodule\.exports\b|\bexports\.\w', bare):
        return None                                               # data přes zavaděč sestavení (text, json) a CommonJS
    names = {'default'} if re.search(r'\bexport\s+default\b', bare) else set()
    names.update(EXPORT_DECL.findall(bare))
    for m in EXPORT_VARS.finditer(bare):
        names.update(_declared(bare, m.end()))
    for m in re.finditer(r'\bexport\s*\{([^}]*)\}', bare):
        names.update(x.split()[-1] for x in m.group(1).split(',') if x.strip())
    for m in re.finditer(r'\bexport\s*\*\s*(?:as\s+([\w$]+)\s+)?from\s*[\'"]([^\'"]+)[\'"]', code):
        if m.group(1):
            names.add(m.group(1))
            continue
        target = _js_target(repo, f, m.group(2)) if m.group(2)[0] in './' else None
        more = js_exports(repo, target, (*seen, f)) if target else None
        if more is None:
            return None
        names |= more - {'default'}
    return names


def _wanted(what):
    """Jména z importu: ({'a', 'default'}, jméno jmenného prostoru nebo None)."""
    star = re.search(r'\*\s*as\s+([\w$]+)', what)
    braces = re.search(r'\{([^}]*)\}', what)
    names = {x.split()[0] for x in (braces.group(1).split(',') if braces else []) if x.strip() and not x.strip().startswith('type ')}
    if re.match(r'\s*[A-Za-z_$][\w$]*\s*(,|$)', what):
        names.add('default')
    return names, star.group(1) if star else None


def _installed_exports(repo, package):
    """Jména nainstalované knihovny three (node_modules); None = není nainstalovaná, nejde ověřit."""
    names = set()
    for name in ('three.module.js', 'three.core.js', 'three.webgpu.js'):
        path = os.path.join(repo.root, 'node_modules', package, 'build', name)
        if os.path.isfile(path):
            with open(path, encoding='utf-8', errors='replace') as h:
                for block in re.findall(r'\bexport\s*\{([^}]*)\}', h.read()):
                    names.update(x.split()[-1] for x in block.split(',') if x.strip())
    return names or None


def js_problems(repo, files):
    """(chybějící importy, neznámá jména, poznámky)"""
    missing, api, notes = [], [], []
    known = _js_known(repo)
    unverified, three = set(), None
    for f in files:
        for line, spec, what in js_imports(repo, f):
            where = f'{f}:{line}'
            if re.match(r'(?:https?|data|blob|node|virtual):|#', spec) or '${' in spec:
                continue
            if spec[0] in './':
                target = _js_target(repo, f, spec)
                if not target:
                    path = os.path.join(os.path.dirname(f), spec) if spec[0] == '.' else spec.lstrip('/')
                    if not _made_by_build(repo, path):
                        missing.append(f'{where} soubor {spec} v repu není')
                    continue
                has = js_exports(repo, target)
                names, star = _wanted(what)
                if has is not None:
                    missing += [f'{where} {spec} nevyváží {n}' for n in sorted(names - has)]
                    if star:
                        api += _namespace_use(repo, f, star, has)
                continue
            pkg = _package(spec)
            if pkg in NODE_BUILTINS or known and (pkg in known or spec in known or any(k.endswith('/') and spec.startswith(k) for k in known)):
                if pkg == 'three' and spec == 'three':
                    three = three or _installed_exports(repo, 'three')
                    if three:
                        names, star = _wanted(what)
                        api += [f'{where} three nemá {n}' for n in sorted(names - three - {'default'})]
                        api += _namespace_use(repo, f, star, three) if star else []
                continue
            if known is None:
                unverified.add(pkg)
            else:
                missing.append(f'{where} knihovna {pkg} není v package.json')
    if unverified:
        notes.append(f'neověřeno (repo nemá package.json): {", ".join(sorted(unverified)[:5])}')
    return missing, api, notes


def _namespace_use(repo, f, star, has):
    """Použití ns.jméno, které modul nevyváží."""
    _, bare = _js_code(repo, f)
    out = {}
    for m in re.finditer(r'(?<![\w.$])' + re.escape(star) + r'\s*\.\s*([A-Za-z_$][\w$]*)', bare):
        if m.group(1) not in has:
            out.setdefault(m.group(1), bare.count('\n', 0, m.start()) + 1)
    return [f'{f}:{ln} {star}.{n} neexistuje' for n, ln in out.items()]


# ---------------------------------------------------------------- Python
STDLIB = getattr(sys, 'stdlib_module_names', None)
HOST_MODULES = {'bpy', 'bmesh', 'mathutils', 'bpy_extras', 'addon_utils', 'gpu', 'gi', 'maya', 'unreal', 'idc', 'FreeCAD', '__main__'}
DISTRIBUTION = {'PIL': 'pillow', 'cv2': 'opencv', 'fitz': 'pymupdf', 'pymupdf': 'pymupdf', 'yaml': 'pyyaml', 'bs4': 'beautifulsoup4',
                'docx': 'python-docx', 'pptx': 'python-pptx', 'skimage': 'scikit-image', 'sklearn': 'scikit-learn',
                'dateutil': 'python-dateutil', 'serial': 'pyserial', 'win32api': 'pywin32', 'win32con': 'pywin32',
                'win32gui': 'pywin32', 'win32com': 'pywin32', 'pythoncom': 'pywin32', 'pywintypes': 'pywin32', 'OpenGL': 'pyopengl',
                'shiboken6': 'pyside6', 'PyInstaller': 'pyinstaller', 'fontTools': 'fonttools', 'usb': 'pyusb', 'jwt': 'pyjwt',
                'Crypto': 'pycryptodome', 'pkg_resources': 'setuptools', 'attr': 'attrs', 'magic': 'python-magic',
                'faster_whisper': 'faster-whisper', 'pillow_heif': 'pillow-heif', 'pypdfium2_raw': 'pypdfium2', 'mpl_toolkits': 'matplotlib'}
PIP_LINE = re.compile(r'\bpip3?(?:\.exe)?\s+install\s+([^\n`|&;]+)')


def _norm(name):
    return re.sub(r'[-_.]+', '-', name).lower()


def py_declared(repo):
    """Knihovny, které repo někde uvádí; prázdné = nic nedeklaruje."""
    names = set()
    for f in repo.files:
        base = os.path.basename(f)
        t = repo.text(f)
        if re.match(r'(?i)(requirements|constraints)[\w.-]*\.txt$', base):
            names.update(m.group(1) for m in re.finditer(r'(?m)^\s*([A-Za-z0-9][\w.-]*)', t))
        elif base in ('pyproject.toml', 'setup.py', 'setup.cfg', 'Pipfile', 'environment.yml', 'environment.yaml'):
            names.update(m.group(1) for m in re.finditer(r'''["'\s-]([A-Za-z0-9][\w.-]*)\s*(?:\[[^\]]*\])?\s*(?:[<>=!~]=?[^"'\n]*)?["'\n]''', t))
        if repo.ext(f) in ('.yml', '.yaml', '.md', '.sh', '.bat', '.cmd', '.ps1', '.txt') or base == 'Dockerfile':
            for args in PIP_LINE.findall(t):
                names.update(re.split(r'[<>=!~\[]', x)[0] for x in args.replace('"', ' ').replace("'", ' ').split()
                             if re.match(r'[A-Za-z]', x))
    return {_norm(n) for n in names if n}


def _is_declared(module, declared):
    want = _norm(DISTRIBUTION.get(module, module))
    return any(d == want or d.startswith(want + '-') for d in declared)


def _documented(repo, module):
    """Zmiňuje knihovnu aspoň dokumentace repa? Pak není vymyšlená, jen chybí v requirements."""
    names = {module.lower(), DISTRIBUTION.get(module, module).lower()}
    rx = re.compile(r'(?<![\w.])(?:' + '|'.join(map(re.escape, sorted(names))) + r')(?![\w])', re.I)
    return any(rx.search(repo.text(f)) for f in repo.files if repo.ext(f) == '.md')


def py_problems(repo, mods, files):
    """(chybějící importy, neznámá jména, poznámky)"""
    missing, notes = [], []
    declared = py_declared(repo)
    unverified, documented = set(), set()
    for f in files:
        for i in pylang.imports(repo, f):
            if i.guarded or i.module == '__future__':
                continue
            if i.level:
                missing += _missing_relative(repo, mods, f, i)
                continue
            top = i.module.split('.')[0]
            if top in mods.tops or mods.resolve(f, i.module, 0) or mods.resolve(f, top, 0) or top in HOST_MODULES:
                continue
            if STDLIB is None or not declared and top not in STDLIB:
                unverified.add(top)
            elif top in STDLIB or _is_declared(top, declared):
                continue
            elif _documented(repo, top):
                documented.add(top)
            else:
                missing.append(f'{f}:{i.line} knihovna {top} není v requirements, pyproject ani v dokumentaci')
    names = pylang.unknown_names(repo, mods, files)
    missing += [f'{f}:{ln} {what}: jméno v modulu není' for f, ln, what in names if what.startswith('from ')]
    api = [f'{f}:{ln} {what} neexistuje' for f, ln, what in names if not what.startswith('from ')]
    if documented:
        notes.append(f'jen v dokumentaci, doplň do requirements: {", ".join(sorted(documented)[:5])}')
    if unverified:
        notes.append(f'neověřeno (repo nemá requirements ani pyproject): {", ".join(sorted(unverified)[:5])}')
    return missing, api, notes


def _missing_relative(repo, mods, f, i):
    """Relativní import (from .modul import x), jehož soubor v repu není a nevyrábí ho sestavení."""
    if mods.resolve(f, i.module, i.level):
        return []
    folder = mods.folder(f, i.module, i.level)
    inside = any(g.startswith(folder + '/') for g in mods.files) if folder else True
    wanted = [folder + '.py'] if i.module and not inside else [f'{folder}/{n}.py' for n, _ in i.names if n and n != '*']
    lost = [p for p in wanted if p not in mods.set and not _made_by_build(repo, p)]
    if i.module and not inside:
        return [f'{f}:{i.line} modul {"." * i.level}{i.module} v repu není'] if lost else []
    return [f'{f}:{i.line} {p} v repu není' for p in lost if not mods.submodule(folder + '/__init__.py', os.path.basename(p)[:-3])]
