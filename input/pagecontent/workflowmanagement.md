{% include styleheader.md %}

Diese Seite beschreibt, welche Status die e-Medikation Ressourcen annehmen können, wer sie setzt und wie sie voneinander abhängen. Die zugehörigen Abläufe sind in den [Use Cases](overview_sub_use_case.html) beschrieben.

### Überblick der Statusänderungen der e-Medikation Ressourcen 

[![diagram](Workflowmanagement_status_abhaengigkeiten.svg){: style="width: 100%"}](Workflowmanagement_status_abhaengigkeiten.svg)
<br>

#### Status des List.entry.flags im Medikationsplan

Jeder Planeintrag trägt im Medikationsplan ein *List.entry.flag* (siehe [CodeSystem-at-elga-emed-codesystem-listentryflag-cs](CodeSystem-at-elga-emed-codesystem-listentryflag-cs.html)). Es beschreibt, was beim letzten Schreiben des Medikationsplans mit dem Planeintrag geschehen ist. Den fachlichen Zustand des Planeintrags beschreibt hingegen [*MedicationRequest.status*](#status-des-medikationsplaneintrags-medicationrequest).

<div>{% include_relative plantuml/workflow_list_flag.svg %}</div>
<br>

#### Auswirkung der Zugriffsart auf List.entry.flags und Bundle-Inhalte

Die Tabelle zeigt, was ein Flag beim Schreiben (Plan-Write) bedeutet und wie die Fachanwendung den Planeintrag beim nächsten Plan-Read ausliefert (siehe [Transaktionen](interactions.html)). 

| List.entry.flag | Bedeutung beim Plan-Write | MedicationRequest im Transaction Bundle (Plan-Write) | Auslieferung beim nächsten Plan-Read |
|---|---|---|---|
| **new** | Der GDA fügt den Planeintrag neu hinzu. | **enthalten** | Flag wird von der Fachanwendung auf *unchanged* gesetzt, MedicationRequest ist enthalten. |
| **unchanged** | Der GDA behält den Planeintrag bei und nimmt ihn damit zur Kenntnis. | nicht enthalten, in der Liste **nur referenziert** | Flag bleibt *unchanged*, MedicationRequest ist enthalten. |
| **changed** | Der GDA hat den Planeintrag geändert. | **enthalten** | Flag wird von der Fachanwendung auf *unchanged* gesetzt, MedicationRequest ist enthalten. |
| **removed** | Der GDA entfernt den Planeintrag aus dem Medikationsplan. | **enthalten**, mit dem entsprechenden Status (siehe [Konsistenzregeln](#konsistenzregeln-zwischen-listentryflags-und-medicationrequest-status)) | List-Entry und MedicationRequest sind **nicht mehr enthalten**. |

**Abgelaufener Einnahmezeitraum:** Planeinträge, deren Einnahmezeitraum abgelaufen ist, kennzeichnet die Fachanwendung beim Plan-Read automatisch mit *removed* und liefert sie noch mit aus. Der GDA kann sie weiterverordnen (*changed*) oder beenden (siehe [Sub_UC_eMed_02_09](Sub_UC_eMed_02.html#sub_uc_emed_02_09---abgelaufenen-planeintrag-weiterverordnen-oder-beenden)).

**Plan-History-Search** liefert frühere Versionen des Medikationsplans so, wie sie gespeichert wurden: Alle Flags bleiben unverändert, und alle zugehörigen MedicationRequests sind enthalten, auch jene mit *removed*.

#### Status des Medikationsplaneintrags (MedicationRequest)

Das Element *status* beschreibt den **aktuellen Zustand eines Medikationsplaneintrags** (siehe [ValueSet Medikationsplaneintrag Status](ValueSet-at-elga-emed-valueset-planeintragstatus-vs.html)):

| MedicationRequest.status | Beschreibung |
|---------------|------|
| **active** | Der Planeintrag dokumentiert eine einzunehmende Medikation. Ob sie an einem bestimmten Tag einzunehmen ist, ergibt sich zusätzlich aus dem Einnahmezeitraum (*extension:effectiveDosePeriod*), dessen Beginn in der Zukunft liegen kann. |
| **on-hold** | Der Planeintrag dokumentiert eine pausierte Medikation (aktuell nicht einzunehmen). |
| **stopped** | Die Medikation wird nicht weiter verordnet. Dies gilt unabhängig davon, ob der Einnahmezeitraum abgelaufen ist oder die Medikation vorzeitig abgesetzt wurde. Endzustand. (\*) |
| **entered-in-error** | Der Planeintrag ist storniert. Endzustand. |

(\*) Abweichung vom verpflichtenden Value-Set [medicationrequest-status](https://hl7.org/fhir/R4/valueset-medicationrequest-status.html): Der Status *stopped* vereint die Definitionen von *completed* und *stopped* und entspricht dem Status *ended* aus FHIR R6. 

<br>
<div>{% include_relative plantuml/workflow_mr_status_planeintrag.svg %}</div>
<br>

##### Konsistenzregeln zwischen List.entry.flags und MedicationRequest-Status

*List.entry.flag* und *MedicationRequest.status* müssen zusammenpassen. Zulässig sind folgende Kombinationen:

| Use Case | List.entry.flag | MedicationRequest.status | Beschreibung |
|---|---|---|---|
| Neuen Planeintrag hinzufügen | **new** | **active** | Der Einnahmezeitraum kann in der Zukunft liegen. |
| | **new** | **on-hold** | Der neue Planeintrag wird sofort pausiert. |
| Bestehenden Planeintrag beibehalten/zur Kenntnis nehmen | **unchanged** | **active** oder **on-hold** | Der Planeintrag bleibt unverändert bzw. unverändert pausiert. Der Einnahmezeitraum darf noch nicht abgelaufen sein. |
| Bestehenden Planeintrag ändern | **changed** | **active** | Der Planeintrag wird geändert oder nach einer Pause wieder aktiviert. |
| | **changed** | **on-hold** | Der Planeintrag wird pausiert oder bleibt pausiert und wird geändert. |
| Bestehenden Planeintrag entfernen | **removed** | **stopped** | Die Medikation wird beendet. |
| | **removed** | **entered-in-error** | Der Planeintrag wird aufgrund eines Fehlers storniert. |

- *List.entry.flag = removed* sagt nur, dass ein Planeintrag aus dem Medikationsplan entfernt wird. Der Grund ergibt sich ausschließlich aus *MedicationRequest.status* und *statusReason*.
- Pausierte Planeinträge bleiben im Medikationsplan enthalten und sind am Status *on-hold* erkennbar. Beendete und stornierte Planeinträge sind nur mehr über die Plan-History-Search abrufbar.
- Pausieren, Beenden und Stornieren eines Planeintrags ändern bestehende *Geplante Abgaben* nicht automatisch.
- Fehlt ein Arzneimittel im aktuellen Medikationsplan, kann daraus nicht geschlossen werden, dass es abgesetzt wurde.

#### Status der Geplanten Abgabe (MedicationRequest)

Eine [Geplante Abgabe](design_choices.html#geplante-abgabe-atelgaemedmedicationrequestgeplanteabgabe-medicationrequest) kann folgende Status annehmen. *completed*, *stopped* und *cancelled* setzt ausschließlich die **Fachanwendung automatisch** (siehe [Use Case Geplante Abgabe schreiben](Sub_UC_eMed_04.html)).

| MedicationRequest.status | Beschreibung |
|--------|------|
| **active** | **Offen**: Status beim Erstellen und solange noch (Teil-)Abgaben offen sind, d.h. das Rezept kann noch eingelöst werden. |
| **completed** | **Abgeschlossen**: Alle möglichen Einlösungen sind erfolgt, mindestens eine davon war keine Leerabgabe. |
| **cancelled** | **Nicht abgegeben**: Alle möglichen Einlösungen wurden als Leerabgabe (*Durchgeführte Abgabe* mit Status *cancelled*) gespeichert. |
| **stopped** | **Abgelaufen**: Der Einlösezeitraum für die ausgewählte Rezeptart (*category:recipetype*) ist überschritten. Endzustand. |
| **entered-in-error** | **Storniert** aufgrund eines Fehlers. Nur möglich, wenn noch **keine Abgabe durchgeführt** wurde oder alle zugehörigen Abgaben storniert sind. Endzustand. |

Wird die letzte *Durchgeführte Abgabe* einer *Geplanten Abgabe* mit Status *completed* oder *cancelled* storniert, setzt die Fachanwendung die *Geplante Abgabe* automatisch wieder auf *active*.

<br>
<div>{% include_relative plantuml/workflow_mr_status_geplanteabgabe.svg %}</div>
<br>

#### Gültigkeit von Geplanten Abgaben basierend auf der Rezeptart

<div class="table-responsive">
  <table>
    <thead>
      <tr>
        <th>Rezeptart</th>
        <th>Gültigkeit<sup>[1]</sup></th>
        <th>Einlösungen<sup>[2]</sup></th>
        <th>Verlängerung</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td>Kassenrezept</td>
        <td>
          <ul>
            <li>1 Monat ab Beginn des Gültigkeitszeitraums (ab Datum der Verordnung)</li>
          </ul>
          z.B.: Rezept wurde am 15.5. ausgestellt und kann bis inkl. 15.6. eingelöst werden.
        </td>
        <td>1× (kann nur in 1 Apotheke eingelöst werden)</td>
        <td>
          Im Zuge des „Besorgerprozesses“ (Medikament muss erst bestellt werden)
          wird bei einer gespeicherten Teilabgabe die gesamte Gültigkeitsdauer
          auf 3 Monate verlängert.
        </td>
      </tr>
      <tr>
        <td>Privatrezept</td>
        <td>
          Gültigkeit festgelegt durch verordnenden GDA:
          <ul>
            <li>Mindestens: 1 Monat ab Beginn des Gültigkeitszeitraums</li>
            <li>
              Maximal: 1 Jahr ab Beginn des Gültigkeitszeitraums
              (1. Einlösung muss innerhalb eines Monats ab Datum der Verordnung erfolgen)
            </li>
          </ul>
        </td>
        <td>
          Bis zu 6× (durch den Verordner festgelegt); kann in mehreren Apotheken
          eingelöst werden (je nach Anzahl der Einlösemöglichkeiten)
        </td>
        <td>Keine Verlängerung möglich.</td>
      </tr>
      <tr>
        <td>Substitutionsrezept</td>
        <td>
          Gültigkeit festgelegt durch verordnenden GDA:
          <ul>
            <li>Beliebige Dauer ab Beginn des Gültigkeitszeitraums</li>
            <li>
              Wenn kein Datum angegeben: Beginn des Gültigkeitszeitraums + 1 Monat
            </li>
          </ul>
        </td>
        <td>1×</td>
        <td>Keine Verlängerung möglich.</td>
      </tr>
    </tbody>
  </table>
</div>

[1] Ist der Gültigkeitszeitraum überschritten, erhält die zugehörige *Geplante Abgabe* den Status abgelaufen (*stopped*). Das Einlösen eines Rezepts nach Ablauf der Gültigkeit wird durch e-Medikation nicht verhindert. Zu einer abgelaufenen *Geplanten Abgabe* kann aber keine *Durchgeführte Abgabe* mehr gespeichert werden. Die tatsächlich erfolgte Abgabe kann in diesem Fall ohne Verordnungsbezug gespeichert werden.<br>
[2] Die Anzahl der Einlösungen gibt an, wie oft ein Rezept eingelöst werden darf.
<br><br>

#### Status der Durchgeführten Abgabe (MedicationDispense)

Eine [Durchgeführte Abgabe](design_choices.html#durchgeführte-abgabe-atelgaemedmedicationdispensedurchgefuehrteabgabe-medicationdispense) kann folgende Status annehmen (siehe [Use Case Durchgeführte Abgabe schreiben](Sub_UC_eMed_05.html)):

| MedicationDispense.status | Beschreibung |
|--------|------|
| **completed** | Die *Durchgeführte Abgabe* ist abgeschlossen (Einzel- oder Teilabgabe durchgeführt). |
| **cancelled** | Leerabgabe: Der Patient benötigt die Medikation einer *Geplanten Abgabe* nicht. |
| **entered-in-error** | Die *Durchgeführte Abgabe* (bisher *completed* oder *cancelled*) wird aufgrund eines Fehlers storniert. |

<br>
<div>{% include_relative plantuml/workflow_md_status_durchgefuehrteabgabe.svg %}</div>
<br>

#### Abhängigkeiten der *Geplanten Abgabe* und der *Durchgeführten Abgaben*

Die Tabelle zeigt je Zeile einen Fall: links den Status der *Geplanten Abgabe*, rechts den Status der zugehörigen *Durchgeführten Abgaben*. Die Spalten "CDA" nennen den entsprechenden Status der bisherigen e-Medikation. 

Der zugrundeliegende Planeintrag bleibt in allen Fällen *active*, solange sein Einnahmezeitraum nicht überschritten ist. Sein Status hängt nicht vom Status der *Geplanten Abgabe* ab.

| Fall | *Geplante Abgabe* | CDA Verordnung | *Durchgeführte Abgaben* | CDA Abgabe | Beschreibung |
|---|---|---|---|---|---|
| Offen | **active** | OFFEN | keine oder *completed* / *cancelled* | - | Noch nicht alle möglichen Einlösungen sind erfolgt, z.B. bei 6 Einlösungen eines Privatrezepts. |
| Eingelöst | **completed** | EINGELÖST | **completed**, einzelne auch *cancelled* | ABGEGEBEN | Alle möglichen Einlösungen sind erfolgt. |
| Nicht abgegeben | **cancelled** | NICHT_ABGEGEBEN | alle **cancelled** | ABGESETZT | Alle möglichen Einlösungen sind Leerabgaben. Eine Stornierung der Leerabgabe ist möglich. |
| Abgelaufen | **stopped** | ABGELAUFEN | nicht relevant | - | Der Einlösezeitraum ist überschritten. |
| Geplante Abgabe storniert | **entered-in-error** | STORNIERT | keine, oder alle **entered-in-error** | - | Fehlerhafte Eingabe der *Geplanten Abgabe*. |
| Durchgeführte Abgabe storniert | **active** (wieder) | OFFEN | **entered-in-error** | STORNIERT | Fehlerhafte Eingabe der *Durchgeführten Abgabe*. |

<br>

#### Varianten der (Teil-)Abgabe 

*MedicationDispense.type* dokumentiert die Art der Abgabe. Sie hängt von der [Rezeptart](#gültigkeit-von-geplanten-abgaben-basierend-auf-der-rezeptart) (Anzahl der Einlösungen) und vom Use Case ab.

<br>
[![diagram](diagram_durchgefuehrte_abgaben_abgabearten.drawio.svg){: style="width: 100%"}](diagram_durchgefuehrte_abgaben_abgabearten.drawio.svg)

<br>

Für die *Geplante Abgabe* gilt bei allen Varianten dieselbe Regel: Sie bleibt *active*, solange eine Einlösung offen oder nur teilweise erfolgt ist. Nach der letzten möglichen Einlösung setzt die Fachanwendung sie auf *completed*, oder auf *cancelled*, wenn alle Einlösungen Leerabgaben waren.

| Abgabeart | type | quantity | status | *Geplante Abgabe* danach | Beschreibung |
|---|---|---|---|---|---|
| Einzelabgabe (einmalige Einlösemöglichkeit) | FFC (First Fill - Complete) | x Packungen | completed | *completed* | Abgabe abgeschlossen. |
| Vollständige Einzelabgabe (bei mehrmaliger Einlösemöglichkeit) | FFC | x Packungen | completed | *active*, nach der letzten Einlösung *completed* | Je Einlösung wird eine *Durchgeführte Abgabe* erstellt. |
| 1. Teilabgabe | FFP (First Fill - Part Fill) | x Packungen | completed | *active* | Je Teilabgabe wird eine *Durchgeführte Abgabe* erstellt. Die *Geplante Abgabe* kann nicht mehr in einer anderen Apotheke abgegeben werden. |
| Weitere Teilabgabe | RFP (Refill - Part Fill) | x Packungen | completed | *active* | |
| Letzte Teilabgabe | RFC (Refill - Complete) | x Packungen | completed | *active*, nach der letzten Einlösung *completed* | Die Einlösung ist damit abgeschlossen. |
| Besorgerprozess ohne vorherige Teilabgabe | FFP | 0 Packungen | completed | *active* | Arzneimittel bestellt oder magistrale Zubereitung in Vorbereitung, noch nichts ausgegeben. |
| Besorgerprozess nach Teilabgabe | RFP | 0 Packungen | completed | *active* | Wie oben, nach bereits erfolgter Teilabgabe. |
| Leerabgabe beendet Einzelabgabe | FFC | 0 Packungen | cancelled | *active*, nach der letzten Einlösung *cancelled* oder *completed* | Der Patient benötigt das Arzneimittel nicht. |
| Leerabgabe beendet Teilabgabe | RFC | 0 Packungen | cancelled | *active*, nach der letzten Einlösung *cancelled* oder *completed* | Der Patient benötigt die restliche Teilabgabe nicht. Dieser Einlösevorgang ist damit beendet. |
| Notabgabe | FFC | x Packungen | completed | keine vorhanden | Abgabe ohne zugrundeliegende *Geplante Abgabe*. Ein Planeintrag kann nacherfasst werden. |
| OTC-Abgabe (rezeptfrei) | FFC | x Packungen | completed | keine vorhanden | Rezeptfreies Arzneimittel. Ein Planeintrag kann nacherfasst werden. |
