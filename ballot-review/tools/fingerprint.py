"""Prüfsumme aller bestehenden Dateien (ohne .git und ballot-review), parallel."""
import hashlib, os, sys, json, time
from concurrent.futures import ThreadPoolExecutor
root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
t = time.time(); P = []
for d, ds, fs in os.walk(root):
    if d == root: ds[:] = [x for x in ds if x not in ('.git', 'ballot-review')]
    P += [os.path.join(d, f) for f in fs]
def h(p):
    with open(p, 'rb') as f: return os.path.relpath(p, root).replace('\\', '/'), hashlib.md5(f.read()).hexdigest()
with ThreadPoolExecutor(8) as ex: out = dict(ex.map(h, P, chunksize=64))
ref = os.path.join(root, 'ballot-review', 'data', 'fingerprint.json')
if '--save' in sys.argv:
    json.dump(out, open(ref, 'w', encoding='utf8')); print(len(out), 'Dateien erfasst')
else:
    old = json.load(open(ref, encoding='utf8'))
    print('geprüft:', len(out)); print('neu:', sorted(set(out) - set(old))); print('entfernt:', sorted(set(old) - set(out)))
    print('geändert:', [k for k in old if k in out and out[k] != old[k]])
print(f'{time.time()-t:.1f}s')
