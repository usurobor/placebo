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

// Code.evidence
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

// Pdf.evidence
#PdfAt: {
	kind:   "pdf"
	url:    =~"^https://[^ ]+$"
	sha256: =~"^[0-9a-f]{64}$"         // the file that was read
	page:   int & >=1
	quote:  string & !=""              // exact words found on that page
	where?: string                     // section, table or figure, for the reader
}

// Web.evidence
#WebAt: {
	kind:      "web"
	url:       =~"^https://[^ ]+$"
	retrieved: =~"^[0-9]{4}-[0-9]{2}-[0-9]{2}$"
	quote:     string & !=""           // exact words found on the page
}

// Run.evidence: something this repository itself produced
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
