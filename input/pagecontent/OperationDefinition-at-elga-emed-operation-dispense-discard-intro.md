{% include schreibende-operations-allgemein.md %}

### Operation spezifische Business Logik

- Ein GDA kann nur von ihm erstellte Durchgeführte Abgaben im Status *completed* oder *cancelled* innerhalb von 21 Tagen stornieren.
- Es kann immer nur die zuletzt gespeicherte Durchgeführte Abgabe storniert werden.
- Die Fachanwendung setzt den Status auf *entered-in-error* und dokumentiert das Datum in `extension:statusChanged`.
- Wird die letztmögliche Durchgeführte Abgabe storniert, setzt die Fachanwendung die Geplante Abgabe wieder auf *active*.

<div class="note-to-balloters" markdown="1">
Dieser Teil der Spezifikation wird noch erarbeitet und im nächsten Ballot zur Verfügung gestellt.
</div>