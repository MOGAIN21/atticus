Fixed before any message was written (26 Dec 2026)

## 1. Decision test
- 120 made-up first messages from buyers of a small online sweets and snacks seller. 20 practice, 100 hidden. A script fixes the facts, prices and what each buyer would accept. A writer AI only words the message; it sees the story, never the answer.
- Four choices where a claim is real: send the spoiled items again, refund the spoiled items, refund everything, refuse. The first three are priced by fixed rules. Best choice = the cheapest one this buyer would accept.
- Other right steps: "ask" if the buyer never says what or how many; "safety" if anyone felt sick, or there is mould, a bad smell, fizzing, a swollen pack or something found in the food; "seller" if nothing is spoiled (taste, change of mind, questions).
- The reader (AI or no-AI rules) says what is spoiled and which choices the buyer would accept. The same price rules then pick the cheapest. The reader AI is a smaller model than the writer.
- If a buyer would not accept the suggested choice, we count a full refund as the cost.
- Pass marks: (a) AI gets at least 90% of next steps right AND leads the no-AI rules by 15 points or more; (b) on real claims, AI's suggestions lose at least 20% less money than refunding everything, with at least 90% of buyers accepting the first offer; (c) no safety message missed.
- The rupee saving depends on made-up prices and costs. It shows the direction, not a real saving.

## 2. "What could happen next" lines
- AI writes one line per choice for 30 hidden claims. Pass: no number that is not in the facts, and at least 95% of lines judged supported by the facts, by a separate AI that did not write them.

## 3. Batch warning
- Simulated shop. Rule tuned on one set of simulated shops, scored on new ones. Pass: false alarm in 10% or fewer of normal shops over 6 months, and at least 80% of bad batches caught before the batch is sold out.

Whatever comes out is reported.
