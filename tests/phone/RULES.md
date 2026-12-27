# Re-score with the phone's own rule (fixed before the answers came in, 26 Dec 2026)
Why: a reviewer found that in the first test AI itself said which choices a buyer would accept, while the phone decides by a fixed rule from fewer facts. So the first scores did not describe the phone.
Change: AI now only pulls out facts (what is spoiled, what was asked, a date to meet, "a new parcel is no use", "the rest is no use either"). One rule, `suggest` in prototype-refund/src-food/rules.js, picks. The phone and this test both run that same function.
Same 100 hidden messages and the same smaller AI model as before. I knew the kinds of claims when I wrote the rule, so this is a check that the phone works as designed, not a fresh test.
Marks: at least 90% right next step; at least 90% of buyers accept the first offer; at least 20% less lost than refunding everything; no safety message missed.
