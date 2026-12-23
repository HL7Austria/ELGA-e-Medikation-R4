"""Baut ballot-review/index.html und ig/ (markierte Kopien aus output/en). Bricht bei ungültigen Ergebnissen ab."""
import os, re, json, glob, shutil, html, sys, urllib.parse, collections
import iglib, validate
B, SRC, IG = iglib.B, iglib.SRC, os.path.join(iglib.B, 'ig')
D = json.load(open(os.path.join(B, 'data', 'comments.json'), encoding='utf8'))
names = [os.path.basename(f)[:-5] for f in sorted(glob.glob(os.path.join(B, 'data', 'results', '*.json')))]
if sum((validate.check(n) for n in names), []) and '--force' not in sys.argv: sys.exit('Abbruch: Ergebnisse ungültig')
RES = {}
for n in names:
    for r in json.load(open(os.path.join(B, 'data', 'results', n + '.json'), encoding='utf8')): r['paket'] = n; RES[r['id']] = r
bad = {i for i, r in RES.items() if r['fehlerstatus'] != 'korrekt'}
P = collections.defaultdict(list)
for i, r in sorted(RES.items()):
    for k, s in enumerate(r['stellen']): s['anker'] = f'bc-{i}-{k}'; P[s['seite']].append((i, s))
# Assets
os.makedirs(IG, exist_ok=True)
for f in glob.glob(os.path.join(IG, '*.html')): os.remove(f)
for d in ('assets', 'plantuml'): shutil.copytree(os.path.join(SRC, d), os.path.join(IG, d), dirs_exist_ok=True)
for f in os.listdir(SRC):
    if re.search(r'\.(css|js|png|gif|svg|jpg|bmp)$', f): shutil.copy2(os.path.join(SRC, f), os.path.join(IG, f))
INJ = '''<style>#segment-header,#segment-navbar{display:none!important}
.bc{background:#ffe27a!important;color:#111!important;box-shadow:0 0 0 2px #ffe27a;cursor:pointer;border-radius:2px}
.bc.err{background:#ffb8b0!important;box-shadow:0 0 0 2px #ffb8b0;text-decoration:underline wavy #b3261e 1px}
.bc[data-l]::before{content:attr(data-l);font:bold 11px/1.4 sans-serif;background:#6b5200;color:#fff;border-radius:3px;padding:1px 4px;margin-right:4px;text-decoration:none;display:inline-block}
.bc.err[data-l]::before{background:#b3261e}
.bc.sel{outline:3px solid #0b57d0;outline-offset:2px}
.bcimg{display:inline-block;background:none!important;border:5px solid #e0b400;box-shadow:none;max-width:100%}.bcimg.err{border-color:#b3261e}
tspan.bc{fill:#7a1fa2;font-weight:bold}</style>
<script>window.Prism={manual:true};(function(){function go(a){var id=a.split('-')[1];document.querySelectorAll('.bc').forEach(function(e){e.classList.toggle('sel',(' '+e.dataset.a+' ').indexOf(' '+a+' ')>=0)});
var t=document.querySelector('.bc.sel');if(!t)return;for(var p=t.parentElement;p;p=p.parentElement){var q=p.querySelector(':scope>input[type=radio]');if(q)q.checked=true;if(p.tagName==='DETAILS')p.open=true;if(p.id&&getComputedStyle(p).display==='none'){var l=document.querySelector('a[href$="#'+p.id+'"]');if(l)l.click()}}
setTimeout(function(){t.scrollIntoView({block:'center'})},60)}
window.addEventListener('message',function(e){if(e.source===parent&&e.data&&e.data.bcgo)go(e.data.bcgo)});
document.addEventListener('click',function(e){var m=e.target.closest&&e.target.closest('.bc');if(m){e.preventDefault();e.stopPropagation();parent.postMessage({bcids:m.dataset.i.split(' ').map(Number),bca:m.dataset.a.split(' ')},'*')}},true);
window.addEventListener('load',function(){parent.postMessage({bcready:decodeURIComponent(location.pathname.split('/').pop())},'*')})})();</script>'''
def attrs(L, first, img=False):
    ids = sorted({i for i, _ in L}); e = any(i in bad for i in ids)
    lab = f' data-l="{" ".join(("⚠" if i in bad else "") + "#" + str(i) for i in first)}"' if first else ''
    return f'class="bc{" err" if e else ""}{" bcimg" if img else ""}" data-i="{" ".join(map(str, ids))}" data-a="{" ".join(a for _, a in L)}"{lab}'
marks = 0
for name, L in P.items():
    p = iglib.page(name); at = collections.defaultdict(list); start = collections.defaultdict(list); ins = []
    for i, s in L:
        if s.get('bild'): continue
        a, b = p.find(s['zitat'], s.get('nth', 1))
        for c in range(a, b): at[c].append((i, s['anker']))
        start[a].append(i)
    # Zusammenhängende Zeichen im selben Textknoten mit gleicher Kommentarmenge = ein <mark>
    runs = []
    for c in sorted(at):
        s0, e0 = p.pos[c]
        if runs and c == runs[-1][3] + 1 and at[c] == runs[-1][2] and c not in start and '<' not in p.src[runs[-1][1]:s0]:
            runs[-1][1] = e0; runs[-1][3] = c
        else: runs.append([s0, e0, at[c], c, start.get(c)])
    for s0, e0, A, _, st in runs:
        tag = 'tspan' if any(x <= s0 < y for x, y in p.svgs) else 'mark'
        ins.append((s0, e0, f'<{tag} {attrs(A, st)}>', f'</{tag}>'))
    imgs = collections.defaultdict(list)
    for i, s in L:
        if s.get('bild'): imgs[s['bild']].append((i, s['anker']))
    for b, A in imgs.items():
        m = re.search(r'<(img|object)\b[^>]*?(?:src|data)="' + re.escape(b) + r'"[^>]*>(?:(?<=/>)|(?:(?!</?\1).)*</object>|)', p.src, re.S)
        ins.append((m.start(), m.end(), f'<span {attrs(A, sorted({i for i, _ in A}), True)}>', '</span>'))
    out, last = [], 0
    for s0, e0, o, c in sorted(ins): out += [p.src[last:s0], o, p.src[s0:e0], c]; last = e0
    h = ''.join(out) + p.src[last:]; marks += len(ins)
    def link(m):
        u = m.group(2)
        f = urllib.parse.unquote(html.unescape(u.split('#')[0].split('?')[0]))
        if re.match(r'(https?:|mailto:|data:|javascript:|#)', u) or not f:
            loc = u.rsplit('/', 1)[-1]
            return f'src="{loc}"' if m.group(1) == 'src' and u.startswith('http') and os.path.exists(os.path.join(IG, loc)) else m.group()
        return m.group() if f in P or (not f.endswith('.html') and os.path.exists(os.path.join(IG, f))) else f'{m.group(1)}="../../output/en/{u}"'
    h = re.sub(r'\b(href|src)=["\']([^"\']*)["\']', link, h).replace('</head>', INJ + '</head>', 1)
    open(os.path.join(IG, name), 'w', encoding='utf8', newline='').write(h)
DUP = json.load(open(os.path.join(B, 'data', 'widerspruch_dubletten.json'), encoding='utf8'))
for h, L in DUP.items():
    i, k = map(int, h.split('.')); RES[i]['ig_widersprueche'][k]['auch'] = sorted({int(x.split('.')[0]) for x in L} - {i})
    for x in L: j, m = map(int, x.split('.')); RES[j]['ig_widersprueche'][m]['haupt'] = i
data = json.dumps({'k': D['kommentare'], 'g': D['gruppen'], 'r': RES}, ensure_ascii=False).replace('</', '<\\/').replace('\u2028', ' ')
T = open(os.path.join(B, 'tools', 'template.html'), encoding='utf8').read()
open(os.path.join(B, 'index.html'), 'w', encoding='utf8').write(T.replace('/*DATA*/null', data))
print(f'{len(RES)} Kommentare, {len(P)} Seiten, {marks} Markierungen')
