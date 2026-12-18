#Finding: {
	file:          string & !=""
	property:      string & !=""
	sentence:      string & !=""
	quote:         string & !=""
	quote_file:    string & !=""
	new_property?: string & !=""
}

#Output: {
	findings!:       [...#Finding]
	clean!:          [...string]
	numbers_checked!: int & >=0
}

#Example: #Output & {
	findings: [{
		file:       "README.md"
		property:   "linked"
		sentence:   "The figure 85% is linked to reports that do not contain it."
		quote:      "85% of runs"
		quote_file: "FINDINGS.md"
	}]
	clean: ["GLOSSARY.md"]
	numbers_checked: 12
}
