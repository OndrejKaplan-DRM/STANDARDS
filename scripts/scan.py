"""Inventář repa a pomocné funkce pro analýzu kódu (jen standardní knihovna).

Repo = projekt, který se audituje. Soubory bere z gitu (verzované + neignorované
nové), jinak prochází disk. Čte jen text; nic nespouští.
"""
import json
import os
import re
import subprocess

CODE_EXT = {'.js', '.mjs', '.cjs', '.ts', '.tsx', '.jsx', '.py', '.glsl', '.vert',
            '.frag', '.wgsl', '.css', '.html', '.htm', '.sh', '.cs'}
JS_EXT = {'.js', '.mjs', '.cjs', '.ts', '.tsx', '.jsx'}
PY_EXT = {'.py'}
CS_EXT = {'.cs'}
ASSET_EXT = {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.ktx2', '.basis', '.hdr', '.exr',
             '.glb', '.gltf', '.obj', '.fbx', '.blend', '.bin', '.mp3', '.ogg', '.opus',
             '.wav', '.flac', '.m4a', '.ttf', '.otf', '.woff', '.woff2', '.mp4', '.webm', '.svg'}
TEXT_EXT = CODE_EXT | {'.json', '.md', '.txt', '.yml', '.yaml', '.toml', '.env', '.ini', '.cfg', '.xml', '.csv',
                       '.csproj', '.props', '.spec', '.iss', '.bat', '.cmd', '.ps1'}
DIST_DIRS = {'dist', 'build', 'out', '.cache', 'public/build'}
VENDOR_PARTS = {'node_modules', 'vendor', 'third_party', 'third-party', 'libs', 'external'}
TEST_PARTS = {'test', 'tests', '__tests__', 'spec'}
TEST_NAME = re.compile(r'\.(test|spec)\.|^test[_-]|_test\.|^selftest|^conftest\.py$|Tests?\d*\.cs$', re.I)
TOOL_PARTS = {'tools', 'scripts', 'tool'}
GENERATED_RE = re.compile(r'GENERATED|auto-generated|do not edit|generováno|NEUPRAVOVAT', re.I)
MAX_TEXT_BYTES = 3_000_000
STD_LIBS = {'std-core.js', 'std-shell.js'}


class Repo:
    """Inventář jednoho repa s líně čteným obsahem souborů."""

    def __init__(self, root, cfg=None):
        self.root = os.path.abspath(root)
        self.cfg = cfg or {}
        self.is_git = os.path.isdir(os.path.join(self.root, '.git'))
        self.files = self._list_files()
        self._text = {}
        self.dist_dirs = set(self.cfg.get('dist_dirs') or self._default_dist())
        self.archive_dirs = tuple(d.strip('/') + '/' for d in self.cfg.get('archive_dirs', []))
        self.sizes = {f: self._size(f) for f in self.files}

    def _default_dist(self):
        """build/ je výstup jen u JS; v Pythonu a C# v ní bývají skripty sestavení (podnět pdf-boy). Deklarace má přednost."""
        return DIST_DIRS if 'package.json' in self.files else DIST_DIRS - {'build'}

    # --- inventář ---------------------------------------------------------
    def _list_files(self):
        if self.is_git:
            try:
                out = subprocess.run(['git', '-C', self.root, 'ls-files', '-z', '--cached',
                                      '--others', '--exclude-standard'],
                                     capture_output=True, check=True).stdout
                files = sorted({p for p in out.decode('utf-8', 'replace').split('\0') if p})
                return [f for f in files if os.path.isfile(os.path.join(self.root, f))]
            except (subprocess.CalledProcessError, FileNotFoundError):
                pass
        res = []
        skip = {'.git', 'node_modules', '__pycache__'}
        for d, dirs, fs in os.walk(self.root):
            dirs[:] = [x for x in dirs if x not in skip]
            for f in fs:
                res.append(os.path.relpath(os.path.join(d, f), self.root).replace(os.sep, '/'))
        return sorted(res)

    def tracked(self):
        """Jen verzované soubory (bez nových neverzovaných); bez gitu všechny."""
        if not self.is_git:
            return list(self.files)
        try:
            out = subprocess.run(['git', '-C', self.root, 'ls-files', '-z'],
                                 capture_output=True, check=True).stdout
            return [p for p in out.decode('utf-8', 'replace').split('\0') if p]
        except subprocess.CalledProcessError:
            return list(self.files)

    def _size(self, f):
        try:
            return os.path.getsize(os.path.join(self.root, f))
        except OSError:
            return 0

    # --- klasifikace ------------------------------------------------------
    @staticmethod
    def ext(f):
        return os.path.splitext(f)[1].lower()

    @staticmethod
    def parts(f):
        return f.split('/')

    def in_dist(self, f):
        p = self.parts(f)
        return p[0] in self.dist_dirs or '/'.join(p[:2]) in self.dist_dirs

    def is_vendor(self, f):
        p = self.parts(f)
        return any(x in VENDOR_PARTS for x in p[:-1]) or '.min.' in p[-1] or p[0] == '.std' or self.is_archive(f)

    def is_archive(self, f):
        """Deklarovaný archiv (std.archive_dirs): převzatý nebo uzavřený kód, který se dál neupravuje."""
        return bool(self.archive_dirs) and f.startswith(self.archive_dirs)

    def is_asset(self, f):
        return self.ext(f) in ASSET_EXT

    def is_test(self, f):
        p = self.parts(f)
        return any(x in TEST_PARTS or x.endswith('.Tests') for x in p[:-1]) or TEST_NAME.search(p[-1]) is not None

    def is_tool(self, f):
        return self.parts(f)[0] in TOOL_PARTS

    def is_generated(self, f):
        head = self.text(f)[:400]
        return bool(GENERATED_RE.search(head))

    def source_files(self, exts=CODE_EXT):
        """Ručně psaný kód: ne výstup, ne vendor, ne generované, ne minifikované."""
        res = []
        for f in self.files:
            if self.ext(f) not in exts or self.in_dist(f) or self.is_vendor(f):
                continue
            if self.sizes.get(f, 0) > MAX_TEXT_BYTES or self.is_generated(f):
                continue
            t = self.text(f)
            if t and t.count('\n') < 3 and len(t) > 5000:   # minifikovaný řádek
                continue
            res.append(f)
        return res

    def runtime_js(self):
        """JS aplikace (bez testů, nástrojů a knihoven std-core/std-shell: body se dávají za jejich volání, ne za kopii)."""
        skip = {'demo', 'demos', 'example', 'examples'} if self.cfg.get('type') in ('library', 'tool') else set()
        return [f for f in self.source_files(JS_EXT | {'.html', '.htm'})
                if not self.is_test(f) and not self.is_tool(f) and self.parts(f)[-1] not in STD_LIBS
                and self.parts(f)[0] not in skip]

    def text(self, f):
        if f not in self._text:
            if self.ext(f) not in TEXT_EXT and self.ext(f) != '':
                self._text[f] = ''
            elif self.sizes.get(f, 0) > MAX_TEXT_BYTES:
                self._text[f] = ''
            else:
                try:
                    with open(os.path.join(self.root, f), 'r', encoding='utf-8', errors='replace') as h:
                        self._text[f] = h.read()
                except OSError:
                    self._text[f] = ''
        return self._text[f]

    def exists(self, rel):
        return os.path.exists(os.path.join(self.root, rel))

    def read_json(self, rel):
        try:
            with open(os.path.join(self.root, rel), encoding='utf-8') as h:
                return json.load(h)
        except (OSError, ValueError):
            return None

    def grep_files(self, pattern, files, flags=0):
        rx = re.compile(pattern, flags)
        return [f for f in files if rx.search(self.text(f))]

    def count(self, pattern, files, flags=0):
        rx = re.compile(pattern, flags)
        return sum(len(rx.findall(self.text(f))) for f in files)


# --- JS lexer: smaže obsah řetězců a komentářů, zachová řádky -----------------
_REGEX_PREV = set('(,=:[!&|?{};+-*%<>~^')


def js_strip(src, keep_strings=False):
    """Vrátí kód, kde jsou řetězce, šablony a komentáře nahrazeny mezerami (keep_strings: jen komentáře).

    Zachovává konce řádků (čísla řádků sedí). Regex literály odhaduje podle
    předchozího znaku. Interpolace ${...} v šablonách zůstává jako kód.
    """
    blank = (lambda x: x) if keep_strings else (lambda x: ''.join('\n' if ch == '\n' else ' ' for ch in x))
    out = []
    i, n = 0, len(src)
    stack = []          # pro šablony: hloubka závorek uvnitř ${ }
    last = ''           # poslední významný znak kódu
    while i < n:
        c = src[i]
        if stack and stack[-1] == 'tpl':
            if c == '\\':
                out.append(blank(src[i:i + 2]))
                i += 2
                continue
            if c == '`':
                stack.pop(); out.append('`'); i += 1; last = '`'
                continue
            if c == '$' and i + 1 < n and src[i + 1] == '{':
                stack.append(0); out.append('${'); i += 2; last = '{'
                continue
            out.append(blank(c)); i += 1
            continue
        if c == '/' and i + 1 < n and src[i + 1] == '/':
            j = src.find('\n', i)
            j = n if j < 0 else j
            out.append(' ' * (j - i)); i = j
            continue
        if c == '/' and i + 1 < n and src[i + 1] == '*':
            j = src.find('*/', i + 2)
            j = n if j < 0 else j + 2
            out.append(''.join('\n' if ch == '\n' else ' ' for ch in src[i:j])); i = j
            continue
        if c in '"\'':
            j = i + 1
            while j < n and src[j] != c and src[j] != '\n':
                j += 2 if src[j] == '\\' else 1
            j = min(j + 1, n)
            out.append(src[i:j] if keep_strings else c + ' ' * max(0, j - i - 2) + c); i = j; last = c
            continue
        if c == '`':
            stack.append('tpl'); out.append('`'); i += 1
            continue
        if c == '/' and (last in _REGEX_PREV or last == ''):
            j = i + 1
            in_cls = False
            while j < n and src[j] != '\n':
                if src[j] == '\\':
                    j += 2; continue
                if src[j] == '[':
                    in_cls = True
                elif src[j] == ']':
                    in_cls = False
                elif src[j] == '/' and not in_cls:
                    break
                j += 1
            if j < n and src[j] == '/':
                out.append('/' + blank(src[i + 1:j]) + '/'); i = j + 1; last = '/'
                continue
        if stack and stack[-1] != 'tpl':
            if c == '{':
                stack[-1] += 1
            elif c == '}':
                if stack[-1] == 0:
                    stack.pop(); out.append('}'); i += 1; last = '}'
                    continue
                stack[-1] -= 1
        out.append(c)
        if not c.isspace():
            last = c
        i += 1
    return ''.join(out)


FN_START = re.compile(
    r'(?:\bfunction\b\s*\*?\s*[\w$]*\s*\([^)]*\)\s*\{)'
    r'|(?:=>\s*\{)'
    r'|(?:^[ \t]*(?:static\s+|async\s+|get\s+|set\s+)*(?!if\b|for\b|while\b|switch\b|catch\b|with\b|return\b)'
    r'[A-Za-z_$][\w$]*\s*\([^)]*\)\s*\{)', re.M)


def function_lengths(stripped):
    """Délky funkcí v řádcích (hrubý odhad podle párování složených závorek)."""
    res = []
    for m in FN_START.finditer(stripped):
        start = m.end() - 1
        depth, j, n = 0, start, len(stripped)
        while j < n:
            ch = stripped[j]
            if ch == '{':
                depth += 1
            elif ch == '}':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        if j >= n:
            continue
        lines = stripped.count('\n', start, j) + 1
        line_no = stripped.count('\n', 0, m.start()) + 1
        res.append((lines, line_no, start, j))
    return res


def git(root, *args):
    try:
        return subprocess.run(['git', '-C', root] + list(args), capture_output=True,
                              text=True, check=True).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ''
