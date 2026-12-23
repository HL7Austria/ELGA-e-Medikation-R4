"""Gemeinsame Funktionen: IG-Seite lesen, Zitate robust (ohne Leerraum) finden."""
import os, re, html, functools
B = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ROOT = os.path.abspath(os.path.join(B, '..'))
SRC = os.path.join(ROOT, 'output', 'en')
TOK = re.compile(r'(?s)<!--.*?-->|<(script|style)\b.*?</\1\s*>|<[^>]+>|&[#\w]+;|[^<&]|[<&]')
class Page:
    """chars/pos: sichtbare Zeichen ohne Leerraum und ihre Position im HTML."""
    def __init__(s, name):
        s.name = name
        s.src = open(os.path.join(SRC, name), encoding='utf8', newline='').read()
        a = s.src.find('id="segment-content"'); b = s.src.find('id="segment-footer"')
        a = s.src.find('>', a) + 1 if a >= 0 else 0
        b = s.src.rfind('<', 0, b) if b >= 0 else len(s.src)
        ch, pos, txt, svg = [], [], [], 0
        s.svgs = []
        for m in TOK.finditer(s.src, a, b):
            t = m.group()
            if len(t) > 1 and t[0] == '<':
                if re.match(r'<svg\b', t): svg = m.start()
                elif t.startswith('</svg') and svg: s.svgs.append((svg, m.end())); svg = 0
                if re.match(r'</?(p|div|li|tr|h\d|table|br|pre|ul|ol|td|th|text)\b', t): txt.append('\n' if not re.match(r'</?t[dh]', t) else ' | ')
                continue
            u = html.unescape(t); txt.append(u)
            for c in u:
                if not c.isspace() and c not in '\u200b\u00ad': ch.append(c); pos.append((m.start(), m.end()))
        s.norm = ''.join(ch); s.pos = pos
        s.text = re.sub(r'\n\s*\n+', '\n', re.sub(r'[ \t]+', ' ', ''.join(txt)))
    def find(s, quote, nth=1):
        q = ''.join(c for c in quote if not c.isspace() and c not in '\u200b\u00ad'); i = -1
        if not q: return None
        for _ in range(nth):
            i = s.norm.find(q, i + 1)
            if i < 0: return None
        return i, i + len(q)
    def images(s): return re.findall(r'<(?:img|object)\b[^>]*?(?:src|data)="([^"]+)"', s.src)
@functools.lru_cache(None)
def page(name): return Page(name)
