#Edit: {
	file: string & !=""
	old:  string
	new:  string
}

#Output: {
	reason: string & !=""
	edits!: [#Edit, ...#Edit]
}

#Example: #Output & {
	reason: "The report step raised KeyError on the verdict 'not tested'; the test renders a report with that verdict."
	edits: [{
		file: "tools/test_tools.py"
		old:  "\n\nif __name__ == \"__main__\":"
		new:  "\n\ndef test_report_renders_a_verdict():\n    assert render({\"verdict\": \"not tested\"})\n\nif __name__ == \"__main__\":"
	}]
}
