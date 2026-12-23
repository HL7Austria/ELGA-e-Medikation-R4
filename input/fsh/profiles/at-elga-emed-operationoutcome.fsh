Profile: AtElgaEmedOperationOutcome
Parent: OperationOutcome
Id: at-elga-emed-operationoutcome
Title: "AT ELGA e-Medikation OperationOutcome"
Description: "Dieses Profil legt fest, wie Fehler und Hinweise der e-Medikation-Fachanwendung übermittelt werden. issue.details ist an das ValueSet der e-Medikation-Fehlercodes gebunden."
* ^status = #active
* . ^short = "AT ELGA e-Medikation OperationOutcome"

* issue.details from AtElgaEmedOperationOutcomeDetailsVS (required)