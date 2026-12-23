Extension: AtElgaEmedExtensionPatientModified
Id:  at-elga-emed-extension-patient-modified
Title: "AT ELGA e-Medikation Extension Patient Modified"
Description: "AT ELGA e-Medikation Extension, die angibt, ob in einer Ressource eine Änderung vom Patienten veranlasst wurde. Die Extension sagt nicht aus, ob der Patient selbst oder eine Vertretung gehandelt hat, und belegt keine Berechtigung. Die Ausübung der Teilnehmerrechte ist in UC_eMed_06 (Teilnehmerrechte ausüben) beschrieben, die Zugriffssteuerung in der Lösungsarchitektur (https://dev.elga.gv.at/apis/emed/latest/emed-fhir-anbindung/)."
Context: List
* value[x] 1..1
* value[x] only boolean
* valueBoolean MS
* url MS