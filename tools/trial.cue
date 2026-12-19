// What tools/trial.py and tools/report.py read: a trial.yaml (#Trial) and one record of a run's calls.jsonl (#Call).
// Checked by tools/test_tools.py with `cue vet -c -d '#Trial' tools/trial.cue <file>`. Closed: a field not named here is an error.

// An arm is its text alone, or {label, text}.
#Arm: string | {
	label?: string
	text?:  string
}

#Number: {
	label!: string // the word before the number in the reply, e.g. COUNT
	min?:   int
	max?:   int
	truth?: number
}

// A task has an id, a prompt and exactly one scored kind. _kinds is open so that it only adds the exclusions; #Task stays closed.
_kinds: {number: #Number, answer?: _|_, also?: _|_, integer?: _|_, judge?: _|_} |
	{answer: string, also?: [...string], number?: _|_, integer?: _|_, judge?: _|_} |
	{integer: int, number?: _|_, answer?: _|_, also?: _|_, judge?: _|_} |
	{judge: string, number?: _|_, answer?: _|_, also?: _|_, integer?: _|_}

#Task: {
	id!:     string
	prompt!: string
	label?:  string
	pool?:   string
	group?:  string
	vars?: [string]: string
	number?:  #Number
	answer?:  string
	also?:    [...string]
	integer?: int
	judge?:   string
} & _kinds

#Comparison: {
	task!:    string // a task id or a pool id
	arm!:     string
	against!: string
}

#Trial: {
	question?: string // report.py falls back to the folder name
	solver?: {
		model?:     string
		tools?:     [...string]
		max_turns?: int
		system?:    string | null
	}
	repeats?: int & >=1
	suffix?:  string
	arms!: {
		none?: #Arm // trial.py stops without it; report.py compares with the first arm when it is absent (envelope and quota runs)
		[string]: #Arm
	}
	pools?: [string]: string // pool id: the label shown for the pooled tasks
	tasks!: [#Task, ...#Task]
	main?: [...#Comparison]
	dropped?: [...{
		#Comparison
		why!: string
	}]
	limits?: [...string]
	judge?: model?: string
}

// One line of calls.jsonl. Which of value, right, outcome and answer is present depends on the task's kind; a failed call has `error`.
#Call: {
	task!:   string
	arm!:    string
	repeat!: int
	prompt?: string
	reply?:  string
	value?:  number | null
	right?:  bool
	outcome?: "correct" | "wrong" | "unknown" | "no-answer" | "error"
	answer?: string
	error?:  string
	turns?:  int | null
	cost_usd?: number | null
	attempts?: int
	models?: [...string]
	judge?: {
		verdict?:  string | null
		cost_usd?: number | null
		error?:    string
	}
}
