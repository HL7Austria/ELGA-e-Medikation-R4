Instance: AtElgaEmedReferencePlan
InstanceOf: OperationDefinition
Title: "AT ELGA e-Medikation Operation für $reference-plan"
Description: "Operation für das Verknüpfen von durchgeführten Abgaben und Planeinträgen."
Usage: #definition
* id = "at-elga-emed-operation-reference-plan"
* name = "AtElgaEmedReferencePlan"
* status = #draft
* kind = #operation
* affectsState = true  // Ändert den Zustand am Server;
* system = false       
* type = false   
* instance = true
* resource[+] = #MedicationDispense
* code = #reference-plan

* parameter[+]
* parameter[=].name = #planentry-reference
* parameter[=].use = #in
* parameter[=].min = 0
* parameter[=].max = "1"
* parameter[=].documentation = "Referenz auf den Planeintrag, mit dem die Durchgeführte Abgabe verbunden werden soll. Eine bereits vorhandene Referenz wird ersetzt. Darf nicht gemeinsam mit *remove-reference* angegeben werden."
* parameter[=].type = #Reference
* parameter[=].targetProfile[+] = Canonical(AtElgaEmedMedicationRequestPlaneintrag)

* parameter[+]
* parameter[=].name = #remove-reference
* parameter[=].use = #in
* parameter[=].min = 0
* parameter[=].max = "1"
* parameter[=].documentation = "Mit dem Wert true wird die Referenz auf den Planeintrag aus der Durchgeführten Abgabe entfernt. Darf nicht gemeinsam mit *planentry-reference* angegeben werden."
* parameter[=].type = #boolean

* parameter[+]
* parameter[=].name = #return
* parameter[=].use = #out
* parameter[=].min = 1
* parameter[=].max = "1"
* parameter[=].documentation = "Der *return* Parameter enthält je nach Erfolg der Operation entweder die Durchgeführte Abgabe, zu der die Referenz auf den Planeintrag hinzugefügt bzw. von der sie entfernt wurde, so wie sie nach dem Ausführen der Operation am Server persistiert ist, oder ein OperationOutcome mit dem Fehler, der zur Ablehnung der Operation geführt hat."
* parameter[=].type = #Resource
* parameter[=].targetProfile[+] = Canonical(AtElgaEmedParametersOutReferencePlan)
