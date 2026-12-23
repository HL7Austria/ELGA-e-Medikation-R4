"""Liest und schreibt einzelne Spalten der Reconciliation-Excel direkt im XML (nur Python-Standardbibliothek).
Alles andere in der Datei (Formate, Pivot, Kommentare, Gültigkeitsprüfungen) bleibt dadurch unverändert."""
import re, os, zipfile, posixpath, uuid, tempfile, html
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape
BLATT, KOPF = '4) Kommentare', 2
def nr(b):
    n = 0
    for c in b: n = n * 26 + ord(c) - 64
    return n
def bst(n):
    s = ''
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s
klar = lambda t: html.unescape(re.sub(r'_x000D_', '', t)).replace('\r\n', '\n').replace('\r', '\n')
def text(x): return klar(''.join(re.findall(r'<t(?:\s[^>]*)?>(.*?)</t>', re.sub(r'<rPh\b.*?</rPh>', '', x, flags=re.S), re.S)))
ZEILE = re.compile(r'<row\b([^>]*?)(?:/>|>(.*?)</row>)', re.S)
ZELLE = re.compile(r'<c\b([^>]*?)(?:/>|>(.*?)</c>)', re.S)
class Mappe:
    def __init__(s, pfad):
        s.pfad = pfad; s.zeit = os.stat(pfad).st_mtime_ns
        with zipfile.ZipFile(pfad) as z: s.info = z.infolist(); s.f = {i.filename: z.read(i) for i in s.info}
        wb = s.f['xl/workbook.xml'].decode('utf8')
        rid = next(re.search(r'\br:id="([^"]+)"', m)[1] for m in re.findall(r'<sheet\b[^>]*>', wb) if klar(re.search(r'\bname="([^"]*)"', m)[1]) == BLATT)
        s.blatt = s.rel('xl/workbook.xml', lambda t: f'Id="{rid}"' in t); s.tab = s.rel(s.blatt, lambda t: '/table"' in t)
        s.x = s.f[s.blatt].decode('utf8'); s.t = s.f[s.tab].decode('utf8')
        s.ss = [text(m) for m in re.findall(r'<si>(.*?)</si>|<si/>', s.f.get('xl/sharedStrings.xml', b'').decode('utf8'), re.S)]
        s.zeilen = {int(re.search(r'\br="(\d+)"', m[1])[1]): m[2] or '' for m in ZEILE.finditer(s.x)}
        s.kopf = {v: k for k, v in s.zellen(KOPF).items() if v}
        idsp = s.kopf['#ID']; s.ids = {}
        for r in s.zeilen:
            v = s.zellen(r).get(idsp) if r > KOPF else None
            if v and re.fullmatch(r'\d+(\.0+)?', v): s.ids[int(float(v))] = r
    def rel(s, teil, ok):
        d, n = posixpath.split(teil)
        for t in re.findall(r'<Relationship\b[^>]*>', s.f[f'{d}/_rels/{n}.rels'].decode('utf8')):
            if ok(t):
                z = re.search(r'Target="([^"]+)"', t)[1]
                return z.lstrip('/') if z[0] == '/' else posixpath.normpath(posixpath.join(d, z))
        raise ValueError('Beziehung fehlt in ' + teil)
    def zellen(s, r):
        o = {}
        for m in ZELLE.finditer(s.zeilen.get(r, '')):
            k = nr(re.search(r'\br="([A-Z]+)', m[1])[1]); i = m[2] or ''; v = re.search(r'<v>(.*?)</v>', i, re.S)
            o[k] = text(i) if 't="inlineStr"' in m[1] else '' if not v else s.ss[int(v[1])] if 't="s"' in m[1] else klar(v[1])
        return o
    def spalte(s, name):
        k = s.kopf.get(name); return {} if k is None else {i: s.zellen(r).get(k, '') for i, r in s.ids.items()}
    def setze(s, r, k, wert, stil=None):
        """Zelle setzen; ein vorhandenes Format bleibt."""
        ref = bst(k) + str(r); neu = None; b = s.zeilen[r]; alt = next((m for m in ZELLE.finditer(b) if re.search(rf'\br="{ref}"', m[1])), None)
        if alt: q = re.search(r'\bs="(\d+)"', alt[1]); stil = q[1] if q else stil
        w = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]', '', wert).replace('\r\n', '\n').replace('\r', '\n')
        if len(w) > 32767: raise ValueError('Text zu lang für eine Excel-Zelle')
        a = f'<c r="{ref}"' + (f' s="{stil}"' if stil is not None else '')
        neu = a + (f' t="inlineStr"><is><t xml:space="preserve">{escape(w)}</t></is></c>' if w else '/>')
        if alt: b = b[:alt.start()] + neu + b[alt.end():]
        else:
            p = next((m.start() for m in ZELLE.finditer(b) if nr(re.search(r'\br="([A-Z]+)', m[1])[1]) > k), len(b)); b = b[:p] + neu + b[p:]
        s.zeilen[r] = b
    def neue_spalte(s, name, breite=50, werte=None):
        """Spalte rechts an die Tabelle anfügen; Format wie die bisher letzte Spalte."""
        a, z, e = re.search(r'<table\b[^>]*\bref="([A-Z]+\d+):([A-Z]+)(\d+)"', s.t).groups(); k = nr(z) + 1; e = int(e)
        if any(s.zellen(r).get(k) for r in s.zeilen): raise ValueError(f'Spalte {bst(k)} neben der Tabelle ist nicht leer')
        stil = lambda r: next((q[1] for m in ZELLE.finditer(s.zeilen[r]) if re.search(rf'\br="{z}{r}"', m[1]) and (q := re.search(r'\bs="(\d+)"', m[1]))), None)
        s.setze(KOPF, k, name, stil(KOPF)); s.kopf[name] = k; rev = {r: i for i, r in s.ids.items()}
        for r in sorted(s.zeilen):
            if KOPF < r <= e: s.setze(r, k, (werte or {}).get(rev.get(r), ''), stil(r))
        s.t = s.t.replace(f'ref="{a}:{z}{e}"', f'ref="{a}:{bst(k)}{e}"')
        L = re.findall(r'<tableColumn\b[^>]*?/>|<tableColumn\b.*?</tableColumn>', s.t, re.S); n = max(int(re.search(r'\bid="(\d+)"', c)[1]) for c in L) + 1
        dx = re.search(r'\bdataDxfId="\d+"', L[-1]); uid = f' xr3:uid="{{{str(uuid.uuid4()).upper()}}}"' if 'xmlns:xr3=' in s.t else ''
        s.t = s.t.replace('</tableColumns>', f'<tableColumn id="{n}"{uid} name="{escape(name, {chr(34): "&quot;"})}"{" " + dx[0] if dx else ""}/></tableColumns>')
        s.t = re.sub(r'<tableColumns count="\d+"', f'<tableColumns count="{len(L) + 1}"', s.t)
        def cols(m):                                # Breite nur für diese Spalte setzen, Bereiche dafür teilen
            o = []
            for c in re.findall(r'<col\b[^>]*/>', m[0]):
                x, y = (int(re.search(rf'\b{n}="(\d+)"', c)[1]) for n in ('min', 'max')); f = lambda i, j, c=c: re.sub(r'\bmax="\d+"', f'max="{j}"', re.sub(r'\bmin="\d+"', f'min="{i}"', c))
                if x <= k <= y:
                    if x < k: o.append(f(x, k - 1))
                    if k < y: o.append(f(k + 1, y))
                else: o.append(c)
            o.append(f'<col min="{k}" max="{k}" width="{breite}" customWidth="1"/>')
            return '<cols>' + ''.join(sorted(o, key=lambda c: int(re.search(r'\bmin="(\d+)"', c)[1]))) + '</cols>'
        s.x = re.sub(r'<cols>.*?</cols>', cols, s.x, count=1, flags=re.S)
        s.x = re.sub(r'(<dimension ref="[A-Z]+\d+:)([A-Z]+)', lambda m: m[1] + bst(max(k, nr(m[2]))), s.x, count=1)
    def speichere(s):
        def zeile(m):
            r = int(re.search(r'\br="(\d+)"', m[1])[1]); return '<row' + re.sub(r'\s+spans="[^"]*"', '', m[1]).rstrip() + '>' + s.zeilen[r] + '</row>' if s.zeilen[r] != (m[2] or '') else m[0]
        s.f[s.blatt] = ZEILE.sub(zeile, s.x).encode('utf8'); s.f[s.tab] = s.t.encode('utf8')
        for t in (s.blatt, s.tab): ET.fromstring(s.f[t])
        with open(s.pfad, 'r+b'): pass              # PermissionError, solange Excel die Datei geöffnet hat
        if os.stat(s.pfad).st_mtime_ns != s.zeit: raise BlockingIOError('Datei wurde inzwischen geändert')
        fd, tmp = tempfile.mkstemp(suffix='.tmp', dir=os.path.dirname(s.pfad))
        try:
            with os.fdopen(fd, 'wb') as h, zipfile.ZipFile(h, 'w', zipfile.ZIP_DEFLATED) as z:
                for i in s.info: z.writestr(i, s.f[i.filename], zipfile.ZIP_DEFLATED)
            os.replace(tmp, s.pfad)
        finally:
            if os.path.exists(tmp): os.remove(tmp)
