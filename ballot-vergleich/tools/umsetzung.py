"""Erzeugt data/umsetzung.json aus geaendert.txt und nicht_geaendert.txt (gemeinsame Quelle für Excel und Vergleichstool).
geaendert.txt:        id|[T|]Text|eigener Vorschlag      (T = teilweise geändert)
nicht_geaendert.txt:  id|Art|Text|eigener Vorschlag      (O offen, A Antwort genügt, Z zurückgestellt, X zurückgezogen, D gleiches Thema: Text = Hauptkommentar)"""
import os, json
B = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'data'))
lies = lambda f: [l.split('|') for l in open(os.path.join(B, f), encoding='utf8').read().splitlines() if l.strip()]
U = {}
def add(i, **k):
    assert int(i) not in U, f'#{i} doppelt'; U[int(i)] = k
for i, *r in lies('geaendert.txt'):
    t = r[0] == 'T'; r = r[1:] if t else r; assert len(r) == 2, i
    add(i, status='teilweise' if t else 'geaendert', titel='Teilweise geändert' if t else 'Geändert', text=r[0], vorschlag=r[1])
ART = {'O': 'Nicht geändert (Entscheidung offen)', 'A': 'Nicht geändert (Antwort genügt)', 'Z': 'Nicht geändert (zurückgestellt)', 'X': 'Nicht geändert (Kommentar zurückgezogen)'}
dup = []
for i, a, t, v in lies('nicht_geaendert.txt'):
    if a == 'D': dup.append((i, int(t))); continue
    if a == 'Z': t = 'Der Kommentar betrifft das Löschen. Das Löschkonzept ist noch nicht festgelegt und wurde deshalb nicht überarbeitet.'
    add(i, status='nicht', titel=ART[a], text=t, vorschlag=v)
for i, h in dup:
    m = U[h]; add(i, status=m['status'], titel=m['titel'], text=f'Gleiches Thema wie #{h}. {m["text"]}', vorschlag=(m['vorschlag'] if m['vorschlag'].startswith('Siehe') else f'Siehe Vorschlag bei #{h}.') if m['vorschlag'] else '', haupt=h)
assert sorted(U) == list(range(1, 260))
json.dump({str(k): U[k] for k in sorted(U)}, open(os.path.join(B, 'umsetzung.json'), 'w', encoding='utf8', newline='\n'), ensure_ascii=False, indent=1)
import collections; print(collections.Counter(u['titel'] for u in U.values()), sum(bool(u['vorschlag']) for u in U.values()), 'Vorschläge')
