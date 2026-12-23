"""pagetext.py <seite.html> [regex] : sichtbarer Text der gerenderten Seite (mit Kontext bei regex) und Bilder."""
import sys, re, iglib
p = iglib.page(sys.argv[1]); L = p.text.split('\n')
if len(sys.argv) > 2:
    r = re.compile(sys.argv[2], re.I)
    for i, l in enumerate(L):
        if r.search(l): print(f'{i}: ' + ' / '.join(x.strip() for x in L[max(0, i-1):i+2])[:900])
else: print(p.text)
print('BILDER:', sorted({i for i in p.images() if not re.search(r'^(https?:|data:|tbl_|assets/|icon)', i)}))
