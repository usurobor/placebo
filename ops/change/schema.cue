#Edit: {
	file: string & !=""
	old:  string
	new:  string
}

#Output: {
	reason:     string & !=""
	properties!: [...string & !=""]
	test_edits!: [...#Edit]
	edits!:     [...#Edit]
}

#Example: #Output & {
	reason:     "The sentence gives 85% with no link to a report that holds it."
	properties: ["linked"]
	test_edits: []
	edits: [{
		file: "FINDINGS.md"
		old:  "85% of runs failed."
		new:  "85% of runs failed ([report](trials/s-kinds/ROUND-5.md))."
	}]
}
