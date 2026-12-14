// Changes to this file need the maintainer's explicit agreement. The commit carries the trailer
//   Schema-Agreed: <who, date, their words>
// and the workflow fails a commit that changes a .cue file without it.

// The property library: properties used across skills, each with typed parameters.
// A property here is a type. An instance of it is data that a script can resolve
// and a reader can then judge.
//
// A file holds a list of instances.
// Validate:  cue vet -c -d '#EvidenceList' properties/library.cue properties/examples/evidence-*.json
//            cue vet -c -d '#GitRepoCheckList' properties/library.cue properties/examples/git-repo-*.json

// ---- Evidence: a claim and where a reader can see it hold ----------------
// Script: resolve the locator and return the exact text found there.
// Reader: does that text support the claim?

#EvidenceList: [...#Evidence]

#Evidence: {
	claim: string & !=""
	at:    #CodeAt | #PdfAt | #WebAt | #RunAt
}

// Evidence.code
#CodeAt: {
	kind:   "code"
	repo:   =~"^https://[^ ]+$"        // clone URL
	commit: =~"^[0-9a-f]{7,40}$"
	path:   string & !=""
	lines: {
		begin: int & >=1
		end:   int & >=begin
	}
}

// Evidence.pdf
#PdfAt: {
	kind:   "pdf"
	url:    =~"^https://[^ ]+$"
	sha256: =~"^[0-9a-f]{64}$"         // the file that was read
	page:   int & >=1
	quote:  string & !=""              // exact words found on that page
	where?: string                     // section, table or figure, for the reader
}

// Evidence.web
// The quote and its attribution are the evidence and stay readable if the page disappears.
// The URL is how the quote is verified while the page lives; the archive is a second place to verify it.
#WebAt: {
	kind:       "web"
	quote:      string & !=""          // the source's exact words, chosen to carry the fact; under 15 words
	title?:     string                 // the page or document the words come from
	publisher?: string                 // who published it
	url:        =~"^https://[^ ]+$"
	retrieved:  =~"^[0-9]{4}-[0-9]{2}-[0-9]{2}$" // the day the quote was last seen on the page
	archive?:   =~"^https://[^ ]+$"    // an archived copy of the page, if one is known
}

// Evidence.run: something this repository itself produced
#RunAt: {
	kind:   "run"
	commit: =~"^[0-9a-f]{7,40}$"
	path:   string & !=""
}

// ---- GitRepo: facts about a repository, checked by script alone ----------

#GitRepoCheckList: [...#GitRepoCheck]

#GitRepoCheck: #GitRepoAlive | #GitRepoLicensed

// GitRepo.alive
#GitRepoAlive: {
	property:      "git-repo.alive"
	repo:          =~"^https://[^ ]+$"
	within_months: int & >=1
}

// GitRepo.licensed
#GitRepoLicensed: {
	property: "git-repo.licensed"
	repo:     =~"^https://[^ ]+$"
}

// ---- Redesign: one case of a design that its own authors replaced --------
// The verdict "before is worse" comes from outside this project.

#Redesign: {
	name:      =~"^[a-z][a-z0-9-]*$"
	title:     string & !=""
	kind:      string & !=""             // what sort of thing: schema, validator, API, configuration language, ...
	relation:  "same purpose" | "framework" | "language or spec"   // how close its subject is to a library of composable checks
	before: #Version
	after:  #Version
	flaw:      string & !=""             // what was wrong before, in one line
	principle: string & !=""             // the design principle the authors' reasons point to, in their terms where possible
	verdict_by: "authors" | "catalogue" | "constructed"
	reasons: [#Evidence, ...#Evidence]   // the stated reasons, each located
	held_out: bool                       // true: kept away from rubric tuning
}

#Version: {
	label: string & !=""
	at:    #CodeAt | #WebAt              // where the version can be read; the code itself is not copied here
}

// ---- Property: one type for every property, atom or compound --------------
// The names are logic's: an atomic proposition cannot be split; a compound one is built from others.
// An atom is settled by checks. A compound is settled by other properties.
// Both answer the same question about a subject: pass, fail or unknown, with evidence.
// So a compound can be a part of another compound.

#Name: =~"^[a-z][a-z-]*(\\.[a-z][a-z_-]*)+$" // family.member, or family.member.part

#Property: #Atom | #Compound

// The statement is the whole property: precise enough to judge a subject by, and the only thing a reader is asked.
// An atom says who settles it: a reader, or a script, which is then the definition.
// Examples of passing and failing subjects live in the casebook, outside the atom.
#Atom: #ReaderAtom | #ScriptAtom

#ReaderAtom: {
	statement: string & !="" // one positive sentence
	why:       string & !=""
	by:        "reader"
}

#ScriptAtom: {
	statement: string & !=""
	why:       string & !=""
	by:        "script"
	script:    string & !="" // path of the script that settles it
}

// A compound holds when every part holds. Its parts are the properties in the directories beneath it;
// the file lists none. A property's name is its path. Both are read from the directory tree (properties/load.py).
#Compound: {
	statement: string & !=""
	why:       string & !=""
}

// ---- Case: one subject that passes or fails one property -------------------
// A case lives in its property's directory, so it does not name the property. The same type serves two directories:
// cases/ is shown to a model to teach the property; tests/ is never shown, and its verdicts are what a run is scored on.

#Case: {
	subject:   string & !=""
	kind:      "same purpose" | "framework" | "language or spec" // how close the subject is to a library of checks
	article:   =~"^https://[^ ]+$" // an encyclopedia article on the subject: the check for case.established
	verdict:   "pass" | "fail"
	mechanism: string & !="" // how the subject passes or fails, in a few words; cases are compared on it
	receipt:   #Receipt
}

// The quote and who said it are the receipt. The address is how to check it;
// if the address is lost the quote remains, unverifiable.
#Receipt: {
	claim: string & !="" // what the quote shows, in our words
	quote: string & !="" // the source's exact words
	from:  string & !="" // document and publisher
	verify: {
		url:       =~"^https://[^ ]+$"
		retrieved: =~"^[0-9]{4}-[0-9]{2}-[0-9]{2}$"
	}
}

// ---- Assessment: findings about one subject --------------------------------
// Only atoms are recorded. A compound's verdict is derived from its parts by
// precedence: fail, then unknown, then pass. The parts' evidence is kept.

#Assessment: {
	subject: {
		name:      string & !=""
		relation?: "same purpose" | "framework" | "language or spec"
		article?:  =~"^https://[^ ]+$" // an encyclopedia article on the subject: the check for case.established
	}
	findings: [#Finding, ...#Finding]
	held_out: bool
}

// A pass or a fail is a verdict only with its receipt. An unknown may stand alone.
// A reader asked to judge a subject returns one #Finding as JSON, and nothing else.
#Finding: #Decided | #Undecided

#Decided: {
	property:   #Name
	verdict:    "pass" | "fail"
	mechanism?: string & !="" // how the subject passes or fails, in a few words; cases are compared on it
	shows: [#Evidence, ...#Evidence]
}

#Undecided: {
	property: #Name
	verdict:  "unknown"
	shows: [...#Evidence]
}
