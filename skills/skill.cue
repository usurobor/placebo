// Changes to this file need the maintainer's explicit agreement. The commit carries the trailer
//   Schema-Agreed: <who, date, their words>
// and the workflow fails a commit that changes a .cue file without it.

// The one schema for a skill in this repository.
// Validate:  cue vet -c -d '#Skill' skills/skill.cue skills/*.json
//            cue vet -c -d '#Property' skills/skill.cue skills/properties/*.json
// A skill is data. The Markdown beside each JSON file is generated from it.

#Skill: {
	name:    =~"^[a-z][a-z0-9-]*$"
	title:   string & !=""
	purpose: string & !="" // one sentence: what the finished work is for
	used_by: [string, ...string]
	claim:   string & !="" // what should be better with this skill than without it
	scorer:  string & !="" // how a trial would measure the claim
	tested:  bool
	properties: [#Item, ...#Item]
}

// A skill states a property itself, or uses a shared one from skills/properties/ with its own example.
#Item: #Property | #Use

#Use: {
	use:  =~"^[a-z][a-z0-9-]*$" // file name in skills/properties/, without .json
	miss: string & !=""
	fix:  string & !=""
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
