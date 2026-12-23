Instance: AtEmedExampleDosageStandardSequenzen
InstanceOf: AtElgaEmedMedicationRequestPlaneintrag
Title: "Beispiel Medikationsplaneintrag mit zwei aufeinanderfolgenden Dosierungsphasen"
Description: "Sequenz 1: 4 Tage 2-0-2-1 (zwei parallele Dosierungsanweisungen), Sequenz 2: 3 Tage 1-0-1-0."
Usage: #example

* contained[+] = AtEmedExampleMedicationIbuprofen200
* courseOfTherapyType = $cs-medication-request-courseOfTherapyType#acute

* extension[effectiveDosePeriod].valuePeriod.start = "2026-01-01"
* extension[effectiveDosePeriod].valuePeriod.end = "2026-01-07"

* status = $cs-medication-request-status#active
* intent = #order
* category = MedicationRequestCategoryCS#Planeintrag "Planeintrag"
* reportedBoolean = false

* medicationReference.reference = "#AtEmedExampleMedicationIbuprofen200"
* subject = Reference(At-Emed-Example-Patient-01) "Anton Mustermann"
* authoredOn = "2026-01-01T10:20:00+00:00"
* requester = Reference(At-Emed-Example-Practitioner-01) "Dr. Hausärztin"

// Sequenz 1: zwei parallele Dosierungsanweisungen
* dosageInstruction[standardDosage][0].extension[DosageCategory].valueCodeableConcept = AtElgaEmedCodeSystemDosageCategory#standard
* dosageInstruction[standardDosage][0].sequence = 1
* dosageInstruction[standardDosage][0].timing.repeat.frequency = 2
* dosageInstruction[standardDosage][0].timing.repeat.period = 1
* dosageInstruction[standardDosage][0].timing.repeat.periodUnit = #d
* dosageInstruction[standardDosage][0].timing.repeat.when[0] = $cs-event-timing#MORN
* dosageInstruction[standardDosage][0].timing.repeat.when[1] = $cs-event-timing#EVE
* dosageInstruction[standardDosage][0].timing.repeat.boundsDuration.value = 4
* dosageInstruction[standardDosage][0].timing.repeat.boundsDuration.unit = "d"
* dosageInstruction[standardDosage][0].timing.repeat.boundsDuration.system = $cs-ucum
* dosageInstruction[standardDosage][0].timing.repeat.boundsDuration.code = #d
* dosageInstruction[standardDosage][0].doseAndRate.doseQuantity.value = 2
* dosageInstruction[standardDosage][0].doseAndRate.doseQuantity.system = $cs-ucum
* dosageInstruction[standardDosage][0].doseAndRate.doseQuantity.code = #{Stueck}
* dosageInstruction[standardDosage][0].doseAndRate.doseQuantity.unit = "Stück"

* dosageInstruction[standardDosage][1].extension[DosageCategory].valueCodeableConcept = AtElgaEmedCodeSystemDosageCategory#standard
* dosageInstruction[standardDosage][1].sequence = 1
* dosageInstruction[standardDosage][1].timing.repeat.frequency = 1
* dosageInstruction[standardDosage][1].timing.repeat.period = 1
* dosageInstruction[standardDosage][1].timing.repeat.periodUnit = #d
* dosageInstruction[standardDosage][1].timing.repeat.when[0] = $cs-event-timing#NIGHT
* dosageInstruction[standardDosage][1].timing.repeat.boundsDuration.value = 4
* dosageInstruction[standardDosage][1].timing.repeat.boundsDuration.unit = "d"
* dosageInstruction[standardDosage][1].timing.repeat.boundsDuration.system = $cs-ucum
* dosageInstruction[standardDosage][1].timing.repeat.boundsDuration.code = #d
* dosageInstruction[standardDosage][1].doseAndRate.doseQuantity.value = 1
* dosageInstruction[standardDosage][1].doseAndRate.doseQuantity.system = $cs-ucum
* dosageInstruction[standardDosage][1].doseAndRate.doseQuantity.code = #{Stueck}
* dosageInstruction[standardDosage][1].doseAndRate.doseQuantity.unit = "Stück"

// Sequenz 2: folgt auf Sequenz 1
* dosageInstruction[standardDosage][2].extension[DosageCategory].valueCodeableConcept = AtElgaEmedCodeSystemDosageCategory#standard
* dosageInstruction[standardDosage][2].sequence = 2
* dosageInstruction[standardDosage][2].timing.repeat.frequency = 2
* dosageInstruction[standardDosage][2].timing.repeat.period = 1
* dosageInstruction[standardDosage][2].timing.repeat.periodUnit = #d
* dosageInstruction[standardDosage][2].timing.repeat.when[0] = $cs-event-timing#MORN
* dosageInstruction[standardDosage][2].timing.repeat.when[1] = $cs-event-timing#EVE
* dosageInstruction[standardDosage][2].timing.repeat.boundsDuration.value = 3
* dosageInstruction[standardDosage][2].timing.repeat.boundsDuration.unit = "d"
* dosageInstruction[standardDosage][2].timing.repeat.boundsDuration.system = $cs-ucum
* dosageInstruction[standardDosage][2].timing.repeat.boundsDuration.code = #d
* dosageInstruction[standardDosage][2].doseAndRate.doseQuantity.value = 1
* dosageInstruction[standardDosage][2].doseAndRate.doseQuantity.system = $cs-ucum
* dosageInstruction[standardDosage][2].doseAndRate.doseQuantity.code = #{Stueck}
* dosageInstruction[standardDosage][2].doseAndRate.doseQuantity.unit = "Stück"
