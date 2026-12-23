"""Schlusskontrolle: gleicht Ergebnisse paketübergreifend an (mehrfach ausführbar) und schreibt widerspruch_dubletten.json."""
import json, glob, os, re, iglib
D = os.path.join(iglib.B, 'data'); F = {p: json.load(open(p, encoding='utf8')) for p in glob.glob(os.path.join(D, 'results', 'p*.json'))}
R = {r['id']: r for L in F.values() for r in L}
def weg(i, f): l = R[i]['loesung']; n = len(l['aenderungen']); l['aenderungen'] = [a for a in l['aenderungen'] if not f(a)]; print(f'#{i}: {n - len(l["aenderungen"])} Änderung(en) entfernt')
# verordnet: Linie von #8
weg(15, lambda a: True); l = R[15]['loesung']; l['entscheidung'] = 'fachlich_klaeren'; l['sicherheit'] = 'mittel'
l['vorschlag'] = 'Der IG kennt keine Bewilligung als Voraussetzung und kein Element zur Kostenübernahme. Eigenmedikation ist im Profil vorgesehen (reportedBoolean = true). Mehrere Textstellen sprechen dagegen nur von „verordneter“ Medikation. Ob berichtete Medikation als Anordnung des erfassenden GDA gilt, ist bei #8 zu klären; danach sind die Stellen einheitlich anzupassen. Welche „Bewilligung“ der fachliche Use Case meint, ist dort zu klären.'
R[15]['ig_widersprueche'][0].update(grundlage='nicht festgelegt (siehe #8)', aenderung='Nach der Klärung bei #8 die drei Textstellen mit „verordnet“ an die Bedeutung von reportedBoolean anpassen.')
R[160]['loesung'].update(entscheidung='fachlich_klaeren', vorschlag='Siehe #15 und #8. Eigenmedikation ist im Profil bereits vorgesehen (reportedBoolean = true).')
# noch nicht finale Regeln nicht vorwegnehmen
weg(74, lambda a: 'medicationrequest-base' in a['datei']); weg(203, lambda a: 'Dosierungen' in a['datei'])
R[74]['loesung'].update(entscheidung='fachlich_klaeren', sicherheit='mittel', vorschlag='Der Vorschlag ist nachvollziehbar: Zwei Regeln stehen bereits im Text (boundsPeriod liegt innerhalb von effectiveDosePeriod; boundsPeriod gilt für alle oder keine Dosierung) und ließen sich als Invarianten prüfen. Die Liste der schemaübergreifenden Regeln ist im IG aber als noch nicht endgültig gekennzeichnet. Invarianten daher erst ergänzen, wenn die Regeln final sind.')
R[203]['loesung'].update(entscheidung='fachlich_klaeren', vorschlag='Die Regel zur monatlichen Häufigkeit steht bereits in den Notes, eine technische Prüfung fehlt. Der IG kennzeichnet die Regelbeschreibung dieses Schemas als noch nicht final; die Invariante daher erst danach ergänzen (nach der Korrektur von m auf mo aus #239). Ebenfalls zu klären: ob doseAndRate im Standardschema Pflicht wird und ob strukturierte Dosisangaben im Freitextschema verboten werden.')
# authoredOn beim Stornieren
weg(53, lambda a: 'authoredOn' in a.get('vorher', ''))
R[53]['ig_widersprueche'][0].update(grundlage='nicht festgelegt', aenderung='Entscheidung gemeinsam mit #245 und #252 treffen, danach Use Case oder Profil anpassen.')
# Journey-07: Ersteller, GroupIdentifier; Krankenhausname; Leerabgabe-Zeile
for a in R[60]['loesung']['aenderungen']:
    if 'geplante-abgabe-03' in a['datei']:
        a['nachher'] = '* requester.identifier.system = "urn:ietf:rfc:3986"\n* requester.identifier.value = "urn:oid:1.2.40.0.34.99.4613.4"'
        a['hinweis'] = 'OID von Dr. Urlaubsvertretung (Practitioner-04): Laut Patient Journey erstellt sie diese Geplante Abgabe, siehe #187. Diese Fassung mit OID ersetzt die Änderung in #39, #187 und #249, weil das Beispiel Teil eines Requests ist.'
for i in (39, 121, 249):
    for a in R[i]['loesung']['aenderungen']:
        if a.get('vorher', '').startswith('* groupIdentifier.value') and '07-03' in a['datei']:
            a['nachher'] = '* groupIdentifier.value = "<neuer e-Med GroupIdentifier>"'; a['hinweis'] = 'Platzhalter: Den Beispielwert vergibt das Team.'
        if a['datei'].endswith('organization-03.fsh') and 'name' in a.get('vorher', ''): a['nachher'] = '* name = "Krankenhaus"'; a['hinweis'] = 'Bezeichnung laut Description des Beispiels.'
        if i == 249: a['nachher'] = re.sub(r'\bMagelan', 'Metagelan', a.get('nachher', ''))
weg(237, lambda a: 'Leerabgabe beendet Einzelabgabe' in a.get('vorher', '') or 'Gültigkeit<sup>' in a.get('vorher', ''))
R[237]['loesung']['vorschlag'] = 'Statusspalte „Letzte Teilabgabe“ auf: active, solange weitere Einlösungen möglich sind (numberOfRepeatsAllowed noch nicht ausgeschöpft), sonst completed. Die Zeilen zur Leerabgabe werden bei #167 korrigiert, die vertauschten Fußnoten bei #191.'
R[236]['loesung']['aenderungen'] = [a for a in R[236]['loesung']['aenderungen'] if 'listentryflag' not in a['vorher'] and 'Defintionen' not in a['vorher']]
if 'bei #10' not in R[236]['loesung']['vorschlag']: R[236]['loesung']['vorschlag'] += ' Der Link und die Zeile zu stopped sind bei #10 ausformuliert.'
for w in R[195]['ig_widersprueche']:
    if 'Entlassung' in w['titel']: w.update(grundlage='19.3.2026 gilt: „zwei Tage nach der Operation“ (17.3.) und List.date der Planversion 4 sagen dasselbe (siehe #206).', aenderung='Siehe #206.')
# Dieselbe Stelle nur einmal ändern: Hauptfassung in #60 bzw. #52
def plus(i, s): l = R[i]['loesung']; l['vorschlag'] += '' if s in l['vorschlag'] else ' ' + s
for i in (39, 187, 249): weg(i, lambda a: a['vorher'].startswith('* requester = ') and '07-03' in a['datei']); plus(i, 'Die Korrektur der Ärztin in Journey-07-03 steht bei #60.')
weg(194, lambda a: a['vorher'] == 'Eine Begründung kann dokumentiert werden.'); plus(194, 'Der Einleitungssatz wird bei #52 korrigiert.')
if not R[88]['verhaeltnis_intern']: R[88]['verhaeltnis_intern'] = 'Lösungsvorschlag AKL/ASW, Notiz und Gruppierung zu diesem Kommentar stehen in der Excel-Datei vermutlich in der Zeile von #89 (verrutscht). Bitte prüfen.'
# Doppelt gemeldete Widersprüche: Hauptstelle <- weitere
DUB = {(191, 'Fußnoten'): [(2, 'Fußnoten'), (224, 'Fußnoten')], (233, 'Ignoriert'): [(14, 'ignoriert')], (126, 'nur contained'): [(19, 'nur contained')], (198, 'Abruf früherer'): [(62, 'Historie')],
 (245, 'authoredOn'): [(53, 'authoredOn'), (252, 'authoredOn')], (179, 'recorded'): [(181, 'recorded')], (180, 'authoredOn'): [(181, 'authoredOn')], (187, 'Planversion 2'): [(31, 'verschiedene GDA'), (39, 'GDA-OID'), (180, 'anderer GDA')],
 (187, 'Geplanten Abgabe in Journey-07'): [(39, 'Ersteller'), (131, 'Ersteller'), (171, 'Ersteller'), (249, 'falscher Ärztin')], (249, 'falsche Operation'): [(39, 'Operation für'), (39, 'eine oder zwei'), (110, 'Diagramm Journey-07'), (131, '$dispense-write')],
 (121, 'GroupIdentifier'): [(39, 'GroupIdentifier'), (249, 'GroupIdentifier')], (131, 'Beginn'): [(39, 'Beginn')], (178, 'Dosierungstext'): [(39, 'Dosierungstext'), (100, 'Text und Struktur')], (187, 'Krankenhaus ist'): [(39, 'Krankenhaus trägt')],
 (206, 'OP-Datum'): [(247, 'Datum der Operation')], (206, 'Ende des Spital'): [(247, 'Ende des Kranken'), (195, 'Entlassung')], (52, 'Pausieren'): [(194, 'kann oder muss')], (185, 'Verlängerung'): [(237, 'Verlängerung')], (167, 'active fehlt'): [(237, 'Diagramm setzt immer')], (8, 'Anordnung'): [(15, 'verordnete')]}
def ix(i, t):
    k = [n for n, w in enumerate(R[i]['ig_widersprueche']) if t in w['titel']]; assert len(k) == 1, (i, t, [w['titel'] for w in R[i]['ig_widersprueche']]); return f'{i}.{k[0]}'
out = {ix(*h): [ix(*x) for x in L] for h, L in DUB.items()}
json.dump(out, open(os.path.join(D, 'widerspruch_dubletten.json'), 'w', encoding='utf8'), indent=1)
for p, L in F.items(): json.dump(L, open(p, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
g = sum(len(r['ig_widersprueche']) for r in R.values()); print('Widersprüche gemeldet', g, 'ohne Dubletten', g - sum(map(len, out.values())))
