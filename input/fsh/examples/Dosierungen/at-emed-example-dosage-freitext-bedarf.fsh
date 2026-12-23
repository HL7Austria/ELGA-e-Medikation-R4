Instance: AtEmedExampleDosageFreitextBedarf
InstanceOf: AtElgaEmedMedicationRequestPlaneintrag
Title: "Beispiel Medikationsplaneintrag mit Bedarfsmedikation als Freitext"
Description: "Medikationsplaneintrag mit Bedarfsmedikation, deren Auslöser nur als Freitext vorliegt."
Usage: #example

* contained[+] = AtEmedExampleMedicationIbuprofen200
* courseOfTherapyType = $cs-medication-request-courseOfTherapyType#acute

* extension[effectiveDosePeriod].valuePeriod.start = "2026-02-27"
* extension[effectiveDosePeriod].valuePeriod.end = "2026-03-06"
* extension[renderedDosageInstruction].valueMarkdown = "Bei Schmerzen 1 Stück"

* status = $cs-medication-request-status#active
* intent = #order
* category = MedicationRequestCategoryCS#Planeintrag "Planeintrag"
* reportedBoolean = false

* medicationReference.reference = "#AtEmedExampleMedicationIbuprofen200"
* subject = Reference(At-Emed-Example-Patient-01) "Anton Mustermann"
* authoredOn = "2026-02-27T10:20:00+00:00"
* requester = Reference(At-Emed-Example-Practitioner-01) "Dr. Hausärztin"

* dosageInstruction[freitextDosage].extension[DosageCategory].valueCodeableConcept = AtElgaEmedCodeSystemDosageCategory#freitext
* dosageInstruction[freitextDosage].sequence = 1
* dosageInstruction[freitextDosage].text = "Bei Schmerzen 1 Stück"
