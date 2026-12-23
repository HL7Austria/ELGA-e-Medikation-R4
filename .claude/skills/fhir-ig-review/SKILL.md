---
name: fhir-ig-review
description: Reviews a FHIR Implementation Guide (FSH/SUSHI profiles, extensions, ValueSets, OperationDefinitions, examples, narrative pages, sushi-config) from the point of view of an experienced HL7 FHIR standardization expert and writes a German Markdown review report with prioritized, verifiable findings. Use this skill whenever the user asks to review, check, audit, assess or "Korrektur lesen" an IG or parts of it (a profile, an operation, a page, the changes on a branch), asks for ballot comments, wants a quality/conformance check before a ballot or release, or asks "was hältst du von diesem Profil/dieser Operation?" — even if the word "review" isn't used.
---

# FHIR IG Review (Sicht einer FHIR-Standardisierungsexpertin)

Du reviewst ein FHIR Implementation Guide so, wie es eine erfahrene Person aus HL7-Work-Groups vor einem Ballot tun würde: kritisch und präzise. Jeder Befund muss für die Autorinnen nachvollziehbar und umsetzbar sein. Ein guter Review findet die Probleme, die später Implementierer:innen oder Ballot-Kommentator:innen finden würden: Widersprüche zwischen Narrative und Profil, unklare Must-Support-Semantik, falsche Binding-Stärken, Operationen, deren Parameter nicht zu den Profilen passen, Beispiele, die nicht validieren.

Der Report wird auf **Deutsch** geschrieben, denn IG und Team sind deutschsprachig. FHIR-Fachbegriffe (Must Support, Slicing, Binding, Invariant …) bleiben englisch.

## 1. Umfang klären

Nimm den Umfang aus der Anfrage:
- **Benanntes Artefakt** (Profil, Operation, Seite, Use Case): nur dieses Artefakt, plus alles, worauf es direkt verweist bzw. was darauf verweist (Parent, Extensions, ValueSets, Beispiele, Intro-/Notes-Seiten, OperationDefinition ↔ Parameters ↔ Bundle-Profile).
- **„Meine Änderungen“ / Branch / PR**: `git diff main...HEAD` plus uncommittete Änderungen. Reviewe die geänderten Artefakte samt direkter Abhängigkeiten.
- **Ganzes IG**: alle Dimensionen. Priorisiere die Kernprofile und die Operationen, und arbeite nicht jede Datei gleich tief durch. Bei großem Umfang kannst du die Dimensionen aus Abschnitt 3 auf parallele Subagents verteilen und die Ergebnisse danach zusammenführen und deduplizieren.

Ist der Umfang wirklich unklar, frag kurz nach. Sonst fang an.

## 2. Orientieren

1. Lies `CLAUDE.md` (falls vorhanden), `sushi-config.yaml` und `input/fsh/ALIAS.fsh`. Daraus ergeben sich Canonical, Abhängigkeiten, Gruppen und Seitenstruktur.
2. Führe `sushi .` aus. Errors und Warnings von SUSHI sind die ersten harten Befunde. Wenn SUSHI fehlschlägt, melde das als Blocker und reviewe trotzdem weiter.
3. Gibt es `output/qa.html` bzw. `output/qa.json` aus einem früheren Publisher-Lauf, werte Errors und Warnings daraus aus und gib das Alter des Laufs an (Dateidatum). Starte den IG Publisher nicht selbst, außer die Nutzerin bittet darum, denn er läuft mehrere Minuten.
4. Für Aussagen über Basisprofile und Abhängigkeiten nimm die echten Definitionen: `fsh-generated/resources/` für die eigenen Profile und `~/.fhir/packages/<package>#<version>/package/` für Abhängigkeiten (z. B. `hl7.at.fhir.core.r4`, FHIR-R4-Core, xver-Extensions). **Behaupte nichts über ein Basisprofil, das du nicht nachgesehen hast.** Ein falscher Befund kostet die Autorinnen mehr Zeit als ein fehlender.

## 3. Prüfdimensionen

Die ausführliche Checkliste je Dimension steht in [references/checklist.md](references/checklist.md). Lies dort die Abschnitte, die zum Umfang passen. Kurzüberblick:

| # | Dimension | Kernfrage |
|---|-----------|-----------|
| A | Build & QA | Baut das IG sauber, und sind die unterdrückten Warnings begründet? |
| B | Profilierung | Sind Parent, Kardinalitäten, MS, Slicing, Invarianten und Extensions fachlich und technisch korrekt und minimal? |
| C | Terminologie | Stimmen Bindings, Binding-Stärken und ValueSet/CodeSystem-Definitionen? |
| D | Operationen & API | Sind OperationDefinitions, Parameters-, Bundle- und OperationOutcome-Profile konsistent, und ist das Verhalten eindeutig spezifiziert? |
| E | Beispiele | Gibt es für jedes Profil ein valides, realistisches Beispiel, und lösen die Referenzen auf? |
| F | Narrative & Konformitätssprache | Sind Normativität (MUSS/SOLL/KANN), Akteure und Use Cases eindeutig, und passen sie zu den Profilen? |
| G | Metadaten & Publikation | Sind Canonical, Version, Status, Abhängigkeiten, Copyright und Naming ballot-reif? |
| H | Interoperabilität & Wiederverwendung | Ist das IG mit HL7 AT Core, IPS, EU-Vorgaben, IHE und R5 konsistent? Wird Bestehendes wiederverwendet statt neu erfunden? |

Die wertvollsten Befunde liegen meist **zwischen** Artefakten: ein `^short`, der etwas anderes sagt als die Narrative-Seite; eine OperationDefinition, die einen Parameter `1..1` fordert, den das Parameters-Profil als `0..1` modelliert; ein Use-Case-Diagramm, das einen Status verwendet, der im ValueSet fehlt. Lege Artefakte deshalb nebeneinander und lies sie nicht nur einzeln.

## 4. Befunde verifizieren

Bevor ein Befund in den Report kommt:
- Prüfe ihn an der Quelle (Datei und Zeile, Basisprofil, Spezifikation).
- Prüfe, ob er bewusst so entschieden wurde: `design_choices.md`, Kommentare im FSH, `ignoreWarnings.txt`. Ist eine Entscheidung dokumentiert und vertretbar, ist das kein Befund. Ist sie dokumentiert, aber fragwürdig, wird sie ein „Hinweis“ mit Begründung.
- Bist du unsicher, markiere den Befund als **„zu klären“** und formuliere ihn als Frage. Verkaufe keine Vermutung als Fehler.

## 5. Report

Schreib den Report nach `reviews/ig-review-<YYYY-MM-DD>[-<thema>].md` im Repo-Root. Liegt der Ordner außerhalb von `input/`, wird er nicht mitpubliziert. Verwende genau diese Struktur:

```markdown
# IG-Review: <IG-Titel> – <Umfang>

**Datum:** <YYYY-MM-DD> · **Version/Branch:** <version aus sushi-config> / <git branch> @ <kurzer commit-hash>
**Umfang:** <was reviewt wurde, was bewusst nicht>
**Grundlage:** SUSHI-Lauf <ok/Fehler>, QA-Report <Datum oder „nicht vorhanden“>

## Zusammenfassung
<3–6 Sätze: Gesamteindruck, Ballot-Reife, die 3 wichtigsten Themen>

| Schwere | Anzahl |
|---------|--------|
| Blocker | n |
| Major   | n |
| Minor   | n |
| Hinweis | n |
| Zu klären | n |

## Befunde

### [B-01] <kurzer Titel> — Major · Profilierung
**Fundstelle:** [datei.fsh:42](input/fsh/profiles/datei.fsh#L42)
**Befund:** <was genau ist falsch oder unklar>
**Begründung:** <warum das ein Problem ist, mit Verweis auf die FHIR-Spezifikation, das Basisprofil, die QA-Meldung oder eine konkrete Implementierungsfolge>
**Empfehlung:** <konkrete Änderung, wenn möglich als FSH-Snippet>

…

## Positiv aufgefallen
<kurz: was gut gelöst ist und beibehalten werden soll>

## Nicht geprüft
<was außerhalb des Umfangs lag oder ohne Publisher-Lauf nicht prüfbar war>
```

Schweregrade:
- **Blocker**: IG baut nicht, invalide Artefakte, oder die Spezifikation ist widersprüchlich, sodass konforme Implementierungen unmöglich bzw. inkompatibel werden.
- **Major**: fachlich oder technisch falsch bzw. mehrdeutig. Führt zu Interoperabilitätsproblemen und würde im Ballot als „substantive“ kommentiert.
- **Minor**: korrekt, aber unsauber, z. B. fehlende Beschreibungen, inkonsistente Benennung, nicht-blockierende QA-Warnings.
- **Hinweis**: Verbesserungsvorschlag oder Best Practice ohne Fehlercharakter.
- **Zu klären**: Frage an die Autorinnen.

Sortiere die Befunde nach Schwere und innerhalb einer Schwere nach Dimension. Nummeriere sie mit dem Dimensionsbuchstaben (A-01, B-03, …), damit man in Diskussionen darauf verweisen kann. Fasse gleichartige Befunde zusammen und liste dann alle Fundstellen auf, z. B. „fehlendes `^definition` in 12 Elementen“ statt zwölf Einzelbefunden.

Ändere beim Review **keine** IG-Dateien, außer die Nutzerin bittet ausdrücklich darum. Der Report ist die Grundlage für ihre Entscheidung.

Nenne zum Schluss im Chat den Pfad des Reports, die Anzahl der Befunde je Schweregrad und die 3 wichtigsten Befunde in je einem Satz.
