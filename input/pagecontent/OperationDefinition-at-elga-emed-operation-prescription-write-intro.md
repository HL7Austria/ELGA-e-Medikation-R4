{% include schreibende-operations-allgemein.md %}

### Operation spezifische Business Logik

- Arzneimittel und Dosierung MÜSSEN mit dem über `basedOn` referenzierten Planeintrag identisch sein.
- Der Status jeder Geplanten Abgabe MUSS *active* sein.
- Entweder alle oder keine der Geplanten Abgaben im Bundle enthalten einen e-Med GroupIdentifier. Fehlt er, vergibt die Fachanwendung einen gemeinsamen.

<div class="note-to-balloters" markdown="1">
Dieser Teil der Spezifikation wird noch erarbeitet und im nächsten Ballot zur Verfügung gestellt.
</div>