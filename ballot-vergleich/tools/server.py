"""Startet das Vergleichstool mit Speicherfunktion (nur auf diesem Rechner erreichbar) und öffnet den Browser.
Aufruf: start.bat   oder   python tools/server.py [--excel Datei] [--port 8765] [--ohne-browser]"""
import os, re, sys, json, time, shutil, threading, argparse, webbrowser, urllib.request
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import excel
B = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
A = argparse.ArgumentParser(); A.add_argument('--excel', default=os.path.join(os.path.dirname(B), 'HL7-Ballot-2026-3_e-Medikation_Reconciliation_2026_12_22_anonym.xlsx'))
A.add_argument('--port', type=int, default=8765); A.add_argument('--ohne-browser', action='store_true'); A.add_argument('--daten', default=os.path.join(B, 'data')); A = A.parse_args()
XL = os.path.abspath(A.excel)
# Spalten in der Excel. Zum Umstellen auf die echte Spalte genügt: LEITKREIS = QUELLE
QUELLE = 'Leitkreisdiskussion'
LEITKREIS = 'Leitkreis (Ballot-Tool)'
PRUEFUNG = 'Prüfung geänderte Stellen (Ballot-Tool)'
FELD = {'leitkreis': LEITKREIS, 'pruefung': PRUEFUNG}
OFFEN = os.path.join(A.daten, 'eingaben_offen.json')      # noch nicht in die Excel übertragene Eingaben
sperre = threading.RLock(); offen = {}; meldung = ''; gesichert = False; zwischen = (None, None)
if os.path.exists(OFFEN): offen = json.load(open(OFFEN, encoding='utf8'))
# Prüfung als lesbarer Zelltext: eine Zeile je Stelle, die Kennung in Klammern ordnet sie wieder zu
def p_text(L):
    o = []
    for e in L:
        if e['s'] not in ('ok', 'nicht ok'): continue
        t = (e.get('t') or '').strip() if e['s'] == 'nicht ok' else ''
        o.append(re.sub(r'\s+', ' ', e['l'])[:110].strip() + f' ({e["k"]}): {e["s"]}' + (f' – {t}' if t else ''))
    return '\n'.join(o)
def p_liste(t):
    o = []
    for z in t.split('\n'):
        m = re.match(r'(.*) \(([0-9a-f]{8})\): (nicht ok|ok)(?: – (.*))?$', z)
        if m: o.append(dict(l=m[1], k=m[2], s=m[3], t=m[4] or ''))
        elif o: o[-1]['t'] += '\n' + z
    return o
def merke():
    if not offen:
        if os.path.exists(OFFEN): os.remove(OFFEN)
        return
    with open(OFFEN + '.tmp', 'w', encoding='utf8') as f: json.dump(offen, f, ensure_ascii=False, indent=1)
    os.replace(OFFEN + '.tmp', OFFEN)
def uebertrage():
    """Offene Eingaben in die Excel schreiben. Fehlt eine Spalte, wird sie angelegt (Leitkreis: mit Kopie der Spalte Q)."""
    global meldung, gesichert
    with sperre:
        if not offen: meldung = ''; return
        try:
            with open(XL, 'r+b'): pass
            m = excel.Mappe(XL)
            if LEITKREIS not in m.kopf: m.neue_spalte(LEITKREIS, 45, m.spalte(QUELLE))
            if PRUEFUNG not in m.kopf: m.neue_spalte(PRUEFUNG, 60)
            for i, F in offen.items():
                for f, w in F.items(): m.setze(m.ids[int(i)], m.kopf[FELD[f]], w)
            if not gesichert:
                d = os.path.join(A.daten, 'sicherung'); os.makedirs(d, exist_ok=True)
                shutil.copy2(XL, os.path.join(d, time.strftime('%Y-%m-%d_%H%M%S_') + os.path.basename(XL))); gesichert = True
            m.speichere(); offen.clear(); merke(); meldung = ''
        except PermissionError: meldung = 'Excel-Datei ist geöffnet. Eingaben sind zwischengespeichert und werden übertragen, sobald sie geschlossen ist.'
        except BlockingIOError: meldung = 'Excel-Datei wurde gerade geändert, neuer Versuch folgt.'
        except Exception as e: meldung = f'Übertragung in die Excel nicht möglich: {e}. Die Eingaben sind zwischengespeichert.'
def stand():
    global zwischen
    with sperre:
        z = os.stat(XL).st_mtime_ns
        if zwischen[0] != z:
            m = excel.Mappe(XL); lk = m.spalte(LEITKREIS if LEITKREIS in m.kopf else QUELLE); zwischen = (z, (lk, m.spalte(PRUEFUNG), sorted(m.ids)))
        lk, pr, ids = zwischen[1]; h = lambda f, i, d: offen.get(str(i), {}).get(f, d)
        return dict(leitkreis={i: h('leitkreis', i, lk.get(i, '')) for i in ids}, pruefung={i: p_liste(h('pruefung', i, pr.get(i, ''))) for i in ids}, **status())
def status(): return dict(offen=sum(len(f) for f in offen.values()), meldung=meldung, excel=os.path.basename(XL))
class H(SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=B, **k)
    def log_message(s, *a): pass
    def erlaubt(s):                                 # nur Aufrufe aus dem Tool selbst
        h = s.headers.get('Host', ''); o = s.headers.get('Origin')
        return h in (f'127.0.0.1:{s.server.server_port}', f'localhost:{s.server.server_port}') and (not o or o == 'http://' + h)
    def antwort(s, d, c=200):
        b = json.dumps(d, ensure_ascii=False).encode('utf8'); s.send_response(c); s.send_header('Content-Type', 'application/json; charset=utf-8'); s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b)
    def end_headers(s): s.send_header('Cache-Control', 'no-store'); super().end_headers()
    def do_GET(s):
        if not s.erlaubt(): return s.antwort({'fehler': 'nicht erlaubt'}, 403)
        try:
            if s.path == '/api/stand': return s.antwort(stand())
            if s.path == '/api/status': return s.antwort(status())
        except Exception as e: return s.antwort({'fehler': f'Excel kann nicht gelesen werden: {e}'}, 500)
        super().do_GET()
    def do_POST(s):
        if not s.erlaubt() or s.path != '/api/eingabe' or 'application/json' not in s.headers.get('Content-Type', ''): return s.antwort({'fehler': 'nicht erlaubt'}, 403)
        try:
            d = json.loads(s.rfile.read(int(s.headers['Content-Length']))); i, f = int(d['id']), d['feld']
            w = p_text(d['wert']) if f == 'pruefung' else str(d['wert'])
            if f not in FELD or not 1 <= i <= 259: raise ValueError('unbekanntes Feld')
            if len(w) > 32000: raise ValueError('Text zu lang für eine Excel-Zelle')
        except (KeyError, TypeError, ValueError) as e: return s.antwort({'fehler': str(e)}, 400)
        with sperre: offen.setdefault(str(i), {})[f] = w; merke()
        uebertrage(); s.antwort(status())
class S(ThreadingHTTPServer): allow_reuse_address = False; daemon_threads = True
def runde():
    while True:
        time.sleep(3)
        if offen: uebertrage()
if __name__ == '__main__':
    url = f'http://127.0.0.1:{A.port}/index.html'
    if not os.path.exists(XL): sys.exit('Excel-Datei nicht gefunden: ' + XL)
    try: srv = S(('127.0.0.1', A.port), H)
    except OSError:
        try: urllib.request.urlopen(f'http://127.0.0.1:{A.port}/api/status', timeout=3).read(); print('Das Tool läuft bereits.'); A.ohne_browser or webbrowser.open(url); sys.exit(0)
        except OSError: sys.exit(f'Port {A.port} ist belegt. Mit --port eine andere Nummer angeben.')
    threading.Thread(target=runde, daemon=True).start()
    print(f'Vergleichstool: {url}\nExcel: {XL}\nDieses Fenster offen lassen, solange du im Tool arbeitest. Beenden mit Strg+C.', flush=True)
    A.ohne_browser or webbrowser.open(url)
    try: srv.serve_forever()
    except KeyboardInterrupt: print('Beendet.' + (' Es gibt noch nicht übertragene Eingaben, sie werden beim nächsten Start übertragen.' if offen else ''))
