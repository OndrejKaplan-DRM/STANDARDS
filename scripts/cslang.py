"""C#: kód bez řetězců a komentářů, délky a složitost členů, členové, na které nikdo neodkazuje.

Čte jen text (žádný .NET, nic se nesestavuje). Lexer zná doslovné, vkládané i surové řetězce a podmíněný překlad;
rozsahy členů bere ze závorek. Překladač C# hlídá neexistující jména sám, proto tu taková kontrola není.
"""
import collections
import re

from pylang import Fn

Member = collections.namedtuple('Member', 'line name kind mods owner')
STRING_START = re.compile(r'(\$+@?|@\$?)?("+)')
CHAR = re.compile(r"'(?:\\[^\n]{1,9}?|[^'\\\n])'")
DIRECTIVE = re.compile(r'[ \t]*#\s*(\w+)[^\n]*')


def _hide(text):
    return re.sub(r'[^\n]', ' ', text)


def _skip_else(src, i):
    """Konec větve #else/#elif: pozice řádku s odpovídajícím #endif (platí první větev)."""
    depth = 0
    for m in re.finditer(r'^[ \t]*#\s*(if|endif)\b', src[i:], re.M):
        if m.group(1) == 'if':
            depth += 1
        elif depth == 0:
            return i + m.start()
        else:
            depth -= 1
    return len(src)


def _plain_end(src, start, quotes, verbatim):
    """Konec obyčejného, doslovného (@) nebo surového (\"\"\") řetězce; start = první znak obsahu."""
    n = len(src)
    if quotes >= 3 and not verbatim:
        j = src.find('"' * quotes, start)
        return n if j < 0 else j + quotes
    j = start
    while j < n:
        if src[j] == '"':
            if not verbatim:
                return j + 1
            if src[j + 1:j + 2] != '"':
                return j + 1
            j += 1
        elif src[j] == '\\' and not verbatim:
            j += 1
        elif src[j] == '\n' and not verbatim:
            return j
        j += 1
    return n


class _Lexer:
    """Jeden průchod textem. Výrazy uvnitř $"{…}" zůstávají jako kód v kulatých závorkách."""

    def __init__(self, src, keep_strings):
        self.src, self.out, self.stack = src, [], []
        self.hide = (lambda x: x) if keep_strings else _hide
        self.keep = keep_strings

    def run(self):
        src, i, n = self.src, 0, len(self.src)
        while i < n:
            if self.stack and self.stack[-1][0] == 'text':
                i = self.in_text(i)
                continue
            c = src[i]
            if c == '/' and src[i + 1:i + 2] in ('/', '*'):
                j = src.find('\n', i) if src[i + 1] == '/' else src.find('*/', i + 2) + 2
                j = n if j < i + 2 else j
                self.out.append(_hide(src[i:j]))
                i = j
            elif c == '#' and not src[src.rfind('\n', 0, i) + 1:i].strip():
                m = DIRECTIVE.match(src, i)
                j = m.end() if m else i + 1
                if m and m.group(1) in ('else', 'elif'):
                    j = _skip_else(src, j)
                self.out.append(_hide(src[i:j]))
                i = j
            elif c == "'" and CHAR.match(src, i):
                j = CHAR.match(src, i).end()
                self.out.append(self.hide(src[i:j]))
                i = j
            elif c in '"@$' and STRING_START.match(src, i):
                i = self.string(i, STRING_START.match(src, i))
            else:
                i = self.code(i, c)
        return ''.join(self.out)

    def string(self, i, m):
        prefix, quotes = m.group(1) or '', len(m.group(2))
        verbatim = '@' in prefix
        if verbatim or quotes == 2:
            quotes = 1
        start = m.start(2) + quotes
        if '$' not in prefix:
            j = _plain_end(self.src, start, quotes, verbatim)
            self.out.append(self.src[i:j] if self.keep else '"' + _hide(self.src[i + 1:j - 1]) + '"' * (j - i > 1))
            return j
        self.out.append(self.src[i:start] if self.keep else ' ' * (start - i - 1) + '"')
        self.stack.append(['text', verbatim, quotes, prefix.count('$')])
        return start

    def in_text(self, i):
        """Doslovná část vkládaného řetězce: konec, zdvojené závorky, začátek výrazu."""
        src = self.src
        _, verbatim, quotes, dollars = self.stack[-1]
        c = src[i]
        if c == '"' and src.startswith('"' * quotes, i) and not (verbatim and src[i + 1:i + 2] == '"'):
            self.stack.pop()
            self.out.append('"' * quotes if self.keep else '"' + ' ' * (quotes - 1))
            return i + quotes
        if c in '{}':
            run = len(re.match(r'[{}]+', src[i:]).group(0).split('}' if c == '{' else '{')[0])
            opens = run >= dollars if quotes >= 3 else run % 2 == 1
            if c == '{' and opens:
                self.stack.append(['hole', 0, dollars if quotes >= 3 else 1])
                self.out.append(src[i:i + run] if self.keep else ' ' * (run - 1) + '(')
            else:
                self.out.append(self.hide(src[i:i + run]))
            return i + run
        step = 2 if c == '\\' and not verbatim and quotes < 3 or c == '"' and verbatim else 1
        self.out.append(self.hide(src[i:i + step]))
        return i + step

    def code(self, i, c):
        if self.stack:                                   # výraz uvnitř vkládaného řetězce
            hole = self.stack[-1]
            if c in '([{':
                hole[1] += 1
            elif c in ')]}' and hole[1] > 0:
                hole[1] -= 1
            elif c == '}':
                self.stack.pop()
                self.out.append(self.src[i:i + hole[2]] if self.keep else ')' + ' ' * (hole[2] - 1))
                return i + hole[2]
            elif c == ':' and hole[1] == 0 and self.src[i:i + 2] != '::' and self.src[i - 1] != ':':
                j = self.src.find('}', i)                # formát čísla nebo data: {cena:0.00}
                j = len(self.src) if j < 0 else j
                self.out.append(self.hide(self.src[i:j]))
                return j
        self.out.append(c)
        return i + 1


def strip(src, keep_strings=False):
    """Kód bez komentářů a řetězců (keep_strings: jen bez komentářů); konce řádků a délka zůstávají."""
    return _Lexer(src, keep_strings).run()


# ------------------------------------------------------------------ členové a funkce
TOKEN = re.compile(r'[^\W\d]\w*|\d[\w.]*|=>|&&|\|\||\?\?=?|\?\.|::|[=!<>]=|\S')
TYPES = {'class', 'struct', 'interface', 'enum', 'record'}
CONTROL = {'if', 'for', 'foreach', 'while', 'switch', 'using', 'lock', 'fixed', 'catch', 'else', 'do', 'try', 'finally',
           'return', 'throw', 'new', 'await', 'yield', 'checked', 'unchecked', 'unsafe', 'case', 'default'}
MODIFIERS = {'public', 'private', 'protected', 'internal', 'static', 'readonly', 'const', 'override', 'virtual', 'abstract',
             'sealed', 'extern', 'partial', 'async', 'volatile', 'unsafe', 'new', 'event', 'delegate', 'implicit', 'explicit'}
BRANCH = {'if', 'for', 'foreach', 'while', 'case', 'catch', '&&', '||', '??', '??='}
ACCESSORS = {'get', 'set', 'init', 'add', 'remove'}
is_word = re.compile(r'[^\W\d]\w*$').match


class _Scope:
    __slots__ = ('kind', 'par', 'head', 'fn', 'name', 'attrs')

    def __init__(self, kind, fn=None, name='', attrs=''):
        self.kind, self.par, self.head, self.fn, self.name, self.attrs = kind, 0, [], fn, name, attrs


def _without_attributes(head):
    """Hlavička bez [Atributů] na začátku → (hlavička, text atributů)."""
    i, attrs = 0, []
    while i < len(head) and head[i][0] == '[':
        depth = 0
        while i < len(head):
            depth += {'[': 1, ']': -1}.get(head[i][0], 0)
            attrs.append(head[i][0])
            i += 1
            if depth == 0:
                break
    return head[i:], ' '.join(attrs)


def _assigns(words):
    """Je v hlavičce přiřazení mimo závorky? Výchozí hodnota parametru (bool x = false) přiřazení členu není."""
    depth = 0
    for w in words:
        depth += (w in '([') - (w in ')]')
        if w == '=' and depth == 0:
            return True
    return False


def _name_before(words, stop):
    """Jméno před první závorkou (nebo =, konec): přeskočí parametry typu <T>."""
    end = next((i for i, w in enumerate(words) if w in stop), len(words))
    i = end - 1
    if i >= 0 and words[i] == '>':
        depth = 0
        while i >= 0:
            depth += {'>': 1, '<': -1}.get(words[i], 0)
            i -= 1
            if depth == 0:
                break
    return words[i] if i >= 0 and is_word(words[i]) else ''


class _Walker:
    """Projde kód po znacích jazyka a sbírá členy typů a funkce (metody, přístupové části vlastností, lambdy)."""

    def __init__(self, code):
        self.code = code
        self.starts = [m.end() for m in re.finditer(r'\n', code)]
        self.scopes = [_Scope('file')]
        self.fns, self.members = [], []
        self.prev = ''

    def line(self, pos):
        lo, hi = 0, len(self.starts)
        while lo < hi:
            mid = (lo + hi) // 2
            lo, hi = (mid + 1, hi) if self.starts[mid] <= pos else (lo, mid)
        return lo + 1

    def run(self):
        for m in TOKEN.finditer(self.code):
            tok, pos = m.group(0), m.start()
            while self.scopes[-1].kind == 'lambda' and self.ends_lambda(tok):
                self.finish(pos - 1)
            if self.scopes[-1].kind in ('file', 'type'):
                self.outer(tok, pos)
            else:
                self.inner(tok, pos)
            self.prev = tok
        return self

    # --- mimo funkce: jmenné prostory, typy, členové
    def outer(self, tok, pos):
        s = self.scopes[-1]
        if tok in '([':
            s.par += 1
        elif tok in ')]':
            s.par -= 1
        if s.par == 0 and tok == '{':
            return self.open_outer(s, pos)
        if tok == '}':
            if len(self.scopes) > 1:
                self.scopes.pop()
                self.scopes[-1].head = []
            return None
        if s.par == 0 and tok == ';':
            self.declare_field(s)
            s.head = []
            return None
        if s.par == 0 and tok == '=>' and s.kind == 'type':       # člen s výrazem místo těla
            head, _ = _without_attributes(s.head)
            words = [w for w, _ in head]
            name = _name_before(words, {'('} if '(' in words else {'=>'})
            self.declare(head, name, 'metoda' if '(' in words else 'vlastnost', s)
            self.start_fn(name or '?', head[0][1] if head else pos, 'expr')
            s.head = []
            return None
        s.head.append((tok, pos))
        return None

    def open_outer(self, s, pos):
        head, attrs = _without_attributes(s.head)
        words = [w for w, _ in head]
        kind = next((i for i, w in enumerate(words) if w in TYPES and i + 1 < len(words) and is_word(words[i + 1])
                     and words[i + 1] not in ('where', 'new')), None)
        if 'namespace' in words or not words and s.kind == 'file':
            self.scopes.append(_Scope('file'))
        elif kind is not None and '=' not in words[:kind]:
            i = kind + 1
            while words[i] in TYPES:                              # record struct X
                i += 1
            what = 'enum' if words[kind] == 'enum' else 'type'
            bases = ' '.join(words[words.index(':', i):]) if ':' in words[i:] else ''
            self.members.append(Member(self.line(head[kind][1]), words[i], 'typ', set(words[:kind]), s.name))
            self.scopes.append(_Scope(what, name=words[i], attrs=attrs + ' ' + bases + (' interface' if words[kind] == 'interface' else '')))
        elif _assigns(words):                                     # hodnota pole: = new X { … }
            self.scopes.append(_Scope('data'))
            return
        elif '(' in words and words[0] not in ('this',):
            name = _name_before(words, {'('}) or 'operator'
            self.declare(head, name, 'metoda', s, attrs)
            self.start_fn(name, head[0][1], 'body')
        else:
            name = _name_before(words, set())
            self.declare(head, name, 'vlastnost', s, attrs)
            self.scopes.append(_Scope('prop', name=name))
        s.head = []

    def declare(self, head, name, kind, s, attrs=''):
        words = [w for w, _ in head]
        if name and s.kind == 'type':
            mods = {w for w in words if w in MODIFIERS} | ({'atribut'} if attrs and 'DllImport' not in attrs else set())
            line = next((self.line(p) for w, p in head if w == name), 0)
            self.members.append(Member(line, name, kind, mods, s.name + '|' + s.attrs))

    def declare_field(self, s):
        head, attrs = _without_attributes(s.head)
        words = [w for w, _ in head]
        if s.kind != 'type' or len(words) < 2:
            return
        if '(' in words and not _assigns(words):                  # abstract, extern, delegate
            self.declare(head, _name_before(words, {'('}), 'metoda', s, attrs)
            return
        self.declare(head, _name_before(words, {'=', ','}), 'pole', s, attrs)

    # --- uvnitř funkcí
    def start_fn(self, name, pos, body):
        fn = [name, self.line(pos), 1]
        self.fns.append(fn)
        fn.append(None)
        self.scopes.append(_Scope(body, fn=fn))

    def finish(self, pos):
        """Zavře rozsah; když patří funkci, doplní její délku."""
        s = self.scopes.pop()
        if s.fn and s.kind in ('body', 'expr', 'lambda') and s.fn[3] is None:
            s.fn[3] = self.line(pos) - s.fn[1] + 1

    def ends_lambda(self, tok):
        return self.scopes[-1].par == 0 and tok in (',', ')', ']', ';', '}')

    def inner(self, tok, pos):
        s = self.scopes[-1]
        if tok == '{':
            self.open_inner(s, pos)
            return
        if tok == '}':
            self.finish(pos)
            if self.scopes[-1].kind == 'lambda' and self.scopes[-1].par == 0 and not self.scopes[-1].head:
                self.finish(pos)                                  # => { … } skončilo svou závorkou
            return
        if tok in '([':
            s.par += 1
        elif tok in ')]':
            s.par -= 1
        if tok == ';' and s.par == 0:
            if s.kind == 'expr':
                self.finish(pos)
                return
            s.head = []
            return
        if s.fn:
            self.count(s, tok, pos)
        s.head.append((tok, pos))

    def count(self, s, tok, pos):
        if tok in BRANCH:
            s.fn[2] += 1
        elif tok == '?' and self.code[pos - 1:pos].isspace() and self.code[pos + 1:pos + 2].isspace():
            s.fn[2] += 1                                          # podmíněný výraz; „int?“ mezeru před otazníkem nemá
        elif tok == '=>':
            if s.kind == 'arms' and s.par == 0:
                s.fn[2] += self.prev != '_'
            else:
                words = [w for w, _ in s.head]
                local = s.par == 0 and self.prev == ')' and self.is_local_function(words)
                self.start_fn(_name_before(words, {'('}) if local else 'lambda', pos, 'lambda')

    def open_inner(self, s, pos):
        words = [w for w, _ in s.head]
        if s.kind == 'prop':
            if self.prev in ACCESSORS:
                self.start_fn(f'{s.name}.{self.prev}', s.head[-1][1] if s.head else pos, 'body')
            else:
                self.scopes.append(_Scope('data'))
        elif self.prev == 'switch':
            self.scopes.append(_Scope('arms', fn=s.fn))
        elif s.fn and self.prev == ')' and words and words[0] not in CONTROL and self.is_local_function(words):
            self.start_fn(_name_before(words, {'('}), s.head[0][1], 'body')
        else:
            self.scopes.append(_Scope('block', fn=s.fn))
        if s.kind != 'lambda':
            s.head = []

    @staticmethod
    def is_local_function(words):
        """Typ Jméno(parametry): před první závorkou jen typ, modifikátory a jméno."""
        before = words[:words.index('(')] if '(' in words else []
        return len(before) >= 2 and is_word(before[-1]) and not set(before) & {'=', '.', '=>', 'new', 'return', 'await', 'in'}


_CACHE = {}


def parse(repo, f):
    key = (repo.root, f)
    if key not in _CACHE:
        _CACHE[key] = _Walker(strip(repo.text(f))).run()
    return _CACHE[key]


def functions(repo, f):
    """Metody, přístupové části vlastností a lambdy: [Fn(řádků, řádek, jméno, složitost)]."""
    return [Fn(n or 1, line, name, c) for name, line, c, n in parse(repo, f).fns]


KEEP_NAMES = re.compile(r'^(Main|Dispose|Finalize|ToString|Equals|GetHashCode|Clone|operator|this|Test\w*|WndProc)$')


def unused(repo, files, all_files):
    """Členové a typy, jejichž jméno se v žádném jiném místě repa nevyskytuje: [(soubor, řádek, druh jméno)]."""
    words, defs = collections.Counter(), collections.Counter()
    for f in all_files:
        words.update(re.findall(r'[^\W\d]\w*', repo.text(f)))
    types = set()
    for f in all_files:
        if f.endswith('.cs'):
            ms = parse(repo, f).members
            defs.update(m.name for m in ms)
            types |= {m.name for m in ms if m.kind == 'typ'}
    out = []
    for f in files:
        for m in parse(repo, f).members:
            if words[m.name] > defs[m.name] or KEEP_NAMES.match(m.name) or m.mods & {'override', 'atribut', 'partial', 'abstract'}:
                continue
            owner, _, about = m.owner.partition('|')
            if m.name == owner or 'StructLayout' in about or about.endswith(' interface'):
                continue
            foreign = [b for b in re.findall(r'\bI[A-Z]\w+', about) if b not in types]
            if foreign and 'private' not in m.mods and m.kind in ('metoda', 'vlastnost'):
                continue                                          # splňuje cizí rozhraní (IMessageFilter, IComparer)
            out.append((f, m.line, f'{m.kind} {m.name}'))
    return out
