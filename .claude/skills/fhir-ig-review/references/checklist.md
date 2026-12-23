# Checkliste FHIR-IG-Review

Lies die Abschnitte, die zum Review-Umfang passen. Die Punkte sind Prüffragen und keine Pflichtliste. Nicht jeder Punkt trifft auf jedes Artefakt zu.

## Inhalt
- [A Build & QA](#a-build--qa)
- [B Profilierung](#b-profilierung)
- [C Terminologie](#c-terminologie)
- [D Operationen & API](#d-operationen--api)
- [E Beispiele](#e-beispiele)
- [F Narrative & Konformitätssprache](#f-narrative--konformitätssprache)
- [G Metadaten & Publikation](#g-metadaten--publikation)
- [H Interoperabilität & Wiederverwendung](#h-interoperabilität--wiederverwendung)

---

## A Build & QA
- Läuft `sushi .` ohne Errors durch? Ist jede SUSHI-Warning begründet?
- Was meldet der QA-Report (`output/qa.html`) an Errors, Warnings, broken links und „unknown code system“?
- `input/ignoreWarnings.txt`: Hat jede unterdrückte Meldung einen Kommentar mit Begründung? Unterdrückt eine Meldung echte Probleme, z. B. einen Tippfehler in einer ValueSet-URL wie `ValueSet-elga-...` statt `ValueSet/elga-...`?
- Gibt es deaktivierte Dateien (`*.fsh_`), auf die noch verwiesen wird (Seiten, Gruppen in `sushi-config.yaml`, `{% fragment %}`)?
- Ist jedes Artefakt, das in `groups:` steht, tatsächlich vorhanden, und ist jedes Profil einer Gruppe zugeordnet?

## B Profilierung
**Parent & Struktur**
- Ist der Parent passend gewählt, also das nationale Basisprofil (HL7 AT Core) und nicht die nackte Ressource? Falls bewusst nicht, ist das begründet?
- Sind Constraints gegenüber dem Parent nur verschärfend? Kein Lockern von Kardinalitäten, keine weichere Binding-Stärke.
- Werden Elemente eingeschränkt, die fachlich gar nicht vorkommen (`0..0`)? Ist das gewollt, oder blockiert es spätere Erweiterungen unnötig?

**Kardinalitäten & Must Support**
- Ist die Bedeutung von Must Support im IG definiert, also was Sender und Empfänger tun MÜSSEN? Ohne diese Definition ist MS mehrdeutig. Das ist ein Major-Befund.
- Ist MS konsistent gesetzt? Wenn ein Kindelement MS ist, ist dann auch der Pfad dorthin MS?
- Stimmen die Kardinalitäten mit dem `^short`, der Narrative und den Use Cases überein? Typischer Fall: Der Text sagt „verpflichtend, wenn …“, die Regel ist aber nicht als Invariant formalisiert.
- Base ↔ abgeleitete Profile: Widersprechen sich Kind-Profile untereinander oder dem gemeinsamen Base-Profil?

**Slicing**
- Haben Slices einen sinnvollen Discriminator (`pattern`, `value`, `profile`, `type`), sind `rules` (open/closed) bewusst gewählt und `ordered` korrekt?
- Können zwei Slices auf dieselbe Instanz matchen? Dann sind die Discriminators nicht disjunkt.

**Invarianten**
- Ist der FHIRPath-Ausdruck korrekt (Kontext, `exists()` vs. `empty()`, `implies`, Typen)? Verhält er sich bei fehlenden Elementen richtig?
- Stimmt `human` mit `expression` überein, und passt `severity` (error/warning)?
- Werden bedingte Pflichten aus der Narrative („wenn status = stopped, dann statusReason“) als Invariant ausgedrückt?

**Extensions**
- Gibt es für den Zweck schon eine Extension (FHIR Core, xver-R5, HL7 AT, IHE, IPS/EU)? Dann wiederverwenden statt neu definieren.
- Ist der `context` der eigenen Extensions korrekt und so eng wie möglich?
- Für xver-R5-Extensions: Stimmt die Semantik mit dem R5-Element überein, und ist die Version der Abhängigkeit fixiert?

**Elementbeschreibungen**
- `^short` ist kurz (Tabellenansicht). Längere Erklärungen gehören in `^definition` bzw. `^comment`. Zu lange `^short` mit Zeilenumbrüchen fallen in der Darstellung negativ auf.
- Sind Beschreibungen fachlich eindeutig und frei von offenen TODOs? Offene `// TODO`-Kommentare im FSH sind als „zu klären“ zu melden.

## C Terminologie
- Ist die Binding-Stärke angemessen? `required` nur bei geschlossenen, stabilen Listen. Bei national gepflegten Listen (termgit) ist `extensible` oder `preferred` oft robuster. Begründung prüfen.
- Ist ein `required`-Binding mit dem Binding im Parent bzw. in der Basisspezifikation kompatibel (Teilmenge)?
- Lokale ValueSets: Gibt es Status, Beschreibung, korrekte `compose`-Regeln und korrekte System-URLs? Gehören sie wirklich ins IG, oder gibt es sie schon zentral (termgit, HL7 Terminology/THO)?
- Lokale CodeSystems: Sind sie nötig? Codes, die zentral verwaltet werden sollten, gehören nicht ins IG.
- Wird `Coding.version` vorgeschrieben, und ist das sinnvoll?
- Sind Codes in Beispielen und `pattern`s im referenzierten ValueSet tatsächlich enthalten?

## D Operationen & API
**OperationDefinition**
- Passen `kind`, `system`/`type`/`instance`, `resource`, `affectsState` und `code` zur Semantik? Ein lesendes `$...-read` mit `affectsState = true` ist z. B. falsch.
- Parameter: Stimmen `use` (in/out), `min`/`max`, `type`, `targetProfile` und `searchType`? Ist jeder Parameter beschrieben?
- Ist `outputProfile` bzw. `inputProfile` gesetzt, und passt es zum Parameters-Profil?

**Konsistenz der Artefakt-Kette**
- OperationDefinition ↔ Parameters-Profil (in/out) ↔ Bundle-Profile (Request/Response) ↔ OperationOutcome-Profil ↔ Intro-Seite ↔ Use-Case-Diagramm: Stimmen Namen, Kardinalitäten, Typen und Fehlerfälle überall überein?
- Sind alle Fehlerfälle mit HTTP-Status und OperationOutcome-Code spezifiziert? Gibt es für jeden einen Code im ValueSet?

**Verhalten**
- Ist eindeutig, was bei Konflikten passiert (Versionierung, `ifMatch`/ETag, optimistische Sperre), was bei teilweisem Erfolg in einer Transaction passiert, und ob Wiederholungen idempotent sind?
- Sind Referenzen innerhalb von Transaction-Bundles korrekt (`fullUrl` als `urn:uuid:` vs. absolute URL, `request.method`/`url`)?
- Suchparameter: Sind `base`, `expression`, `type` und `target` korrekt, und ist der FHIRPath valide?

## E Beispiele
- Hat jedes Profil mindestens ein Beispiel, und hat jede Operation Beispiele für Request und Response (inkl. Fehlerfall)?
- Validieren die Beispiele gegen ihr Profil? Siehe QA-Report.
- Lösen Referenzen auf (keine hängenden `Reference`s), und sind IDs bzw. Versionen über eine Journey hinweg konsistent?
- Sind die Beispiele fachlich realistisch (plausible Dosierungen, Datumsfolgen, Status-Übergänge)?
- Sind die Beispiele frei von echten Personendaten?

## F Narrative & Konformitätssprache
- Werden normative Begriffe konsistent und gekennzeichnet verwendet (MUSS/SOLL/KANN bzw. SHALL/SHOULD/MAY)? Ist ihre Bedeutung definiert?
- Widerspricht die Narrative den Profilen (Kardinalität, Status-Werte, Pflichtfelder)?
- Sind Akteure klar definiert, und ist für jeden Akteur klar, welche Operationen er MUSS bzw. KANN unterstützen (Capability)?
- Decken die Use Cases alle Operationen ab, und gibt es zu jedem Use Case einen technischen Ablauf?
- Statusautomaten: Sind die erlaubten Übergänge vollständig, und stimmen sie mit den ValueSets und Invarianten überein?
- Sind Bilder bzw. Diagramme aktuell, und stimmen sie mit dem Text überein?
- Gibt es tote Links, „TODO“, „TBD“ oder Platzhalter?

## G Metadaten & Publikation
- `sushi-config.yaml`: Sind Canonical, `id`, `name`, `title`, `version`, `status`, `publisher`, `contact`, `jurisdiction` (AT), `license` und `copyrightYear` gesetzt und korrekt?
- Ist `releaseLabel` bzw. `status` passend zur geplanten Publikation (ci-build vs. ballot)?
- Abhängigkeiten: Steht `current` für einen Ballot bzw. Release? Dann ist es nicht reproduzierbar und muss auf eine Version fixiert werden.
- Naming: Folgen `id`, `name` und `title` einer einheitlichen Konvention, ist `name` ein gültiger Bezeichner, und passt der Titel zur Ressource?
- Steht der Copyright- bzw. IP-Hinweis für verwendete Terminologien (SNOMED CT, LOINC, ATC) im IG?

## H Interoperabilität & Wiederverwendung
- Sind die Profile mit HL7 AT Core konsistent, also abgeleitet statt kopiert?
- Ist das Profil mit internationalen bzw. europäischen Profilen kompatibel, z. B. IPS, HL7 Europe MPD bzw. eHN ePrescription, IHE PHARM MPD? Lassen sich Abweichungen begründen, oder erschweren sie unnötig ein Mapping?
- Folgt das Modell etablierten FHIR-Mustern? Beispiele: `List` für kuratierte Listen, `MedicationRequest.intent` passend (plan vs. order), `MedicationRequest.groupIdentifier` für Rezeptklammern, `MedicationDispense.authorizingPrescription`.
- Ist absehbar, wie das IG nach R5 bzw. R6 migriert, und sind xver-Extensions so gewählt, dass die Migration einfach wird?
