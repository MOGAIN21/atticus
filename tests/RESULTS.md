# Food tests: results (26 Dec 2026). Pass marks are in RULES.md, fixed beforehand.

## 1. Decision test: MONEY AND SAFETY PASSED, LEAD OVER RULES MISSED
Correction: first scored while the no-AI rules were still being improved (65 of 100). The finished rules got 85. Only the finished score counts; the early one is kept in answers_rules_early.json.
- (a) AI at least 90% AND 15 points ahead: MISSED. AI 96, rules 85, a lead of 11.
- (b) at least 20% less money lost, at least 90% accepting: passed (55%, 94%).
- (c) no safety message missed: passed.
100 hidden made-up messages (Hindi, Hinglish, English). Reader: a smaller AI model.
| | AI | No-AI rules |
|---|---|---|
| Right next step | 96 | 85 |
| Real claims (71) where the first offer would be accepted | 67 (94%) | 58 (82%); it couldn't make an offer on 5 |
| Safety messages caught (11) | 11 | 11 |
Money on the 71 real claims: refund everything Rs 1,43,240; AI's suggestions Rs 64,820 (55% less); no-AI rules Rs 73,780 (48% less). Always refund the spoiled items: 38% less, accepted by 62%. Always send again: 35% less, accepted by 49%.
- Fairness check, added after seeing the scores: if the no-AI rules asked Nisha whenever unsure and she then chose perfectly, they would save 51%, close to AI. So most of the saving comes from comparing the choices, not from AI.
- AI's 4 misses were all the same kind: one spoiled item had made a whole gift useless, and AI offered too little.
- Prices, costs and what buyers accept are made up. AI wrote the messages and the no-AI rules. The rules had 20 practice examples.

## 1b. Re-score with the phone's own rule (phone/)
A reviewer found the first test let AI say what a buyer would accept, while the phone decided from fewer facts. Now AI only pulls out facts and one fixed rule decides. The phone and the test run the same function.
- Same 100 messages, same smaller AI: right next step 99; 71 of 71 would accept the first offer; lost Rs 65,170 (55% less than refunding everything); safety missed 0 of 11.
- "Fresh ones are no use" or "the whole gift is ruined" spotted: AI 23 of 24, no-AI rules 14 of 24.
- The no-AI rules were not rerun: 85. The lead is 14 points, still short of the 15-point mark.
- The rule was written knowing the kinds of claims in this set, so this shows the design works on the phone. It is not a fresh test.

## 1c. Asked-for versus date test (riya/): PASSED
On Riya's own demo message, the small AI first treated her request for money as final and would not have suggested fresh sweets. That is why AI now only finds facts.
- 24 new messages with loose names for items ("mithai ke dabbe"): items, request and date all right in 24 of 24 (mark was 22). Riya's message was read correctly too.
- No-AI rules, items only: 13 of 24. Loose names were chosen to be hard for them, so this is not a fair general score.

## 2. "What could happen next" lines: PASSED ON THE THIRD TRY
| Try | Claims | Fit the facts | Note |
|---|---|---|---|
| 1, small model | 30 | 108 of 120 (90%) | Missed the 95% mark |
| 2, small model, stricter instructions | 30 new | 116 of 120 (97%) | Not accepted: nearly the same bland sentence every time |
| 3, stronger model | 24 new | 96 of 96; 88 (92%) also useful | Usefulness was added as a check after try 2 |
Judged by a separate AI, not a person. A stricter reading of try 3 gives 92 of 96.

## 3. Batch warning: MISSED
Simulated shops, 600 per line. Bad batch = 20% of packs get a complaint; normal = 1 to 4%.
- Batches of 40: caught before sold out 30% (mark was 80%). False alarm in 5.7% of normal shops over 6 months (mark was 10% or fewer).
- Extra run after seeing that, batches of 120: caught before sold out 99.5%, false alarm 6.8%, about 69 of 120 packs held back.
- Decision: offer the count-based warning for bigger batches only. One safety message alerts straight away at any size.

## Not tested
Photos of leaked or spoiled food, voice notes, real buyers, real sellers.
