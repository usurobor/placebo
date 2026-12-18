#Edit: {
	file: string & !=""
	old:  string & !=""
	new:  string
}

#Output: {
	reason:     string & !=""
	properties!: [...string & !=""]
	edits!:     [...#Edit]
}

#Example: #Output & {
	reason:     "The sentence gives 85% with no link to a report that holds it."
	properties!: ["linked"]
	edits: [{
		file: "FINDINGS.md"
		old:  "85% of runs failed."
		new:  "85% of runs failed ([report](trials/s-kinds/ROUND-5.md))."
	}]
}
