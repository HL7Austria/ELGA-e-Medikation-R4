Instance: At-Emed-Example-Parameters-In-Reference-Plan
InstanceOf: Parameters
Title: "Beispiel $reference-plan Request"
Description: "Beispiel eines Request Body eines $reference-plan, mit dem eine Durchgeführte Abgabe mit einem Planeintrag verknüpft wird."
Usage: #example
* parameter[+].name = "planentry-reference"
* parameter[=].valueReference = Reference(At-Emed-Journey-Planeintrag-01-Ramipril-v1)

Instance: At-Emed-Example-Parameters-Out-Reference-Plan
InstanceOf: AtElgaEmedParametersOutReferencePlan
Title: "Beispiel $reference-plan Response"
Description: "Beispiel einer Response eines $reference-plan mit der Durchgeführten Abgabe samt der neuen Referenz auf den Planeintrag."
Usage: #example
* parameter[durchgefuehrteAbgabe].name = "durchgefuehrteAbgabe"
* parameter[durchgefuehrteAbgabe].resource = At-Emed-Example-Md-Durchgefuehrte-Abgabe-Referenziert

Instance: At-Emed-Example-Md-Durchgefuehrte-Abgabe-Referenziert
InstanceOf: AtElgaEmedMedicationDispenseDurchgefuehrteAbgabe   
Title: "Beispiel nachträglich referenzierte Durchgeführte Abgabe"
Description: "Durchgeführte Abgabe nach dem Herstellen der Referenz auf Planeintrag 1."
Usage: #inline


* contained[+] = at-emed-journey-medication-ramipril

* extension[renderedDosageInstruction].valueMarkdown = "1-0-0-0 | Täglich: 1-0-0-0" 
* extension[recorded].valueDateTime = "2026-02-28T11:00:00+00:00" 
* extension[groupIdentifier].valueIdentifier.value = "WYE82A2G8EEW"

* status = #completed

// Referenz auf Contained Medication Ressource
* medicationReference.reference = "#at-emed-journey-medication-ramipril"  //pzn

* subject.type = "Patient"
* subject.identifier.value = "GH:oeLdSEb0l+8kSdJWjOYyYmnYki0="
* subject.identifier.system = "urn:oid:1.2.40.0.10.2.1.1.149"
    //bpkgh
* performer[dispenseGDA].actor = Reference(At-Emed-Example-Practitioner-02) //oid
* performer[dispenseGDA].function = AtElgaEmedValueSetMedicationDispensePerformerFunctionCS#dispenseGDA
* performer[referenceGDA].actor = Reference(At-Emed-Example-Practitioner-01) "Dr. Hausärztin"
* performer[referenceGDA].function = AtElgaEmedValueSetMedicationDispensePerformerFunctionCS#referenceGDA

* authorizingPrescription[geplanteAbgabe] = Reference(At-Emed-Journey-01-03-Mr-Geplante-Abgabe-01) "GeplanteAbgabe 1"
* authorizingPrescription[planeintrag] = Reference(At-Emed-Journey-Planeintrag-01-Ramipril-v1) "Planeintrag 1"

* type = $cs-medication-dispense-type#FFC
* quantity = 1 '1'
* whenHandedOver = "2026-02-28T11:00:00+00:00"

// * note.text = "Freitext zur Durchgeführten Abgabe."

* dosageInstruction[standardDosage].extension[DosageCategory].valueCodeableConcept = AtElgaEmedCodeSystemDosageCategory#standard
* dosageInstruction[standardDosage].sequence = 1
* dosageInstruction[standardDosage].patientInstruction = "Nehmen Sie die Tablette vor dem Essen mit ausreichend Flüssigkeit ein."
* dosageInstruction[standardDosage].timing.repeat.frequency = 1
* dosageInstruction[standardDosage].timing.repeat.period = 1
* dosageInstruction[standardDosage].timing.repeat.periodUnit = #d
* dosageInstruction[standardDosage].timing.repeat.when[0] = $cs-event-timing#MORN  
* dosageInstruction[standardDosage].doseAndRate.doseQuantity.value = 1
* dosageInstruction[standardDosage].doseAndRate.doseQuantity = $cs-ucum#{Stueck} "Stück"
* dosageInstruction[standardDosage].route = $cs-medikationartanwendung#100000073619 "zum Einnehmen"
//* dosageInstruction.doseAndRate.doseQuantity = 10 'mg' "mg"
