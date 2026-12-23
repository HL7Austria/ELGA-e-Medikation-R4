"""validate.py [paket ...] : prüft data/results/<paket>.json gegen Schema, Seiten und Quelldateien."""
import sys, os, json, glob, iglib
D = json.load(open(os.path.join(iglib.B, 'data', 'comments.json'), encoding='utf8'))
ALL = {c['id'] for c in D['kommentare']}
PK = json.load(open(os.path.join(iglib.B, 'data', 'pakete.json'), encoding='utf8'))
FEHLER = {'korrekt', 'teilweise_falsch', 'falsch', 'widerspruechlich'}
ART = {'duplikat', 'widerspruch', 'abhaengig', 'verwandt'}
ENT = {'uebernehmen', 'uebernehmen_mit_anpassung', 'ablehnen', 'bereits_erledigt', 'fachlich_klaeren', 'nur_antwort', 'zurueckgestellt'}
SI = {'hoch', 'mittel', 'niedrig'}
def rd(p): return ''.join(open(os.path.join(iglib.ROOT, p), encoding='utf8').read().split())
def check(name):
    E, seen = [], []
    for r in json.load(open(os.path.join(iglib.B, 'data', 'results', name + '.json'), encoding='utf8')):
        i = r.get('id'); seen.append(i); e = lambda m: E.append(f'#{i}: {m}')
        for k in ('kurzfassung', 'stellen', 'fehlerstatus', 'fehler', 'zusammenhaenge', 'loesung', 'verhaeltnis_intern', 'extern_zu_pruefen', 'offene_fragen', 'ig_widersprueche'):
            if k not in r: e(f'Feld {k} fehlt')
        if r.get('fehlerstatus') not in FEHLER: e('fehlerstatus ungültig')
        if (r.get('fehlerstatus') != 'korrekt') != bool(r.get('fehler')): e('fehler[] passt nicht zu fehlerstatus')
        for f in r.get('fehler', []):
            if not all(f.get(k) for k in ('aussage', 'warum', 'beleg')): e('fehler braucht aussage, warum, beleg')
            elif ''.join(f['aussage'].split()) not in ''.join(''.join(c['felder'].values()) for c in D['kommentare'] if c['id'] == i).replace(' ', '').replace('\n', '') and \
                 ''.join(f['aussage'].split()) not in ''.join(''.join(''.join(c['felder'].values()) for c in D['kommentare'] if c['id'] == i).split()): e(f'aussage nicht wörtlich im Kommentar: {f["aussage"][:70]}')
        if not r.get('stellen') and not r.get('keine_stelle_grund'): e('keine Stelle ohne keine_stelle_grund')
        for s in r.get('stellen', []):
            if not os.path.exists(os.path.join(iglib.SRC, s.get('seite', '?'))): e(f'Seite fehlt: {s.get("seite")}'); continue
            p = iglib.page(s['seite'])
            if s.get('bild'):
                if s['bild'] not in p.images(): e(f'Bild nicht auf Seite: {s["bild"]}')
            elif not s.get('zitat') or p.find(s['zitat'], s.get('nth', 1)) is None: e(f'Zitat nicht gefunden auf {s["seite"]}: {str(s.get("zitat"))[:80]}')
        for z in r.get('zusammenhaenge', []):
            if z.get('id') not in ALL or z.get('id') == i or z.get('art') not in ART or not z.get('text'): e(f'Zusammenhang ungültig: {z}')
        for w in r.get('ig_widersprueche', []):
            if not all(w.get(k) for k in ('titel', 'fundstellen', 'grundlage', 'aenderung')): e('ig_widersprueche unvollständig')
            if len(w.get('fundstellen', [])) < 2: e('Widerspruch braucht mindestens 2 Fundstellen')
            for x in w.get('fundstellen', []):
                if not os.path.isfile(os.path.join(iglib.ROOT, x.get('datei', '?'))): e(f'Widerspruch: Datei fehlt: {x.get("datei")}')
                elif not x.get('text') or ''.join(x['text'].split()) not in rd(x['datei']): e(f'Widerspruch: Text nicht wörtlich in {x["datei"]}: {str(x.get("text"))[:70]}')
        l = r.get('loesung', {})
        if l.get('entscheidung') not in ENT or not l.get('begruendung') or l.get('sicherheit') not in SI: e('loesung unvollständig')
        for a in l.get('aenderungen', []):
            f = a.get('datei', '')
            if a.get('neu'): continue
            if not os.path.isfile(os.path.join(iglib.ROOT, f)): e(f'Datei fehlt: {f}'); continue
            if a.get('vorher') and ''.join(a['vorher'].split()) not in rd(f): e(f'vorher nicht wörtlich in {f}: {a["vorher"][:80]}')
            if not (a.get('nachher') or a.get('hinweis')): e('Änderung ohne nachher/hinweis')
    if sorted(seen) != sorted(PK[name]['ids']): E.append(f'IDs falsch: fehlt {set(PK[name]["ids"])-set(seen)}, zu viel {set(seen)-set(PK[name]["ids"])}')
    print(f'{name}: {len(seen)} Kommentare, {len(E)} Fehler'); [print('  ', x) for x in E]; return E
if __name__ == '__main__':
    N = sys.argv[1:] or [os.path.basename(f)[:-5] for f in sorted(glob.glob(os.path.join(iglib.B, 'data', 'results', '*.json')))]
    sys.exit(bool(sum((check(n) for n in N), [])))
