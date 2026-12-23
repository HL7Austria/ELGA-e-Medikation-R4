{% include schreibende-operations-allgemein.md %}

### Operation spezifische Business Logik

- Die Fachanwendung prüft, ob `type` einen zulässigen Wert hat.
- Die Anzahl der Durchgeführten Abgaben mit `type` FFC oder RFC darf die laut Geplanter Abgabe zulässigen Einlösungen nicht überschreiten.
- Sind keine weiteren Einlösungen möglich, setzt die Fachanwendung die Geplante Abgabe auf *completed*, oder auf *cancelled*, wenn alle Einlösungen Leerabgaben waren.
- Beim Zugriff ohne ELGA-Kontaktbestätigung sind nur Durchgeführte Abgaben zum vorliegenden e-Med GroupIdentifier zulässig.

<div class="note-to-balloters" markdown="1">
Dieser Teil der Spezifikation wird noch erarbeitet und im nächsten Ballot zur Verfügung gestellt.
</div>