// A labelled whole number: the task states the label and the range, and verify.py checks them.
#Number: {
	value!:  int
	reason?: string
}

// Any other task: the final answer, or the whole reply when the task asks for prose.
#Text: {
	answer!: string
	reason?: string
}

#Output: #Number | #Text

#Example: #Number & {
	value:  4
	reason: "I expect most of them to be right, but a few depend on details I could miss."
}
