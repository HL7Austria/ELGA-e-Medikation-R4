Instance: At-Emed-Journey-02-01-Parameters-In-Dispense-Write
InstanceOf: Parameters
Title: "Beispiel Journey 02-01: $dispense-write Request"
Description: "Beispiel eines Request Body eines $dispense-write mit dem Durchgeführte-Abgaben-Transaction-Bundle."
Usage: #example
* parameter[+].name = "durchgefuehrteAbgaben"
* parameter[=].resource = At-Emed-Journey-02-01-Bundle-Durchgefuehrte-Abgaben-Tx

Instance: At-Emed-Journey-02-01-Parameters-Out-Dispense-Write
InstanceOf: AtElgaEmedParametersOutDispenseWrite
Title: "Beispiel Journey 02-01: $dispense-write Response"
Description: "Beispiel einer Response eines $dispense-write mit 2 persistierten Durchgeführten Abgaben."
Usage: #example
* parameter[durchgefuehrteAbgaben].name = "durchgefuehrteAbgaben"
* parameter[durchgefuehrteAbgaben].resource = At-Emed-Journey-02-01-Bundle-Dispense-Write-Response

Instance: At-Emed-Journey-02-01-Bundle-Dispense-Write-Response
InstanceOf: AtElgaEmedBundleDurchgefuehrteAbgabenWriteResponse
Title: "Beispiel Journey 02-01: Dispense-Write-Response"
Description: "Beispiel eines Transaction-Response Bundles eines $dispense-write mit 2 neuen Durchgeführten Abgaben."
Usage: #example

* type = #transaction-response
* link.url = "https://example.elga.com/base/MedicationDispense/$dispense-write"
* link.relation = #self
// Durchgeführte Abgabe 1
* entry[+].fullUrl = "https://example.elga.com/base/MedicationDispense/At-Emed-Journey-02-01-Md-Durchgefuehrte-Abgabe-01"
* entry[=].resource = At-Emed-Journey-02-01-Md-Durchgefuehrte-Abgabe-01
* entry[=].response.status = "201"
* entry[=].response.location = "https://example.elga.com/base/MedicationDispense/At-Emed-Journey-02-01-Md-Durchgefuehrte-Abgabe-01/_history/1"
* entry[=].response.lastModified = "2026-02-28T11:00:00.204+00:00"
// Durchgeführte Abgabe 2
* entry[+].fullUrl = "https://example.elga.com/base/MedicationDispense/At-Emed-Journey-02-01-Md-Durchgefuehrte-Abgabe-02"
* entry[=].resource = At-Emed-Journey-02-01-Md-Durchgefuehrte-Abgabe-02
* entry[=].response.status = "201"
* entry[=].response.location = "https://example.elga.com/base/MedicationDispense/At-Emed-Journey-02-01-Md-Durchgefuehrte-Abgabe-02/_history/1"
* entry[=].response.lastModified = "2026-02-28T11:00:00.231+00:00"
