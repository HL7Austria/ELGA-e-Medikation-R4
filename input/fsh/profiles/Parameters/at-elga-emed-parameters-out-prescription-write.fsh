Profile: AtElgaEmedParametersOutPrescriptionWrite
Parent: Parameters
Id: at-elga-emed-parameters-out-prescription-write
Title: "AT ELGA e-Medikation Parameters Out $prescription-write"
Description: "Profil für den Rückgabewert der $prescription-write Operation."

* obeys at-emed-prescription-write-out-ergebnis

* implicitRules 0..0
* implicitRules ^short =  "Fachliche Begründung: Die Ressource wird nach den Regeln dieses Implementierungsleitfadens interpretiert. Zusätzliche implizite Verarbeitungsregeln werden nicht verwendet."

* parameter ^slicing.discriminator[+].type = #type
* parameter ^slicing.discriminator[=].path = "resource"
* parameter ^slicing.rules = #closed  // als Parameter sind nur OperationOutcome und Bundle erlaubt
* parameter contains
    operationOutcome 0..* MS and
    geplanteAbgaben 0..1 MS

// OperationOutcome(s)
* parameter[operationOutcome] ^short = "Hinweise zu ignorierten Elementen ohne Must-Support-Kennzeichnung (bei Erfolg) bzw. Fehler, der zur Ablehnung der Operation geführt hat (bei Misserfolg)"
* parameter[operationOutcome].modifierExtension 0..0
* parameter[operationOutcome].modifierExtension ^short = "Fachliche Begründung: Es sind keine zusätzlichen Erweiterungen vorgesehen, die die Bedeutung der Ressource oder ihrer Elemente verändern."
* parameter[operationOutcome].name 1..1 MS
* parameter[operationOutcome].name = "operationOutcome"
* parameter[operationOutcome].value[x] 0..0
* parameter[operationOutcome].value[x] ^short = "Fachliche Begründung: Der Parameter transportiert ausschließlich eine Ressource, ein Wert ist nicht vorgesehen."
* parameter[operationOutcome].resource 1..1 MS
* parameter[operationOutcome].resource only AtElgaEmedOperationOutcome
* parameter[operationOutcome].part 0..0
* parameter[operationOutcome].part ^short = "Fachliche Begründung: Verschachtelte Parameter sind nicht vorgesehen."

// Transaction-Response Bundle
* parameter[geplanteAbgaben] ^short = "Transaction-Response Bundle mit den persistierten Geplanten Abgaben (nur bei Erfolg)"
* parameter[geplanteAbgaben].modifierExtension 0..0
* parameter[geplanteAbgaben].modifierExtension ^short = "Fachliche Begründung: Es sind keine zusätzlichen Erweiterungen vorgesehen, die die Bedeutung der Ressource oder ihrer Elemente verändern."
* parameter[geplanteAbgaben].name 1..1 MS
* parameter[geplanteAbgaben].name = "geplanteAbgaben"
* parameter[geplanteAbgaben].value[x] 0..0
* parameter[geplanteAbgaben].value[x] ^short = "Fachliche Begründung: Der Parameter transportiert ausschließlich eine Ressource, ein Wert ist nicht vorgesehen."
* parameter[geplanteAbgaben].resource 1..1 MS
* parameter[geplanteAbgaben].resource only AtElgaEmedBundleGeplanteAbgabenWriteResponse
* parameter[geplanteAbgaben].part 0..0
* parameter[geplanteAbgaben].part ^short = "Fachliche Begründung: Verschachtelte Parameter sind nicht vorgesehen."

// Allgemeine Regeln für alle Parameter
* parameter 1.. MS
* parameter.modifierExtension 0..0
* parameter.modifierExtension ^short = "Fachliche Begründung: Es sind keine zusätzlichen Erweiterungen vorgesehen, die die Bedeutung der Ressource oder ihrer Elemente verändern."
* parameter.name MS

Invariant: at-emed-prescription-write-out-ergebnis
Description: "Es ist entweder das Bundle mit den persistierten Geplanten Abgaben (Erfolgsfall) oder mindestens ein OperationOutcome mit einem Issue der Schwere 'error' oder 'fatal' (Fehlerfall) enthalten, nicht beides. Im Erfolgsfall dürfen OperationOutcomes nur Issues der Schwere 'information' oder 'warning' enthalten."
* severity = #error
* expression = "(parameter.resource.ofType(Bundle).exists() and parameter.resource.ofType(OperationOutcome).issue.where(severity = 'error' or severity = 'fatal').empty()) or (parameter.resource.ofType(Bundle).empty() and parameter.resource.ofType(OperationOutcome).issue.where(severity = 'error' or severity = 'fatal').exists())"
