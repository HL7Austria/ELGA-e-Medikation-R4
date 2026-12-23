Instance: At-Emed-Journey-07-03-Mr-Geplante-Abgabe-03-vPOST
InstanceOf: AtElgaEmedMedicationRequestGeplanteAbgabe
Title: "Beispiel Journey 07-03: Geplante Abgabe 1 (Request)"
Description: "Bildet eine Geplante Abgabe von Metagelan-Tropfen mit Dosierungsanweisungen gemäß zugehörigem Planeintrag ab, wie sie vom Client übermittelt wird."
Usage: #inline

// R5 Backports
* extension[effectiveDosePeriod].valuePeriod.start = "2026-03-22"

* status = $cs-medication-request-status#active
* intent = http://hl7.org/fhir/CodeSystem/medicationrequest-intent#order
* category[mrcategory] = MedicationRequestCategoryCS#GeplAbgabe "Geplante Abgabe"
* category[recipetype] = $cs-medication-rezeptart#KASSEN "Kassenrezept"

// Referenz auf die ASP-Liste (conditional reference)
* medicationReference.reference = "Medication?code=https://termgit.elga.gv.at/CodeSystem/asp-liste|4467812&code:text=METAGELAN%20TR%20500MG%2FML"

* subject.type = "Patient"
* subject.identifier.value = "GH:oeLdSEb0l+8kSdJWjOYyYmnYki0="
* subject.identifier.system = "urn:oid:1.2.40.0.10.2.1.1.149"

* authoredOn = "2026-03-22T16:10:00+00:00"
* requester.identifier.system = "urn:ietf:rfc:3986"
* requester.identifier.value = "urn:oid:1.2.40.0.34.99.4613.4"
// TODO: zusätzliche logische Referenz: reference.identifier 

// ASW 11.10.2026 TODO sollte diese Referenz versionsspezifisch sein?
//* basedOn.reference = $rrPlaneintrag03v2 // Reference(Planeintrag-03-Wirkstoff-Metamizol-v2) "Planeintrag 3"
* basedOn.reference = $rrPlaneintrag03

* groupIdentifier.value = "WYE82A2G8EEW"

// * note.text = "Freitext zur Geplanten Abgabe (Info von Arzt an Apotheke)."

* dosageInstruction[standardDosage].extension[DosageCategory].valueCodeableConcept = AtElgaEmedCodeSystemDosageCategory#standard
* dosageInstruction[standardDosage].sequence = 1
* dosageInstruction[standardDosage].patientInstruction = "Nehmen Sie die Tropfen nach dem Essen ein."
* dosageInstruction[standardDosage].timing.repeat.frequency = 4
* dosageInstruction[standardDosage].timing.repeat.period = 1
* dosageInstruction[standardDosage].timing.repeat.periodUnit = #d
* dosageInstruction[standardDosage].timing.repeat.when[0] = $cs-timing#MORN
* dosageInstruction[standardDosage].timing.repeat.when[+] = $cs-timing#NOON
* dosageInstruction[standardDosage].timing.repeat.when[+] = $cs-timing#EVE
* dosageInstruction[standardDosage].timing.repeat.when[+] = $cs-timing#NIGHT
* dosageInstruction[standardDosage].doseAndRate.doseQuantity.value = 40       
* dosageInstruction[standardDosage].doseAndRate.doseQuantity = $cs-ucum#{Tropfen} "Tropfen"

* dispenseRequest.validityPeriod.end = "2026-04-20"
* dispenseRequest.numberOfRepeatsAllowed = 0
* dispenseRequest.quantity.value = 2
* dispenseRequest.quantity.unit = "Packung"


