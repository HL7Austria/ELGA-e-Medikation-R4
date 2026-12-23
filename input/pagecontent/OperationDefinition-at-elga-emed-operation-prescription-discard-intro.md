{% include schreibende-operations-allgemein.md %}

### Operation spezifische Business Logik

- Ein GDA kann nur selbst erfasste Geplante Abgaben innerhalb von 30 Tagen stornieren.
- Es darf keine zugehörige Durchgeführte Abgabe geben, außer alle zugehörigen wurden zuvor storniert.
- Die Fachanwendung setzt den Status auf *entered-in-error*.

<div class="note-to-balloters" markdown="1">
Dieser Teil der Spezifikation wird noch erarbeitet und im nächsten Ballot zur Verfügung gestellt.
</div>