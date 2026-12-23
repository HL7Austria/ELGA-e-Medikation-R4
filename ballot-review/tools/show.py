"""show.py 22 23 ... : gibt Kommentare vollständig aus."""
import json, os, sys
D = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', 'comments.json'), encoding='utf8'))
want = {int(a) for a in sys.argv[1:]}
for c in D['kommentare']:
    if c['id'] in want:
        print(f"\n===== #{c['id']} =====")
        for k, v in c['felder'].items(): print(f'[{k}] {v}')
