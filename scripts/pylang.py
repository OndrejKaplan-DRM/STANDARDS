"""Python: délky a složitost funkcí, závislosti modulů, nepoužité symboly a neexistující jména.

Čte syntaktický strom (ast ze standardní knihovny). Nic neimportuje a nespouští, takže funguje i na repech,
jejichž knihovny tu nejsou nainstalované.
"""
import ast
import collections
import io
import os
import re
import tokenize

Fn = collections.namedtuple('Fn', 'lines line name complexity')
Imp = collections.namedtuple('Imp', 'line module names level top guarded')
FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)
BRANCHES = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.IfExp)
IMPORT_ERRORS = {'ImportError', 'ModuleNotFoundError', 'Exception', 'BaseException', 'OSError'}
MODULE_DUNDERS = {'__file__', '__name__', '__doc__', '__path__', '__spec__', '__dict__', '__loader__', '__package__',
                  '__cached__', '__builtins__'}
_TREES, _NODES = {}, {}


def tree(repo, f):
    """Strom souboru, nebo None, když ho tenhle Python neumí přečíst."""
    key = (repo.root, f)
    if key not in _TREES:
        try:
            _TREES[key] = ast.parse(repo.text(f))
        except (SyntaxError, ValueError):
            _TREES[key] = None
    return _TREES[key]


def nodes(repo, f, *kinds):
    """Všechny uzly daných druhů; seznam uzlů souboru se drží v paměti, prochází se mnohokrát."""
    key = (repo.root, f)
    if key not in _NODES:
        t = tree(repo, f)
        _NODES[key] = list(ast.walk(t)) if t else []
    return [n for n in _NODES[key] if isinstance(n, kinds)]


def strip(src, keep_strings=False):
    """Kód bez komentářů a řetězců (keep_strings: jen bez komentářů); konce řádků a délka zůstávají."""
    lines = src.split('\n')
    drop = {tokenize.COMMENT} | (set() if keep_strings else {tokenize.STRING, getattr(tokenize, 'FSTRING_MIDDLE', None)})
    try:
        for t in tokenize.generate_tokens(io.StringIO(src).readline):
            if t.type not in drop:
                continue
            (r1, c1), (r2, c2) = t.start, t.end
            for r in range(r1, r2 + 1):
                a, b = c1 if r == r1 else 0, c2 if r == r2 else len(lines[r - 1])
                lines[r - 1] = lines[r - 1][:a] + ' ' * (b - a) + lines[r - 1][b:]
    except (tokenize.TokenError, SyntaxError, IndentationError):
        pass                                                  # neúplný soubor: zbytek zůstane tak, jak je
    return '\n'.join(lines)


def docstring_lines(repo, f):
    """Čísla řádků dokumentačních řetězců (nejsou kód ani duplikace)."""
    out = set()
    for n in nodes(repo, f, ast.Module, ast.ClassDef, *FUNCS):
        if n.body and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], 'value', None), ast.Constant):
            out.update(range(n.body[0].lineno, n.body[0].end_lineno + 1))
    return out


# ------------------------------------------------------------------ funkce
def _own(node):
    """Uzly funkce bez vnořených funkcí, lambd a tříd (ty mají vlastní složitost)."""
    todo = list(ast.iter_child_nodes(node))
    while todo:
        n = todo.pop()
        yield n
        if not isinstance(n, FUNCS + (ast.Lambda, ast.ClassDef)):
            todo.extend(ast.iter_child_nodes(n))


def complexity(fn):
    """Cyklomatická složitost jako v ESLintu: větve, cykly, výjimky, podmíněné výrazy a logické spojky."""
    n = 1
    for x in _own(fn):
        if isinstance(x, BRANCHES) or type(x).__name__ == 'match_case':
            n += 1
        elif isinstance(x, ast.BoolOp):
            n += len(x.values) - 1
        elif isinstance(x, ast.comprehension):
            n += len(x.ifs)
    return n


def functions(repo, f):
    """Funkce a metody s délkou bez dokumentačního řetězce."""
    out = []
    for n in nodes(repo, f, *FUNCS):
        doc = 0
        if ast.get_docstring(n, clean=False) is not None:
            doc = n.body[0].end_lineno - n.body[0].lineno + 1
        out.append(Fn(n.end_lineno - n.lineno + 1 - doc, n.lineno, n.name, complexity(n)))
    return out


# ------------------------------------------------------------------ importy
def _guards_import(node):
    """try/except ImportError: závislost je volitelná a kód s její nepřítomností počítá."""
    for h in node.handlers:
        types = h.type.elts if isinstance(h.type, ast.Tuple) else [h.type]
        if any(t is None or getattr(t, 'id', getattr(t, 'attr', '')) in IMPORT_ERRORS for t in types):
            return True
    return False


def imports(repo, f):
    """Importy souboru; top = při načtení modulu, guarded = volitelný (try/except, TYPE_CHECKING, podle systému)."""
    out = []

    def visit(node, top, guarded):
        if isinstance(node, ast.Import):
            out.extend(Imp(node.lineno, a.name, [(None, a.asname)], 0, top, guarded) for a in node.names)
            return
        if isinstance(node, ast.ImportFrom):
            out.append(Imp(node.lineno, node.module or '', [(a.name, a.asname) for a in node.names], node.level, top, guarded))
            return
        if isinstance(node, FUNCS + (ast.Lambda,)):
            top = False
        if isinstance(node, ast.Try) and _guards_import(node):
            for x in node.body:
                visit(x, top, True)
            for x in node.handlers + node.orelse + node.finalbody:
                visit(x, top, guarded)
            return
        if isinstance(node, ast.If):
            test = ast.dump(node.test)
            guarded = guarded or 'TYPE_CHECKING' in test or 'platform' in test or "attr='name'" in test
        for x in ast.iter_child_nodes(node):
            visit(x, top, guarded)

    t = tree(repo, f)
    if t:
        visit(t, True, False)
    return out


class Modules:
    """Které soubory repa odpovídají jménům modulů: balíky podle __init__.py, skripty podle složky."""

    def __init__(self, repo):
        self.repo = repo
        self.files = [f for f in repo.files if f.endswith('.py')]
        self.set = set(self.files)
        packages = {os.path.dirname(f) for f in self.files if f.endswith('/__init__.py')}
        self.by_name = {}
        for f in self.files:
            d, base = os.path.split(f)
            parts = [] if base == '__init__.py' else [base[:-3]]
            while d in packages:
                d, last = os.path.split(d)
                parts.insert(0, last)
            if parts:
                self.by_name.setdefault('.'.join(parts), f)
            self.by_name.setdefault(re.sub(r'(/__init__)?\.py$', '', f).replace('/', '.'), f)
        self.tops = {n.split('.')[0] for n in self.by_name}
        self._exports = {}
        self.assigned = collections.defaultdict(set)   # jména, která modulu přidá jiný soubor (modul.x = …)

    def _at(self, base):
        for cand in (base + '.py', base + '/__init__.py'):
            if cand in self.set:
                return cand
        return None

    def resolve(self, f, module, level):
        """Soubor modulu, nebo None (cizí knihovna, složka bez __init__.py)."""
        if not level:
            return self.by_name.get(module) or self._at('/'.join([os.path.dirname(f), *module.split('.')]).lstrip('/'))
        base = os.path.dirname(f)
        for _ in range(level - 1):
            base = os.path.dirname(base)
        return self._at('/'.join(x for x in [base, *module.split('.')] if x) if module else (base or '.')) \
            or (base + '/__init__.py' if not module and base + '/__init__.py' in self.set else None)

    def submodule(self, pkg_file, name):
        """Podmodul balíku (from balík import podmodul)."""
        if not pkg_file or not pkg_file.endswith('__init__.py'):
            return None
        return self._at(os.path.dirname(pkg_file) + '/' + name)

    def folder(self, f, module, level):
        """Složka bez __init__.py, na kterou míří relativní import."""
        base = os.path.dirname(f)
        for _ in range(level - 1):
            base = os.path.dirname(base)
        return '/'.join(x for x in [base, *module.split('.')] if x)

    def deps(self, f, top_only=True):
        """Soubory repa, které modul potřebuje už při načtení (importy uvnitř funkcí cyklus nedělají)."""
        out = []
        for i in imports(self.repo, f):
            if top_only and (not i.top or i.guarded):
                continue
            target = self.resolve(f, i.module, i.level)
            for name, _ in i.names:
                sub = self.submodule(target, name) if name else None
                if name and not target and i.level:
                    sub = self._at(self.folder(f, i.module, i.level) + '/' + name)
                hit = sub or target
                if hit and hit != f and hit not in out:
                    out.append(hit)
        return out

    # --- jména, která modul nabízí ------------------------------------------------
    def exports(self, f):
        """Jména modulu po načtení, nebo None, když je nejde určit (import *, __getattr__, globals())."""
        if f not in self._exports:
            self._exports[f] = None                     # pojistka proti kruhovému import *
            self._exports[f] = self._collect(f)
        return self._exports[f]

    def _collect(self, f):
        t = tree(self.repo, f)
        if t is None or 'globals()' in self.repo.text(f):
            return None
        names = set(MODULE_DUNDERS)

        def target(x):
            if isinstance(x, ast.Name):
                names.add(x.id)
            elif isinstance(x, (ast.Tuple, ast.List)):
                for e in x.elts:
                    target(e)
            elif isinstance(x, ast.Starred):
                target(x.value)

        def body(stmts):
            for s in stmts:
                if isinstance(s, FUNCS + (ast.ClassDef,)):
                    names.add(s.name)
                    continue
                if isinstance(s, ast.Import):
                    names.update((a.asname or a.name.split('.')[0]) for a in s.names)
                elif isinstance(s, ast.ImportFrom):
                    for a in s.names:
                        if a.name == '*':
                            src = self.resolve(f, s.module or '', s.level)
                            more = self.exports(src) if src else None
                            if more is None:
                                return False
                            names.update(more)
                        else:
                            names.add(a.asname or a.name)
                for field in ('targets', 'target', 'items'):
                    v = getattr(s, field, None)
                    for x in v if isinstance(v, list) else [v]:
                        target(getattr(x, 'optional_vars', x))
                for x in ast.walk(s):
                    if isinstance(x, ast.NamedExpr):
                        target(x.target)
                for field in ('body', 'orelse', 'finalbody'):
                    if body(getattr(s, field, []) or []) is False:
                        return False
                for h in getattr(s, 'handlers', []) + getattr(s, 'cases', []):
                    if body(h.body) is False:
                        return False
            return True

        if body(t.body) is False or '__getattr__' in names:
            return None
        for g in nodes(self.repo, f, ast.Global):
            names.update(g.names)
        return names

    def has(self, f, name):
        """Má modul f jméno name? None = nejde určit."""
        ex = self.exports(f)
        if ex is None:
            return None
        return name in ex or name in self.assigned[f] or bool(self.submodule(f, name))


# ------------------------------------------------------------------ jména, která neexistují
def _aliases(mods, f):
    """Místní jména navázaná na moduly repa: {jméno: soubor modulu}; jen když je soubor jinde nepřepisuje."""
    out = {}
    for i in imports(mods.repo, f):
        if i.names and i.names[0][0] is None:
            asname = i.names[0][1]
            if asname or '.' not in i.module:
                hit = mods.resolve(f, i.module, 0)
                if hit:
                    out[asname or i.module] = hit
            continue
        target = mods.resolve(f, i.module, i.level)
        for name, asname in i.names:
            sub = mods.submodule(target, name)
            if not target and i.level:
                sub = mods._at(mods.folder(f, i.module, i.level) + '/' + name)
            if sub and not (target and name in (mods.exports(target) or ()) and target != sub):
                out[asname or name] = sub
    for n in nodes(mods.repo, f, ast.Name, ast.arg):
        name = n.arg if isinstance(n, ast.arg) else (n.id if not isinstance(n.ctx, ast.Load) else None)
        out.pop(name, None)
    return out


def unknown_names(repo, mods, files):
    """Importy a volání jmen, která v modulu repa neexistují: [(soubor, řádek, text)]."""
    alias = {f: _aliases(mods, f) for f in mods.files}
    for f in mods.files:
        for n in nodes(repo, f, ast.Attribute):
            if isinstance(n.ctx, ast.Store) and isinstance(n.value, ast.Name) and n.value.id in alias[f]:
                mods.assigned[alias[f][n.value.id]].add(n.attr)
    out = []
    for f in files:
        for i in imports(repo, f):
            target = mods.resolve(f, i.module, i.level) if (i.module or i.level) else None
            for name, _ in i.names:
                if target and name and name != '*' and not i.guarded and mods.has(target, name) is False:
                    out.append((f, i.line, f'from {"." * i.level}{i.module} import {name}'))
        probed = set(re.findall(r'(?:has|get)attr\(\s*(\w+)\s*,\s*[\'"](\w+)[\'"]', repo.text(f)))   # soubor s nepřítomností počítá
        for n in nodes(repo, f, ast.Attribute):
            if isinstance(n.ctx, ast.Load) and isinstance(n.value, ast.Name) and n.value.id in alias[f] \
                    and (n.value.id, n.attr) not in probed and mods.has(alias[f][n.value.id], n.attr) is False:
                out.append((f, n.lineno, f'{n.value.id}.{n.attr}'))
    return sorted(set(out))


# ------------------------------------------------------------------ nepoužité symboly
def _annotation_words(t):
    """Jména uvnitř anotací zapsaných řetězcem ('QWidget | None')."""
    words = set()
    for n in ast.walk(t):
        for a in (getattr(n, 'annotation', None), getattr(n, 'returns', None)):
            for c in ast.walk(a) if isinstance(a, ast.AST) else ():
                if isinstance(c, ast.Constant) and isinstance(c.value, str):
                    words.update(re.findall(r'\w+', c.value))
    return words


def unused(repo, mods, f):
    """Nepoužité importy a místní proměnné: [(řádek, popis)]. Import, který si z modulu bere jiný soubor, se nepočítá."""
    t = tree(repo, f)
    if t is None:
        return []
    lines = repo.text(f).split('\n')
    noqa = lambda ln: 'noqa' in lines[ln - 1]
    used = {n.id for n in ast.walk(t) if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Store)} | _annotation_words(t)
    for n in ast.walk(t):                                     # __all__ = ['jméno']
        if isinstance(n, ast.Assign) and any(getattr(x, 'id', '') == '__all__' for x in n.targets):
            used |= {c.value for c in ast.walk(n.value) if isinstance(c, ast.Constant)}
    out = []
    if not f.endswith('__init__.py'):
        for i in imports(repo, f):
            if i.guarded or i.module == '__future__' or noqa(i.line):
                continue
            for name, asname in i.names:
                bound = asname or (name or i.module).split('.')[0]
                if name != '*' and bound not in used and asname != name and bound not in mods.taken.get(f, ()):
                    out.append((i.line, f'import {bound}'))
    for fn in nodes(repo, f, *FUNCS):
        out += [(ln, f'proměnná {n}') for ln, n in _unused_locals(fn) if not noqa(ln)]
    return sorted(set(out))


def _unused_locals(fn):
    """Místní proměnné přiřazené jednoduchým x = … a nikdy nepřečtené."""
    loads, stores, shared = set(), {}, set()
    for n in ast.walk(fn):
        if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Store):
            loads.add(n.id)
        elif isinstance(n, (ast.Global, ast.Nonlocal)):
            shared.update(n.names)
    if 'locals' in loads:
        return []
    for n in _own(fn):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            if 'Application' not in ast.dump(n.value):        # app = QApplication([]): drží se kvůli životnosti
                stores.setdefault(n.targets[0].id, n.lineno)
    return [(ln, x) for x, ln in stores.items() if x not in loads and x not in shared and not x.startswith('_')]


def taken_names(repo, mods):
    """Co si z modulů berou jiné soubory (from modul import x, modul.x): doplní mods.taken."""
    taken = collections.defaultdict(set)
    for f in mods.files:
        al = _aliases(mods, f)
        for i in imports(repo, f):
            target = mods.resolve(f, i.module, i.level)
            if target:
                names = {n for n, _ in i.names if n}
                taken[target] |= names if '*' not in names else (mods.exports(target) or set())
        for n in nodes(repo, f, ast.Attribute):
            if isinstance(n.value, ast.Name) and n.value.id in al:
                taken[al[n.value.id]].add(n.attr)
    mods.taken = taken
    return taken


FRAMEWORK_NAMES = re.compile(r'^(run|emit|filter|format|handle\w*|do_[A-Z]+|visit_\w+|setUp\w*|tearDown\w*|main)$')
KNOWN_DECORATORS = {'property', 'staticmethod', 'classmethod', 'cached_property'}
BUILT_NAME = re.compile(r'getattr\([^,\n]+,\s*f?[\'"]([a-z_]*_)(?:[\'"]\s*[+%]|[{%])')
LIBRARY_METHODS = {'event', 'paint',                              # Qt; dál rozhraní souborů z modulu io
                   'read', 'readinto', 'readline', 'readlines', 'readable', 'write', 'writable', 'writelines', 'seek', 'seekable',
                   'tell', 'close', 'flush', 'fileno', 'isatty', 'truncate'}


def never_called(repo, mods, files):
    """Funkce a metody, jejichž jméno se jinde v repu nevyskytuje ani v textu: [(soubor, řádek, jméno)].

    Přepsané metody cizích tříd (Qt: closeEvent), testy, dekorované funkce a jména skládaná za běhu
    (getattr(self, 'on_' + x)) se nehlásí.
    """
    words, defs = collections.Counter(), collections.Counter()
    for f in repo.files:
        if repo.ext(f) in ('.py', '.toml', '.cfg', '.ini', '.spec', '.json', '.yml', '.yaml', '.sh', '.bat', '.ps1', '.iss'):
            words.update(re.findall(r'[^\W\d]\w*', repo.text(f)))
    local_classes = {c.name for f in mods.files for c in nodes(repo, f, ast.ClassDef)}
    prefixes, local = set(), {}
    for f in mods.files:
        defs.update(n.name for n in nodes(repo, f, *FUNCS))
        built = set(BUILT_NAME.findall(repo.text(f)))        # getattr(self, 'on_' + x)
        prefixes |= {p for p in built if len(p) > 1}
        local[f] = built
    out = []
    for f in files:
        for owner in [None] + nodes(repo, f, ast.ClassDef):
            body = owner.body if owner else (tree(repo, f).body if tree(repo, f) else [])
            foreign = bool(owner) and any(getattr(b, 'id', getattr(b, 'attr', '')) not in local_classes for b in owner.bases)
            for n in body:
                if not isinstance(n, FUNCS) or words[n.name] > defs[n.name] or n.name.startswith('__'):
                    continue
                if n.name.startswith(tuple(prefixes | local.get(f, set())) or ('\0',)) or n.name.startswith('test') \
                        or FRAMEWORK_NAMES.match(n.name):
                    continue
                if any(getattr(d, 'id', '') not in KNOWN_DECORATORS for d in n.decorator_list):
                    continue
                if owner and re.search(r'[a-z][A-Z]', n.name) or foreign and n.name in LIBRARY_METHODS:
                    continue                                  # přepsaná metoda knihovny (closeEvent), i v přimíchané třídě
                out.append((f, n.lineno, n.name))
    return out
