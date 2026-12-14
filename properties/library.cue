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
#WebAt: {
	kind:      "web"
	url:       =~"^https://[^ ]+$"
	retrieved: =~"^[0-9]{4}-[0-9]{2}-[0-9]{2}$"
	quote:     string & !=""           // exact words found on the page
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

// ---- Contrast: an exemplar of a design property, and an alternative that shows the opposite ----
// The alternative is a contrast, not a verdict of bad design. It may come from a different project.

#Contrast: {
	name:     =~"^[a-z][a-z0-9-]*$"
	property: =~"^[a-z][a-z -]*$"        // a property named in properties/DESIGN.md
	exemplar:    #Side
	alternative: #Side
	difference: string & !=""            // what the exemplar has that the alternative lacks, in one line
	held_out:   bool
}

#Side: {
	label: string & !=""
	shows: [#Evidence, ...#Evidence]     // located facts that show this side has, or lacks, the property
}
