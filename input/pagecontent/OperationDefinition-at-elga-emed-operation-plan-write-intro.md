{% include schreibende-operations-allgemein.md %}

### Operation spezifische Business Logik

- Der Client MUSS den beim $plan-read gelieferten ETag im HTTP-Header `If-Match` übermitteln. Fehlt er oder weicht er vom ETag der aktuell persistierten List-Version ab, wird der Schreibvorgang abgelehnt.
- Neue, geänderte und zu entfernende Planeinträge MÜSSEN im Transaction Bundle enthalten sein. Unveränderte Planeinträge werden in der List nur referenziert.
- Die Fachanwendung prüft die [Konsistenzregeln zwischen List.entry.flags und MedicationRequest-Status](workflowmanagement.html#konsistenzregeln-zwischen-listentryflags-und-medicationrequest-status).

- Das List.date wird von der Fachanwendung als Teil der Transaktion befüllt
- Der Client MUSS im HTTP-Request-Header `If-Match` den ETag übermitteln, den er beim vorangegangenen [$plan-read](OperationDefinition-at-elga-emed-operation-plan-read.html) erhalten hat. Fehlt der Header oder stimmt der ETag nicht mit dem der aktuell persistierten List-Version überein, wird der Schreibvorgang abgelehnt (siehe [Optimistisches Locking mit ETags](design_choices.html#optimistisches-locking-mit-etags)).

<div class="note-to-balloters" markdown="1">
Dieser Teil der Spezifikation wird noch erarbeitet und im nächsten Ballot zur Verfügung gestellt.
</div>