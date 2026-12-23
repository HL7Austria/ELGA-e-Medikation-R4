Instance: At-Emed-Example-Parameters-In-GroupIdentifier-Search
InstanceOf: Parameters
Title: "Beispiel $groupidentifier-search Request"
Description: "Beispiel eines Request Body eines $groupidentifier-search mit dem e-Med GroupIdentifier der Geplanten Abgaben aus Journey 01-03."
Usage: #example
* parameter[+].name = "groupidentifier"
* parameter[=].valueString = "WYE82A2G8EEW"

Instance: At-Emed-Example-Parameters-Out-GroupIdentifier-Search
InstanceOf: AtElgaEmedParametersOutGroupIdentifierSearch
Title: "Beispiel $groupidentifier-search Response"
Description: "Beispiel einer Response eines $groupidentifier-search mit 2 offenen Geplanten Abgaben."
Usage: #example
* parameter[groupIdentifierSearchResult].name = "groupIdentifierSearchResult"
* parameter[groupIdentifierSearchResult].resource = At-Emed-Example-Bundle-GroupIdentifier-Search-Result

Instance: At-Emed-Example-Bundle-GroupIdentifier-Search-Result
InstanceOf: AtElgaEmedBundleGroupIdentifierSearchResult
Title: "Beispiel $groupidentifier-search Searchset Bundle"
Description: "Beispiel eines Searchset Bundles mit den 2 Geplanten Abgaben aus Journey 01-03 vor der ersten Einlösung."
Usage: #example

* type = #searchset
* total = 2
* link.relation = "self"
* link.url = "https://example.elga.com/base/$groupidentifier-search"
* entry[GeplanteAbgabe][+].fullUrl = $srGeplanteAbgabe01
* entry[GeplanteAbgabe][=].resource = At-Emed-Journey-01-03-Mr-Geplante-Abgabe-01
* entry[GeplanteAbgabe][=].search.mode = #match
* entry[GeplanteAbgabe][+].fullUrl = $srGeplanteAbgabe02
* entry[GeplanteAbgabe][=].resource = At-Emed-Journey-01-03-Mr-Geplante-Abgabe-02
* entry[GeplanteAbgabe][=].search.mode = #match
* entry[Patient].fullUrl = "https://example.elga.com/base/Patient/At-Emed-Example-Patient-01"
* entry[Patient].resource = At-Emed-Example-Patient-01
* entry[Patient].search.mode = #include
* entry[Authors][+].fullUrl = "https://example.elga.com/base/Practitioner/At-Emed-Example-Practitioner-01"
* entry[Authors][=].resource = At-Emed-Example-Practitioner-01
* entry[Authors][=].search.mode = #include
