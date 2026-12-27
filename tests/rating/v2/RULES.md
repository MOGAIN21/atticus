# Smarter refund rating (written before scoring, 27 Dec 2026)
Problem with version 1: pass or fail. Paying Rs 1 too much scores the same as paying three times too much, and one lucky complaint gives 100.
Versions compared, each complaint scored 0 to 100, then averaged:
- V1 pass/fail: 100 if the customer accepted and it cost no more than what went wrong, else 0.
- V2 fair price: 0 if not accepted. Otherwise value of what went wrong / what it cost the merchant, at most 100.
- V3 best choice: 0 if not accepted. Otherwise cost of the cheapest choice this customer would accept / what it cost.
  V3 needs to know what the customer would have accepted. A real shop never knows that, so V3 is only a yardstick.
Few complaints: add 5 imaginary complaints at the average of similar shops, so 2 good results do not show as 100.
Test on simulated merchants: each follows its own random mix of the choices on the 71 made-up claims.
- Better = closer to the merchant's long-run rating with few complaints, and tracks avoidable loss more closely.
- Avoidable loss = what it cost beyond the best choice. An unaccepted offer counts as a full refund.
- It must still give 0 for refusing everyone, and refusing must never raise it.
Limits: simulated acceptance and simulated merchants. Whatever comes out is reported.

## Second round (written after seeing round 1, before scoring round 2)
Round 1: V2 was worse than V1. It gave 55 to refunding everything and followed avoidable loss less closely (-0.76 against -0.96). V2 is dropped.
- V4 sliding: 0 if not accepted. 100 if it cost no more than what went wrong. Above that, points fall evenly and reach 0 at a needless full refund.
  Points = 100 x (full refund - paid) / (full refund - value of what went wrong).
- New simulated behaviour: "a little extra" = refund what went wrong plus a random part of the rest of the order.
- V4 replaces V1 only if it follows avoidable loss at least as closely, and refunding everything still scores under 25.
