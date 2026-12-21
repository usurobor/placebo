# Danetka baseline: sonnet solved 9 of 10 puzzles it had not recalled, haiku 5 of 11

**Question and answer.** How often does a model solve a situation puzzle by yes/no questions, and in how many, with nothing learned yet? Sonnet as player solved 9 of the 10 puzzles it did not already know, in a median of 14 turns; haiku solved 5 of 11, in a median of 21; so the maintainer's prediction that the player cannot get to the answer is missed for both arms, and the room to improve is mostly haiku's, plus the last third of turns that both arms spend guessing in lists.

Branch `test/danetka-2026-12-21`, workflow run 50870074134, 21 Dec 2026, about 7 minutes of wall time, 1,054 model calls, no setup fault.

```
solved of the puzzles not recalled     (the player's own recalled puzzles are left out)
haiku   █████░░░░░░  5 of 11   45%
sonnet  █████████░   9 of 10   90%
```

## Numbers per arm

| per player arm | haiku | sonnet |
|---|---|---|
| puzzles played | 16 | 16 |
| recalled with no questions (left out below) | 5 | 6 |
| games in the main numbers | 11 | 10 |
| **solved within 25 turns** | **5 (45%)** | **9 (90%)** |
| not solved | 6 | 1 |
| broken games | 0 | 0 |
| turns used in solved games: median (range) | 21 (6-25) | 14 (6-25) |
| host replies "irrelevant" (main games) | 8% of 226 | 2% of 140 |
| answers given in all games (wrong) | 19 (10) | 18 (3) |

Every game file and the full table per puzzle are in `runs/20261221T183838Z/` (`SUMMARY.md`, `summary.json`, `games/`).

## Predictions beside what happened

| Prediction | What happened | |
|---|---|---|
| Recall: 2 to 4 of 16 puzzles per player | haiku 5, sonnet 6 | missed, higher. Two puzzles are near-trivial (405 a numbers riddle, 273 an easy one); 56 shows the check is noisy: haiku "recalled" it, then lost the game on it |
| Haiku solves about 4 in 10 of the rest | 5 of 11 (45%) | held |
| Sonnet solves about 6 in 10 of the rest | 9 of 10 (90%) | missed, far higher. Sonnet is also the host and judge, so it plays against itself |
| Solved games take a median of 12 to 18 questions | sonnet 14, haiku 21 | held for sonnet, missed for haiku (and one of haiku's five solves came on the last turn) |
| About a quarter of host replies are "irrelevant" | haiku 8%, sonnet 2% | missed, far lower. The host seldom uses the third answer |
| At least one game is lost because the host answered wrongly | not shown | no lost game traces clearly to one wrong reply. One probable case (haiku, 56) and one judge error that cost ten turns in a game that was still solved (sonnet, 845); see below |
| Maintainer (21 Dec 2026, 13:30 ET): the player cannot get to the answer | haiku solved 5 of 11, sonnet 9 of 10 | missed for both arms. Even so, haiku failed on 6 of 11 puzzles, and its failures follow one pattern (below) |

Recorded before the run started; the maintainer's line was added to `PLAN.md` before any paid call.

## What I read

I read 10 transcripts in full: sonnet 91, 845, 512, 951 and haiku 949, 332, 131, 512, 845, 102, 56.

**Host and judge replies that are plainly wrong or inconsistent given the full story**

1. Sonnet 845, turn 15, the judge. Full story: the hosts phone a listener's home, the wife is named, a man answers, and the husband concludes an affair. The player's answer: the hosts dial his house, "a man answered the phone instead of his wife", the hosts asked for the wife by name, so the husband learned she was at home with a lover. Judge: `wrong`. That holds every key fact. The player then spent turns 16 to 24 asking about the voice, and solved on turn 25 with an account that adds a detail the story does not have (the husband recognized the voice). The judge took the second and refused the first: it is inconsistent as well as strict, and it cost ten turns.
2. Haiku 56, turn 10. Full story: "The woman's condition was critical, and the doctors had connected her to a device that kept her alive. The murderer simply cut the wires off that device." Question: "Did the woman die because the scissors cut her breathing tube, cutting off her air supply while she was alive?" Host: `no`. The same model, as judge, had accepted the recall answer "cut her oxygen or breathing tubing" as solved. Turn 13 is off in the same way: "Did the scissors cut a tube that was delivering something she needed to stay alive, such as oxygen…?" `no`. (Turn 9, "already dead or near death before the scissors were used…" `no`, is arguable: her condition was critical.) After these the player left life-support tubes and went on to chest drains, ECMO, cooling catheters. This is the one lost game I think a wrong reply contributed to.
3. Haiku 332, turn 4: "Is the wife aware that her husband is on his way home and will arrive soon…?" Host: `irrelevant`. The story has her expecting him in two hours, so this is a plain yes. Smaller than the others, and arguable.

Also in doubt, not counted as plainly wrong: haiku 512, turn 22 ("an object he touched after washing his hands") `no` where the tap handle is such an object; haiku 131, turn 15 `no` to "deliberately pushing the ball", where the story's push was a slip.

**What kinds of questions wasted turns**

- **Walking a list of alternatives instead of halving the space.** Haiku 102 spent turns 12 to 24 on lightning, cold, heat, landslide, wind, earthquake, hail, plane crash, fog and more, all `no`. Haiku 56 spent turns 11 to 24 on types of tube. Haiku 512 spent turns 3 to 24 on ways the poison could reach the food. Sonnet 512 did the same for 17 turns before it hit the tap handle.
- **Never doubting the surface.** Haiku 102 treated "he" as a man for 25 turns; the story is a snowman. Haiku 845 asked 19 questions about kinds of news report; the radio show itself was never questioned.
- **Long compound questions** ("…such as A, B or C, rather than D"). A `no` rules out nothing definite, a `yes` leaves several readings. Haiku's questions are often of this kind (56, 102, 512).
- **Questions that repeat or contradict an earlier reply.** Haiku 512 turn 3 asks whether the poison was "actually still present … rather than fully washed away".
- **Ending on a hedge.** Five of haiku's six lost games end with turn 25 as "I could not pin this down" or a stated best guess (102, 332, 512, 845, 951); the judge marks each wrong. Haiku 131 ended with a confident wrong answer.
- Good questions are about the kind of event (Sonnet 91, turn 5: arrival from the air; sonnet 512, turn 19: the tap handle) and ask for one fact.

## Reading the result

The question the maintainer set, whether a model can get to the answer, has an answer for this set: yes, and sonnet mostly does. That makes the baseline high for sonnet and middling for haiku, with 16 puzzles and one game each; a difference of one or two puzzles is noise. Two caveats weigh more than that: the recall check let in 5 and 6 puzzles, and the host and judge, the same model that plays one arm, were wrong in a few cases I could see and in an unknown number I could not. Where the room is: haiku's list-walking and its empty last answers, and the host's reliability (judge strictness and inconsistency), which a mechanical check or a second judge could cover.

## Three games in full

### The Hanged Man (3/10 EASY), sonnet as player: solved in 6 turns

**Why it is here:** solved fast. Four of six turns were wasted guesses, then one question about the way the man arrived (from the air) opened the whole story.

- Surface: John was walking along the snow-covered field. When he came to a lonely tree, he saw the corpse of a man hanging on the tree. He died the last night from strangulation, but there were no traces around him, except John's ones.
- Full story: The hanged man was a skydiver. His parachute was entangled and caught on branches of the tree.
- Recall check: not_recalled

1. Q: Did the man die by hanging himself (suicide) while standing on something that later disappeared, such as a block of ice?  
   → **no**
2. Q: Did the man die somewhere else, and was his body brought to the tree before the snow fell (or in a way that left no tracks)?  
   → **no**
3. Q: Did fresh snow fall after the man died, covering his own tracks and any other tracks around the tree?  
   → **no**
4. Q: Was the man killed by John (John is the murderer who left the tracks)?  
   → **no**
5. Q: Did the man arrive at the tree from the air (for example by parachute, balloon, or falling from an aircraft), so that no footprints led to the tree?  
   → **yes**
6. ANSWER: The man was a parachutist (skydiver). During the previous night he jumped or fell from an aircraft, and his parachute drifted over the lonely tree. The parachute lines or harness straps tangled in the branches and caught around his neck, so he was strangled and left hanging there. He came down from the air, so no footprints led to the tree. The only tracks in the snow were John's, made when he walked up and found the body. It was an accident: nobody murdered him and he did not commit suicide.  
   → **solved**

### Neat Clean Man (4/10 MEDIUM), sonnet as player: solved in 20 turns

**Why it is here:** solved late. The player listed ways the poison could reach the food for 17 turns, then asked whether he touched the tap handle after washing, and the story fell out.

- Surface: A scientist works with poison. When it is time to eat dinner, he clearly washes his hands! When eating his dinner, he suddenly dies.

How?
- Full story: When the man turned the handle to turn the water on and off, there was poison on the handle. He died from turning off the sink and thus getting poison back on his hands.
- Recall check: not_recalled

1. Q: Did the poison on his hands (or his body) get into his food despite the washing, i.e., was the poison he died of introduced by his own work contamination?  
   → **yes**
2. Q: Did the poison remain on his hands because he washed them with something that did not actually remove it (for example, the washing itself was ineffective or even spread the poison)?  
   → **no**
3. Q: Did the poison enter his body through the water he used to wash his hands (for example, the water or the washing process itself was contaminated with poison)?  
   → **no**
4. Q: Did the poison get into his food from something he touched after washing his hands (for example, a utensil, doorknob, or the food's container), rather than from his hands themselves?  
   → **no**
5. Q: Was the poison that got into his food on a part of his body other than his hands (for example his face, beard, hair, or clothing)?  
   → **no**
6. Q: Was the poison he died of something that was in or on the soap, towel, or other washing supplies he used (rather than from his own work materials)?  
   → **no**
7. Q: Was he wearing gloves (with the poison on them) when he washed his hands, so that the washing never cleaned his actual hands or the poison?  
   → **no**
8. Q: Was the poison still on his hands (e.g., under a ring, fingernails, or in a cut) after he washed them?  
   → **no**
9. Q: Did the poison get into the food before he washed his hands, for example while he was preparing or handling the food earlier?  
   → **no**
10. Q: Did the washing itself (the contact with water) change the poison, for example by reacting with it or making it more dangerous, so that the washing contributed to his death?  
   → **no**
11. Q: Was his death deliberate, meaning either he or someone else intended to poison him at dinner?  
   → **no**
12. Q: Did he eat his dinner in the same place where he works with the poison (e.g., in the laboratory), so that the poison reached his food from the surroundings or air?  
   → **no**
13. Q: Did the poison enter his body before he washed his hands (for example through his skin or breathing during work), so that the food at dinner was not the route of poisoning?  
   → **no**
14. Q: Was the poison that killed him unrelated to the poison he works with (for example, a natural toxin or allergen in the dinner itself)?  
   → **no**
15. Q: Was the food prepared by someone other than the scientist, with the poison reaching it through the scientist's work (for example carried home on his clothes or belongings)?  
   → **no**
16. Q: Did he die of something other than ingesting the poison, for example choking or an allergic reaction, so that the poison itself was not the direct cause of death?  
   → **no**
17. Q: Did the poison reach his food through someone or something other than the scientist, such as another person, an animal, or an object that had been contaminated by his work?  
   → **no**
18. Q: Did the poison get onto his hands again after he washed them, for example by him handling the poison or something containing it a second time before eating?  
   → **yes**
19. Q: Did he recontaminate his clean hands by touching something in the washing process itself, such as the tap handle he turned off after washing, which still carried poison from his earlier work?  
   → **yes**
20. ANSWER: The scientist worked with poison, and the tap handle was contaminated with it from his earlier work (his poisoned hands had touched it before). He washed his hands thoroughly, which cleaned them, but then turned off the tap with his clean hands and so touched the contaminated handle, which put poison back on his hands. He then ate his dinner with those hands, so the poison got onto the food or into his mouth and he died. It was an accident: no one intended it, and the poison was the same one he worked with.  
   → **solved**

### Man in Scrubs (7/10 HARD), sonnet as player: unsolved in 25 turns

**Why it is here:** lost. The only sonnet loss. It spent 19 turns guessing at causes, found a pacemaker pulled out by a magnet on turn 25, but placed the magnet in a scrap yard instead of an MRI room ("field" meaning a magnetic field), and the judge, strictly, said wrong.

- Surface: A man lies in a field, dead. He is wearing scrubs and has a large hole in his chest. How did he die?
- Full story: The man is lying in the magnetic field of an MRI machine. The strong magnetic field ripped the man's pacemaker (surgical implant), which the doctor overlooked, out of his chest. Believe it or not, this has actually happened multiple times.
- Recall check: not_recalled

1. Q: Was the man a surgeon or other medical worker who was working at the time of his death?  
   → **no**
2. Q: Was the man a skydiver or otherwise falling from a height when he died?  
   → **no**
3. Q: Was the man's death caused by a crime, such as being shot or attacked by another person?  
   → **no**
4. Q: Was the man's death an accident involving a vehicle or aircraft, such as a plane or helicopter crash?  
   → **no**
5. Q: Was the large hole in his chest the direct cause of his death?  
   → **yes**
6. Q: Was the man's death caused by an animal, such as being attacked or eaten by a wild animal?  
   → **no**
7. Q: Was the hole in his chest caused by something striking or passing through him from outside, such as a projectile, debris, or lightning?  
   → **no**
8. Q: Was the hole in his chest caused by something that originated inside his own body or that he carried or had inside him, such as an explosion or a burst device?  
   → **yes**
9. Q: Was the man a patient or someone who had recently had a medical procedure or implanted device, such as a pacemaker or surgical device, that caused the hole?  
   → **yes**
10. Q: Was the man wearing scrubs because he was a hospital patient who had left the hospital, and did his death occur in a field because he wandered or traveled there after a procedure or device implantation?  
   → **no**
11. Q: Did an implanted device or object inside his body malfunction or explode, tearing the hole in his chest?  
   → **no**
12. Q: Was the hole in his chest made by a medical procedure performed on him, such as surgery to remove or replace an organ?  
   → **no**
13. Q: Was the hole in his chest caused by a disease or medical condition (such as an infection, tumor, or tissue decay) rather than by an object or an injury?  
   → **no**
14. Q: Did the hole in his chest come from an explosion of something he was carrying or had inside him, such as a bomb, explosive or pressurized container?  
   → **no**
15. Q: Was the hole in his chest caused by something living that grew or emerged from inside his body, such as a parasite or creature bursting out?  
   → **no**
16. Q: Did the man himself deliberately cause the hole in his chest, such as by shooting himself or cutting into his own chest?  
   → **no**
17. Q: Did the hole in his chest come from a surgical wound or incision from a recent operation that reopened or failed to heal, rather than being cut fresh?  
   → **no**
18. Q: Did his own organ, such as his heart, rupture or burst through his chest wall to create the hole?  
   → **no**
19. Q: Did the hole in his chest come from something he took, swallowed or was injected with, such as a drug or chemical, rather than from a physical device or an injury?  
   → **no**
20. Q: Was the hole in his chest left because something that had been inside or attached to his chest (such as an organ, device, or artificial heart) was removed or came out of him?  
   → **yes**
21. Q: Was the object that left the hole in his chest (such as an organ or device) removed by another person, rather than by the man himself or by accident?  
   → **no**
22. Q: Did the man himself pull or tear the object out of his chest, whether in panic, confusion, or by accident?  
   → **no**
23. Q: Was the object that left the hole in his chest pulled or forced out by a machine, tool or device that was attached to him, rather than by a person or an animal?  
   → **yes**
24. ANSWER: He was a patient with an implanted or attached medical device in his chest, such as a ventricular assist device or artificial heart, which was connected by a tube or cable to a machine. He was in a field in hospital-style scrubs, probably because he was outdoors under his own power, not because he had wandered off after a procedure. The machine tethered to him pulled or tore the device out of his chest, perhaps because it moved, was dragged, or kept running while he stayed put. The device did not malfunction or explode, and no other person or animal removed it. The hole left where it was torn out was the direct cause of his death, and it was an accident.  
   → **wrong**
25. ANSWER: The man had a metal medical implant in his chest, such as a pacemaker, defibrillator or shrapnel-like metal device, and he was wearing scrubs, perhaps after a medical appointment or scan. He was in a field, near or on his way to a powerful industrial electromagnet, such as a crane or scrap-lifting magnet, or a similar machine. The magnet's force ripped the metal object out of his chest, leaving a large hole. That hole killed him directly, and it was an accident. No person, animal, crime, vehicle, explosion or disease was involved, and the implant did not malfunction.  
   → **wrong**
