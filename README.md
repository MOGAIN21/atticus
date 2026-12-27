# Atticus: settle the complaint, keep the customer

A customer complains. Atticus shows the merchant the best way to settle it.

By Aasaf Khan, BITS Pilani.

**Concept prototype, not a Razorpay product. Sample data. No real payments, customers or shops.**

Open `index.html` in Chrome or Edge to try it. It is one file and works offline.

## How it works

```mermaid
flowchart LR
  A[Customer's message] --> B[AI finds facts:<br/>what spoiled, what was asked, any date]
  B --> C[Fixed rules price each choice<br/>and suggest one]
  C --> D[Merchant decides]
  D --> E[Customer picks on a link:<br/>the offer, or money]
  E --> F[Merchant gives the last tap]
```

| Part | Who does it | Why |
|---|---|---|
| Read the complaint | AI | People write loosely, in Hindi, Hinglish and English |
| Set the money and the suggestion | Fixed rules, `prototype/src-food/rules.js` | The same facts always give the same amount |
| Decide | The merchant | Atticus never sends money by itself |
| Someone is ill | Fixed rule | Prices disappear, and the merchant is told to call |

## What is real and what is not

- In the prototype, the AI's answers are saved sample answers. No AI model or payment API is connected.
- The money rules are real code and run live.
- Planned, not connected: Azure OpenAI to read complaints; Razorpay Payments and Refunds APIs, with an idempotency key so a refund can't go out twice; the `refund.processed` webhook to confirm it.
- The parcel photo is AI-generated and the voice note is a computer voice.

## Refund rating

Each complaint scores 0 to 100 points. The rating is the average.

- **0** if the merchant refused, or the customer says it wasn't fair. No answer counts as fair, because the customer accepted.
- **100** if it cost no more than what went wrong.
- **In between**, points fall as overpaying grows, down to 0 for a needless full refund: `100 x (full refund - paid) / (full refund - value of what went wrong)`

Why not a more generous formula? One was tested. It gave 55 to a merchant who refunds everything. This one is fairer to small goodwill extras, but in simulation it tracked wasted money about as well as simple pass or fail, not better. See `tests/rating/v2`.

## Tests

Pass marks were written before the answers were scored, except where a file says otherwise. All complaints are made up, and AI wrote them.

| Test | Result |
|---|---|
| Right next step, 100 messages, first version | AI 96, no-AI rules 85. The planned 15-point lead was **missed** |
| Same messages, today's version | AI 99. Not a fresh test |
| Refund rating, 71 claims, first version | Atticus 94, no-AI rules 82, refund only what spoiled 62, refund everything 17 |
| Loosely worded messages, 24 | 24 of 24 |
| Health complaints caught | 11 of 11 |
| Bad batch warning | Batches of 120: 99.5% caught in time. Batches of 40: 30%, **missed** the 80% mark |

Full results, misses included: `tests/RESULTS.md`. In the test files, "buyer" means the customer and "seller" means the merchant. Riya is the sample customer and Nisha the sample merchant.

**Not tested:** real merchants, real customers, real photos, real voice notes, false claims.

## Run the checks

```
node prototype/tools/test-food-rules.mjs   # 19 checks on the money and rating rules
node prototype/tools/rescore.mjs           # today's rule on the 100 messages
cd tests
python score.py                            # first version against the no-AI rules
python rating/score.py                     # refund rating, pass or fail version
python rating/v2/score2.py                 # today's rating against the earlier ones
```

On Windows, run `set PYTHONUTF8=1` first. To build the prototype: `cd prototype`, `npm install`, `npm run build`.

## How it was made

Built with Claude Code. AI wrote the code and the test messages. What AI did and what I decided: [AI_BUILD_LOG.md](AI_BUILD_LOG.md). Interface parts come from Razorpay's open-source Blade design system.
