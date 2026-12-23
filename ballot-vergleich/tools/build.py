"""Baut index.html, vorher/, nachher/, gleich/ (unveränderte Seiten, für die Navigation im IG) und gemeinsam/: gerenderter Vergleich „vor dem Ballot“ gegen „nach der Überarbeitung“.
Aufruf: python tools/build.py <output/en des Ballotstands>   (nachher = output/en dieses Repos)
Den Ballotstand erzeugt man mit einem eigenen Checkout von origin/ballot_2026_03 und einem vollen IG-Build."""
import os, re, sys, json, glob, html, shutil, hashlib, difflib, collections, functools, urllib.parse
B = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); ROOT = os.path.dirname(B)
OUT = os.path.join(B, '.bau')     # erst fertig bauen, dann austauschen: das Tool darf währenddessen laufen
VOR, NACH = os.path.abspath(sys.argv[1]), os.path.join(ROOT, 'output', 'en')
J = lambda *p: json.load(open(os.path.join(*p), encoding='utf8'))
D = J(ROOT, 'ballot-review', 'data', 'comments.json'); U = J(B, 'data', 'umsetzung.json')
RES = {r['id']: r for f in glob.glob(os.path.join(ROOT, 'ballot-review', 'data', 'results', '*.json')) for r in J(f)}
HAND = [(int(c), z) for c, L in J(B, 'data', 'zuordnung.json').items() if c.isdigit() for z in L]
RSRC = ('Bundle', 'MedicationRequest', 'MedicationDispense', 'Medication', 'List', 'Parameters', 'Patient', 'Organization', 'Practitioner', 'PractitionerRole', 'Basic', 'OperationOutcome')
# Vom IG Publisher erzeugte Verzeichnisse: über das IG-Menü erreichbar, aber ohne Vergleich
OHNE = ('toc.html', 'copyright.html', 'downloads.html', 'dependencies.html')
def will(n):
    if re.search(r'(\.xml|\.ttl|\.history|\.change\.history|-testing|-mappings|-definitions|-examples)\.html$', n) or n in ('searchform.html', 'qa.html'): return False
    return n.split('-')[0] in RSRC if n.endswith('.json.html') else True
TOK = re.compile(r'(?s)<!--.*?-->|<(script|style)\b.*?</\1\s*>|<svg\b.*?</svg>|<object\b.*?</object>|<[^>]+>|[^<]+|<')
BLOCK = re.compile(r'</?(p|div|li|tr|h\d|table|br|pre|ul|ol|blockquote|details|summary|dt|dd|label)\b', re.I)
# vom IG Publisher erzeugte Verwendungslisten sind keine inhaltliche Änderung
GEN = re.compile(r'Usages:|Usage:|Examples for this|Use this|This \w+ is not used|References$|Examples$|.*\.\.\. Show \d+ more|((Bundle|MedicationRequest|MedicationDispense|Medication|List|Parameters)/\S+[ ,]*(and \d+ more)?)+$')
alnum = lambda s: re.sub(r'[\W_]+', '', s).lower()
@functools.lru_cache(None)
def fhash(p): return hashlib.md5(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else ''
class Page:
    def __init__(s, d, n):
        s.src = open(os.path.join(d, n), encoding='utf8', newline='').read()
        t = re.search(r'<title>(.*?)</title>', s.src, re.S); s.titel = html.unescape(re.sub(r'\s+', ' ', t[1]).split(' - ELGA')[0].split(' - v')[0].strip()) if t else n
        a = s.src.find('id="segment-content"'); a = s.src.find('>', a) + 1 if a >= 0 else 0
        b = s.src.find('id="segment-footer"'); b = s.src.rfind('<', 0, b) if b >= 0 else len(s.src)
        s.blocks, cur, pre, href = [], [], False, ''        # Block = Liste von (Schlüssel, Start, Ende, Text)
        def flush():
            nonlocal cur
            if cur and not GEN.match(' '.join(t[3] for t in cur)): s.blocks.append(cur)
            cur = []
        for m in TOK.finditer(s.src, a, b):
            t = m.group()
            if t.startswith(('<!--', '<script', '<style')): continue
            if t.startswith('<svg') : flush(); cur = [('svg:' + hashlib.md5(re.sub(r'id="[^"]*"', '', t).encode()).hexdigest(), m.start(), m.end(), '')]; flush(); continue
            if re.match(r'<(img|object)\b', t):
                u = re.search(r'(?:src|data)="([^"]*)"', t); u = urllib.parse.unquote(html.unescape(u[1])) if u else ''
                if u.startswith(('data:', 'http')) or not u or re.search(r'(icon|tbl_|cc0)', u): continue
                flush(); cur = [('img:' + u + fhash(os.path.join(d, u)), m.start(), m.end(), '')]; flush(); continue
            if t[0] == '<' and len(t) > 1:
                if t.startswith('<pre'): pre = True
                elif t.startswith('</pre'): pre = False
                if t.startswith('<a '):
                    h = re.search(r'href="([^"]*)"', t); h = h[1] if h else ''
                    href = h if (n[0].islower() or n.startswith(('Sub_', 'Op'))) and '.html' in h and not h.startswith('#') else ''
                elif t.startswith('</a'): href = ''
                if BLOCK.match(t): flush()
                continue
            for w in re.finditer(r'\n|[^\s]+', t):
                if w.group() == '\n':
                    if pre: flush()
                    continue
                x = html.unescape(w.group()).replace('\u200b', '').replace('\u00ad', '')
                if x.strip(): cur.append((x + ('→' + href if href else ''), m.start() + w.start(), m.start() + w.end(), x))
        flush(); s.keys = [' '.join(t[0] for t in b) for b in s.blocks]
        s.norm, s.nb, s.nt = '', [], []     # je Zeichen: Block und Token
        for i, b in enumerate(s.blocks):
            for w, t in enumerate(b): s.norm += re.sub(r'\s', '', t[3]); s.nb += [i] * (len(s.norm) - len(s.nb)); s.nt += [(i, w)] * (len(s.norm) - len(s.nt))
    def find(s, q, nth=1, token=False):
        q = re.sub(r'[\s\u200b\u00ad]', '', q); i = -1
        for _ in range(nth):
            i = s.norm.find(q, i + 1)
            if i < 0: return set()
        return set((s.nt if token else s.nb)[i:i + len(q)]) if q else set()
def einfuegung(a, b):
    """Token-Nummern beider Seiten, an denen die erste Änderung beginnt."""
    return next(((i, k) for o, i, j, k, l in difflib.SequenceMatcher(None, [t[0] for t in a], [t[0] for t in b], False).get_opcodes() if o != 'equal'), (0, 0)) if len(a) * len(b) <= 3e6 else (0, 0)
def words(a, b):
    """Geänderte Token-Nummern beider Seiten; kurze gleiche Reste zwischen Änderungen werden mitmarkiert."""
    if not a or not b or len(a) * len(b) > 3e6: return set(range(len(a))), set(range(len(b)))
    m = difflib.SequenceMatcher(None, [t[0] for t in a], [t[0] for t in b], False)
    if m.ratio() < .35: return set(range(len(a))), set(range(len(b)))
    x, y = set(), set()
    O = m.get_opcodes()
    for z, (o, i, j, k, l) in enumerate(O):
        if o != 'equal' or 0 < z < len(O) - 1 and j - i <= 2: x |= set(range(i, j)); y |= set(range(k, l))
    return x, y
def diff(p, q):
    H = []
    for o, i, j, k, l in difflib.SequenceMatcher(None, p.keys, q.keys, False).get_opcodes():
        if o == 'equal': continue
        if o == 'replace':      # Blöcke einander zuordnen, damit jede Stelle für sich steht
            n = k
            for a in range(i, j):
                best = max(((difflib.SequenceMatcher(None, p.keys[a].split(), q.keys[c].split(), False).ratio(), -c) for c in range(n, min(l, n + 12))), default=(0, 0)) if (j - i) * (l - k) < 6000 else (0, 0)
                if best[0] >= .5:
                    c = -best[1]
                    if c > n: H.append((a, a, n, c))
                    H.append((a, a + 1, c, c + 1)); n = c + 1
                else: H.append((a, a + 1, n, n))
            if n < l: H.append((j, j, n, l))
        else: H.append((i, j, k, l))
    M = []                      # reine Löschungen bzw. Einfügungen direkt nebeneinander zusammenfassen
    for h in H:
        if M and M[-1][1] == h[0] and M[-1][3] == h[2] and not (M[-1][1] - M[-1][0] and M[-1][3] - M[-1][2]) and not (h[1] - h[0] and h[3] - h[2]): M[-1] = (M[-1][0], h[1], M[-1][2], h[3])
        else: M.append(h)
    return M
FILES = {}
def seiten_von(datei):
    n = os.path.basename(datei)
    if n.endswith('.md'):
        r = {re.sub(r'(-intro|-notes)?\.md$', '.html', n)}
        for f in glob.glob(os.path.join(ROOT, 'input', 'pagecontent', '*.md')):
            if re.search(r'include(_relative)?\s+' + re.escape(n), open(f, encoding='utf8').read()): r.add(re.sub(r'(-intro|-notes)?\.md$', '.html', os.path.basename(f)))
        return r
def zeilen(t):
    t = re.sub(r'\]\([^)]*\)|\{[^}]*\}', ' ', t); L = t.split('\n') + re.findall(r'"([^"\n]{6,})"', t)
    return [x for x in {alnum(re.sub(r'<[^>]+>', ' ', l)) for l in L} if len(x) >= 10]
AEND = [(i, seiten_von(a['datei']), zeilen(a.get('vorher') or ''), zeilen(a.get('nachher') or '')) for i, r in RES.items() if U[str(i)]['status'] != 'nicht' for a in r['loesung'].get('aenderungen') or []]
def passt(neu, block, L):
    """Gehört die Änderung zu einer dokumentierten Änderung? Geänderter Text muss vorkommen und die Umgebung passen."""
    return len(neu) >= 2 and any(neu in z and (z in block or block in z or difflib.SequenceMatcher(None, z, block, False).find_longest_match(0, len(z), 0, len(block))[2] >= 25) for z in L)
INJ = '''<style>#segment-footer{display:none!important}body{overflow-x:auto}
.vv{background:#ffc9c2!important;color:#5c0f08!important;border-radius:2px;cursor:pointer}.vn{background:#b7ebc3!important;color:#0b3d1a!important;border-radius:2px;cursor:pointer}
.vb{display:block;border:4px solid #d9574a;border-radius:4px;background:none!important;cursor:pointer}.vn.vb{border-color:#2e9e4f}
.vsel{outline:3px solid #0b57d0;outline-offset:2px}.va{display:inline-block;width:0;height:0}.va.vsel{width:16px;height:12px;outline:0;border-top:3px solid #0b57d0}
.vk{display:inline-block;white-space:nowrap;font:bold 11px/1.4 sans-serif!important;background:#6b5200;color:#fff;border:1px solid #6b5200;border-radius:3px;padding:0 4px;margin:0 3px 0 0;cursor:pointer;text-decoration:none;text-indent:0;vertical-align:baseline}.vk::before{content:"#" attr(data-k)}
.vk.vl{background:#fff;color:#6b5200}.vk.vo{background:#e3e6ea;color:#46515f;border:1px dashed #7b8797}.vk.vakt{background:#0b57d0;color:#fff;border-color:#0b57d0}</style>
<script>window.Prism={manual:true};(function(){var lock=0,T;function all(k){return document.querySelectorAll('[data-h="'+k+'"]')}
function offen(t){for(var p=t.parentElement;p;p=p.parentElement){var q=p.querySelector(':scope>input[type=radio]');if(q)q.checked=true;if(p.tagName==='DETAILS')p.open=true;if(p.id&&getComputedStyle(p).display==='none'){var l=document.querySelector('a[href$="#'+p.id+'"]');if(l)l.click()}}}
function go(k){document.querySelectorAll('.vsel').forEach(function(e){e.classList.remove('vsel')});var L=all(k);if(!L.length)return;L.forEach(function(e){if(!e.classList.contains('va')||L.length===1)e.classList.add('vsel')});offen(L[0]);lock=Date.now()+700;setTimeout(function(){var e=L[1]||L[0],b=e.getBoundingClientRect();lock=Date.now()+400;e.scrollIntoView({block:b.height>innerHeight-80?'start':'center',inline:'nearest'})},80)}
function A(){var r=[];document.querySelectorAll('.va').forEach(function(e){if(e.offsetParent)r.push([+e.dataset.h,e.getBoundingClientRect().top+scrollY])});return r}
addEventListener('scroll',function(){if(Date.now()<lock)return;clearTimeout(T);T=setTimeout(function(){var a=A(),y=scrollY+innerHeight/2,p=[-1,0],n=[-2,document.documentElement.scrollHeight];a.forEach(function(x){if(x[1]<=y&&x[1]>=p[1])p=x;else if(x[1]>y&&x[1]<n[1])n=x});parent.postMessage({vs:[p[0],n[0],(y-p[1])/Math.max(1,n[1]-p[1])]},'*')},15)});
addEventListener('message',function(e){if(e.source!==parent||!e.data)return;if('k' in e.data)document.querySelectorAll('.vk').forEach(function(x){x.classList.toggle('vakt',+x.dataset.k===e.data.k)});if(e.data.go!=null)go(e.data.go);if(e.data.anker)anker(e.data.anker);if(e.data.vs){var s=e.data.vs,a=A(),f=function(k,d){if(k<0)return d;var z=a.find(function(x){return x[0]===k});return z?z[1]:null},p=f(s[0],0),n=f(s[1],document.documentElement.scrollHeight);if(p==null||n==null)return;lock=Date.now()+150;scrollTo(0,p+(n-p)*s[2]-innerHeight/2)}});
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.vk');if(b){e.preventDefault();e.stopPropagation();parent.postMessage({k:+b.dataset.k,s:b.dataset.s?+b.dataset.s:null},'*');return}var m=e.target.closest&&e.target.closest('[data-h]'),l=e.target.closest&&e.target.closest('a[href]');var u=l?l.getAttribute('href'):'#';if(/^([a-z]+:|[/][/])/i.test(u)){l.target='_blank';l.rel='noopener';e.stopPropagation()}else if(u&&u[0]!=='#'){e.preventDefault();e.stopPropagation();parent.postMessage({link:decodeURIComponent(u.split('#')[0].split('?')[0].split('/').pop()),anker:decodeURIComponent(u.split('#')[1]||'')},'*')}else if(m){e.preventDefault();e.stopPropagation();parent.postMessage({h:+m.dataset.h},'*')}},true);
function anker(k){var t=document.getElementById(k)||document.getElementsByName(k)[0];if(!t)return;offen(t);lock=Date.now()+700;setTimeout(function(){lock=Date.now()+400;t.scrollIntoView();var y=t.getBoundingClientRect().top+scrollY-5,n=A().filter(function(x){return x[1]>=y}).sort(function(a,b){return a[1]-b[1]})[0];if(n)parent.postMessage({nah:n[0]},'*')},80)}
addEventListener('load',function(){parent.postMessage({ready:1},'*')})})();</script>'''
ORDNER = ('vorher', 'nachher', 'gleich', 'gemeinsam')
def main():
    shutil.rmtree(OUT, ignore_errors=True)
    for d in ORDNER: os.makedirs(os.path.join(OUT, d))
    alle = lambda d: {os.path.basename(f) for f in glob.glob(os.path.join(d, '*.html')) if will(os.path.basename(f))}
    a, b = alle(VOR), alle(NACH); S = []
    for n in sorted(a | b):
        p = Page(VOR, n) if n in a else None; q = Page(NACH, n) if n in b else None
        if p and q and (p.keys == q.keys or n in OHNE): S.append(dict(n=n, t=q.titel, art='', u=2 if n in OHNE else 1, h=[], pq=(p if n in OHNE else None, q))); continue
        if not (p and q): S.append(dict(n=n, t=(q or p).titel, art='neu' if q else 'weg', h=[], pq=(p, q))); continue
        hs = diff(p, q); treffer = collections.defaultdict(set); offen = []
        for i, r in RES.items():
            if U[str(i)]['status'] == 'nicht':     # nicht umgesetzt, zitiert aber evtl. genau eine geänderte Stelle
                offen += [(i, p.find(s['zitat'], s.get('nth', 1) or 1, True)) for s in r['stellen'] if s['seite'] == n and s.get('zitat')]
                continue
            for s in r['stellen']:
                if s['seite'] == n and s.get('zitat'):
                    for x in p.find(s['zitat'], s.get('nth', 1) or 1): treffer[x].add(i)
                if s['seite'] == n and s.get('bild'):
                    for x, k in enumerate(p.keys):
                        if k.startswith('img:' + s['bild']) : treffer[x].add(i)
        out = []
        for h in hs:
            i, j, k, l = h; ta = [t for x in p.blocks[i:j] for t in x]; tb = [t for x in q.blocks[k:l] for t in x]; x, y = words(ta, tb)
            zu = set()
            for z in range(i, j): zu |= treffer[z]
            na = alnum(' '.join(t[3] for w, t in enumerate(tb) if w in y)); va = alnum(' '.join(t[3] for w, t in enumerate(ta) if w in x)); ga = alnum(' '.join(t[3] for t in ta)); gb = alnum(' '.join(t[3] for t in tb))
            for c, pg, Lv, Ln in AEND:
                if pg is not None and n not in pg: continue
                if na and passt(na, gb, Ln) and (not va or any(va in z for z in Lv)) or not na and va and passt(va, ga, Lv): zu.add(c)
            for c, z in HAND:
                if re.fullmatch(z['seite'], n) and not z.get('neu') and (alnum(z['text']) in gb if z.get('text') else any(t[0].startswith(z['bild']) for t in ta + tb)): zu.add(c)
            zu |= {i for i, u in ((int(k), u) for k, u in U.items()) if u.get('haupt') in zu and u['status'] != 'nicht'}
            kurz = lambda T, m: re.sub(r'\s*…(\s*…)*\s*', ' … ', ' '.join((t[3] or '[Abbildung]') if w in m else '…' for w, t in enumerate(T))).strip(' …')[:170]
            wo = [(z, w) for z in range(i, j) for w in range(len(p.blocks[z]))]; wo = {wo[w] for w in x}
            out.append(dict(c=sorted(zu), x=sorted({c for c, m in offen if m & wo} - zu), v=kurz(ta, x), n=kurz(tb, y), _=(h, ta, tb, x, y)))
        S.append(dict(n=n, t=q.titel, art='', h=out, pq=(p, q)))
    for s in S: s['c'] = sorted({c for c, z in HAND if s['art'] and z.get('neu') and re.fullmatch(z['seite'], s['n'])})
    def schilder(ks, offen, k, leer):
        """Nummern aller Kommentare zur Stelle, wie in ballot-review vor der markierten Stelle."""
        t = lambda c, o: '. '.join(filter(None, [f'Kommentar #{c}', leer, 'Betrifft diese Stelle, wurde aber nicht umgesetzt' if o else '']))
        return ''.join(f'<span class="vk{" vl" if leer else ""}{" vo" if o else ""}" data-k="{c}" data-s="{k}" title="{t(c, o)}"></span>' for o, L in ((0, ks), (1, offen)) for c in L)
    def schreibe(s, seite, d):
        p = s['pq'][seite]; o = 'gleich' if s.get('u') == 1 else 'vorher' if seite == 0 else 'nachher'
        if not p: return
        ins = []
        for k, h in enumerate(s['h']):
            (i, j, x, y), T, M = h['_'][0], h['_'][1 + seite], h['_'][3 + seite]
            pos = T[0][1] if T else (p.blocks[(i, x)[seite]][0][1] if (i, x)[seite] < len(p.blocks) else p.blocks[-1][-1][2])
            ins.append((pos, 0, pos, f'<span class="va" data-h="{k}"></span>', '')); r = []
            leer = not M; e = min(M) if M else einfuegung(h['_'][1], h['_'][2])[seite] if T else 0
            if T: pos = T[e][1] if e < len(T) else T[-1][2]
            ins.append((pos, 0.5, pos, schilder(h['c'], h['x'], k, ('Hier wurde etwas ergänzt', 'Hier wurde etwas entfernt')[seite] if leer else ''), ''))
            for w in sorted(M):
                t = T[w]
                if r and w == r[-1][2] + 1 and '<' not in p.src[r[-1][1]:t[1]]: r[-1][1] = t[2]; r[-1][2] = w
                else: r.append([t[1], t[2], w, T[w][0][:4] in ('svg:', 'img:')])
            c = 'vv' if seite == 0 else 'vn'
            for a0, b0, _, bl in r: ins.append((a0, 1, b0, f'<{"div" if bl else "mark"} class="{c}{" vb" if bl else ""}" data-h="{k}">', f'</{"div" if bl else "mark"}>'))
        if s['c'] and p.blocks: ins.append((p.blocks[0][0][1], 0, p.blocks[0][0][1], schilder(s['c'], [], '', ''), ''))
        out, last = [], 0
        for a0, _, b0, op, cl in sorted(ins): out += [p.src[last:a0], op, p.src[a0:b0], cl]; last = b0
        t = ''.join(out) + p.src[last:]
        def pfad(u):
            f = urllib.parse.unquote(html.unescape(u.split('#')[0].split('?')[0])); q0 = os.path.join(d, f)
            if not f or re.match(r'(\w+:|//|#|\.\.)', u) or not re.search(r'\.(css|js|png|gif|svg|jpg|ico|bmp|woff2?)$', f) or not os.path.isfile(q0): return u
            gl = f.startswith('assets/') or fhash(os.path.join(VOR, f)) == fhash(os.path.join(NACH, f)); z = os.path.join(OUT, 'gemeinsam' if gl else o, f)
            if not os.path.exists(z): os.makedirs(os.path.dirname(z), exist_ok=True); shutil.copy2(q0, z)
            return ('../gemeinsam/' if gl else '') + u
        t = re.sub(r'\b(href|src|data)="([^"]*)"', lambda m: f'{m[1]}="{pfad(m[2])}"', t)
        t = re.sub(r'url\((&quot;|[\'"]?)([^)\'"&]+)\1\)', lambda m: f'url({m[1]}{pfad(m[2])}{m[1]})', t)
        open(os.path.join(OUT, o, s['n']), 'w', encoding='utf8', newline='').write(t.replace('</head>', INJ + '</head>', 1))
    shutil.copytree(os.path.join(NACH, 'assets'), os.path.join(OUT, 'gemeinsam', 'assets'))
    for f in glob.glob(os.path.join(NACH, '*.css')) + glob.glob(os.path.join(NACH, '*.js')): shutil.copy2(f, os.path.join(OUT, 'gemeinsam'))
    for s in S: schreibe(s, 0, VOR); schreibe(s, 1, NACH)
    for s in S:
        del s['pq']
        for h in s['h']: del h['_']
    data = json.dumps(dict(k=D['kommentare'], g=D['gruppen'], u=U, s=S), ensure_ascii=False).replace('</', '<\\/').replace('\u2028', ' ')
    for d in ORDNER:
        shutil.copytree(os.path.join(OUT, d), os.path.join(B, d), dirs_exist_ok=True)
        for w, _, F in os.walk(os.path.join(B, d)):
            for f in F:
                if not os.path.exists(os.path.join(OUT, os.path.relpath(w, B), f)): os.remove(os.path.join(w, f))
    shutil.rmtree(OUT)
    open(os.path.join(B, 'index.html'), 'w', encoding='utf8', newline='\n').write(open(os.path.join(B, 'tools', 'template.html'), encoding='utf8').read().replace('/*DATA*/null', data))
    mit = {c for s in S for h in s['h'] for c in h['c']} | {c for s in S for c in s['c']}
    hz = sum(len(s['h']) for s in S); ohne = sum(not h['c'] for s in S for h in s['h'])
    print(sum(not s.get('u') for s in S), 'geänderte und', sum(bool(s.get('u')) for s in S), 'weitere Seiten,', hz, 'Stellen, davon ohne Kommentar', ohne)
    print('Geänderte Kommentare ohne Stelle:', [i for i in sorted(RES) if U[str(i)]['status'] != 'nicht' and i not in mit])
if __name__ == '__main__': main()
