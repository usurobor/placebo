// The one schema for a skill in this repository.
// Validate:  cue vet -c -d '#Skill' skills/skill.cue skills/*.json
// A skill is data. The Markdown beside each JSON file is generated from it.

#Skill: {
	name:    =~"^[a-z][a-z0-9-]*$"
	title:   string & !=""
	purpose: string & !="" // one sentence: what the finished work is for
	used_by: [string, ...string]
	claim:   string & !="" // what should be better with this skill than without it
	scorer:  string & !="" // how a trial would measure the claim
	tested:  bool
	properties: [#Property, ...#Property]
}

// One property of the finished work.
#Property: {
	statement: string & !="" // one positive sentence
	why:       string & !="" // what goes wrong without it
	verify: [#Check, ...#Check]
	miss: string & !="" // a real line that lacks the property
	fix:  string & !="" // the same line with the property
}

#Check: {
	by:  "script" | "reader"
	how: string & !=""
}
