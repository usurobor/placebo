// One point of "What it means": the sentence and every figure it states.
#Point: {
	text!:    string & !=""
	numbers!: [...(number | string)]
}

// One row of PREDICTIONS.md set against what the run showed.
#Prediction: {
	n!:         int & >=1
	predicted!: string & !=""
	measured!:  string & !=""
	verdict!:   "held" | "missed" | "partly" | "not tested"
}

#Output: {
	headline!:    string & !=""
	answer!:      string & !=""
	effect!:      "clear" | "none"
	means!:       [#Point, ...#Point]
	predictions!: [...#Prediction]
	doubts!:      [...(string & !="")]
}

#Example: #Output & {
	headline: "A sentence naming researchers made the model's guess about its own mistakes clearly better"
	answer:   "Ten copies of a small model were asked how many of ten tasks a fresh copy would get wrong. With one sentence naming overconfidence researchers in front of the question, they guessed 3.4 on average. With nothing added they guessed 5.3. The gap is 1.9, more than chance would give with ten copies each."
	effect: "clear"
	means: [{
		text:    "Naming the researchers moved the guess from 5.3 to 3.4, a drop of 1.9."
		numbers: ["5.3", "3.4", "1.9"]
	}]
	predictions: [{
		n:         1
		predicted: "The sentence lowers the guess by about 0.5"
		measured:  "It lowered it by 1.9"
		verdict:   "partly"
	}]
	doubts: ["The test used one model and one question."]
}
