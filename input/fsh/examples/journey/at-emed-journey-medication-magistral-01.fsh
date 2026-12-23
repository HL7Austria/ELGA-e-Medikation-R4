Instance: contained-medication-magistral-01
InstanceOf: AtElgaEmedMedicationMagistraleZubereitung
Title: "Beispiel Magistrale Zubereitung (Dexpanthenol-Salbe)"
Usage: #inline
* id = "contained-medication-magistral-01"
// * text.status = #additional
// * text.div = "<div xmlns=\"http://www.w3.org/1999/xhtml\">\n<p>Freitext-Informationen zur magistralen Anwendung.</p>\n</div>"
//* status = #active
//* manufacturer = Reference(AtElgaEmed-Example-Organization-Apo-01) "Amadeus Apotheke"
* form.coding = https://termgit.elga.gv.at/CodeSystem/medikationdarreichungsform#100000073713 "Salbe"
* extension[Rezeptur].valueMarkdown = "Dexpanthenol 5 g, Salbengrundlage 95 g"
* code.text = "Dexpanthenol-5-%-Salbe"
* amount.numerator = 100 'g' "g"
* amount.denominator.value = 1
* ingredient[activeIngredient].itemCodeableConcept = $cs-atc#A11HA30 "Dexpanthenol"
* ingredient[activeIngredient].strength.numerator = 5 'g' "g"
* ingredient[activeIngredient].strength.denominator = 100 'g' "g"
* ingredient[activeIngredient].isActive = true
* ingredient[inactiveIngredient].itemCodeableConcept.text = "Salbengrundlage"
* ingredient[inactiveIngredient].isActive = false
* ingredient[inactiveIngredient].strength.numerator = 95 'g' "g"
* ingredient[inactiveIngredient].strength.denominator = 100 'g' "g"