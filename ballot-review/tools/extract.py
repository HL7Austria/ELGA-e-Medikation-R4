"""Liest die Ballot-Excel (nur lesend) nach data/comments.json."""
import zipfile, re, os, json
import xml.etree.ElementTree as E
B = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
X = os.path.join(B, '..', 'HL7-Ballot-2026-3_e-Medikation_Reconciliation_2026_12_22_anonym.xlsx')
n = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
z = zipfile.ZipFile(X)
ss = [''.join(t.text or '' for t in s.iter(n + 't')) for s in E.fromstring(z.read('xl/sharedStrings.xml'))]
def rows(i):
    for r in E.fromstring(z.read(f'xl/worksheets/sheet{i}.xml')).iter(n + 'row'):
        d = {}
        for c in r.iter(n + 'c'):
            v = c.find(n + 'v')
            if v is not None and v.text:
                d[re.sub(r'\d', '', c.get('r'))] = ss[int(v.text)] if c.get('t') == 's' else v.text
        yield d
R = list(rows(1)); H = {k: re.sub(r'\s+', ' ', v).strip() for k, v in R[1].items()}
C = [{'id': int(d['A']), 'felder': {H[k]: v for k, v in d.items() if k in H and k != 'A' and v.strip()}}
     for d in R[2:] if d.get('A', '').strip().isdigit()]
ids = [c['id'] for c in C]
assert len(ids) == len(set(ids)) == 259, (len(ids), len(set(ids)))
G = [{'gruppe': d['A'], 'thema': d.get('B', ''), 'ids': [int(x) for x in re.findall(r'\d+', d.get('D', ''))]}
     for d in rows(5) if d.get('A') and d['A'] != 'Group-ID']
json.dump({'kommentare': sorted(C, key=lambda c: c['id']), 'gruppen': G},
          open(os.path.join(B, 'data', 'comments.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(len(C), 'Kommentare,', len(G), 'Gruppen; ohne Gruppe:', sorted(set(ids) - {i for g in G for i in g['ids']}))
