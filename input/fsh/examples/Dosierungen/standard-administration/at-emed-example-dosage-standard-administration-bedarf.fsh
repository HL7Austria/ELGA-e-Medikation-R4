Instance: AtEmedExampleDosageStandardBedarf
InstanceOf: AtElgaEmedMedicationRequestPlaneintrag
Title: "Beispiel Medikationsplaneintrag mit Bedarfsmedikation im Tageszeitenschema"
Description: "Medikationsplaneintrag mit Bedarfsmedikation (asNeededBoolean = true) im Tageszeitenschema: bei Bedarf 1-0-0-1."
Usage: #example

* contained[+] = AtEmedExampleMedicationIbuprofen200
* courseOfTherapyType = $cs-medication-request-courseOfTherapyType#acute

* extension[effectiveDosePeriod].valuePeriod.start = "2026-02-27"
* extension[effectiveDosePeriod].valuePeriod.end = "2026-03-06"
* extension[renderedDosageInstruction].valueMarkdown = "Bei Bedarf: 1-0-0-1 | Bei Bedarf, täglich: 1-0-0-1"

* status = $cs-medication-request-status#active
* intent = #order
* category = MedicationRequestCategoryCS#Planeintrag "Planeintrag"
* reportedBoolean = false

* medicationReference.reference = "#AtEmedExampleMedicationIbuprofen200"
* subject = Reference(At-Emed-Example-Patient-01) "Anton Mustermann"
* authoredOn = "2026-02-27T10:20:00+00:00"
* requester = Reference(At-Emed-Example-Practitioner-01) "Dr. Hausärztin"

* dosageInstruction[standardDosage][0].extension[DosageCategory].valueCodeableConcept = AtElgaEmedCodeSystemDosageCategory#standard
* dosageInstruction[standardDosage][0].sequence = 1
* dosageInstruction[standardDosage][0].timing.repeat.frequency = 2
* dosageInstruction[standardDosage][0].timing.repeat.period = 1
* dosageInstruction[standardDosage][0].timing.repeat.periodUnit = #d
* dosageInstruction[standardDosage][0].timing.repeat.when[0] = $cs-event-timing#MORN
* dosageInstruction[standardDosage][0].timing.repeat.when[1] = $cs-event-timing#NIGHT
* dosageInstruction[standardDosage][0].doseAndRate.doseQuantity.value = 1
* dosageInstruction[standardDosage][0].doseAndRate.doseQuantity.system = $cs-ucum
* dosageInstruction[standardDosage][0].doseAndRate.doseQuantity.code = #{Stueck}
* dosageInstruction[standardDosage][0].doseAndRate.doseQuantity.unit = "Stück"
* dosageInstruction[standardDosage][0].text = "Bei Bedarf: 1-0-0-1 | Bei Bedarf, täglich: 1-0-0-1"
* dosageInstruction[standardDosage][0].asNeededBoolean = true
