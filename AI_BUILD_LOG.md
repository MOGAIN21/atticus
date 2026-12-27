# Atticus: AI build log

Aasaf Khan, BITS Pilani. Track 2: Razorpay in Your Pocket.

**In short: AI did the legwork. I made the calls.** I defined the problem, designed the tests, audited the outputs, and made every product call. AI accelerated the research, code, prototyping, and first drafts.

Atticus helps a small online merchant settle a customer's complaint. AI finds the facts, fixed rules set the money, and the merchant decides.

## 1. AI tools and models used

- **Claude in chat (Opus 5.5 and 5.6) and Claude Code (Opus 5.6):** research, code, tests and first drafts.
- **Claude models, as test workers:** one wrote the made-up complaints, a smaller one read them, and another judged the written lines.
- **Gemini:** made the sample photo of the spoiled parcel. It is labelled as AI-generated.
- **Kokoro:** made both computer voices, offline on my laptop.
- **Not AI:** React, Vite and Blade (Razorpay's public design system) for the prototype. Remotion for the video.
- **Planned for the real product, not connected:** Azure OpenAI, and Razorpay's Payments, Refunds and webhook features.

## 2. Key prompts and workflow

These are my own prompts, shortened.

- **The idea:** "Small merchants lose money on refunds. Someone makes a false claim, or shipping costs too much. Add an AI helper that helps them decide whether to go ahead with the refund."
- **Questioning the AI:** "Should the AI decide based only on photos and nothing else?"
- **Finding a flaw:** "The merchant will keep sending replies back and forth between the customer and Razorpay. How can that be solved?" This became one plan and one link.
- **The main idea:** "The idea is not to handle the claim. It is to use AI to help the merchant reach the decision where they lose the least, and it is best for the customer too."
- **What happens next:** "AI needs to write a small line on what can happen in the future with each choice."
- **The main number:** "I want a metric like a refund rating, so merchants can review their score and Razorpay can see how well Atticus is actually doing."


**How I set up the work**

1. Write the pass mark before seeing any result.
2. Use separate AI agents to write the test messages, answer them and judge the lines, so the one answering never sees the answer sheet.
3. Compare AI with simple rules that use no AI, to check that AI is needed.
4. Ask other AI agents to review the work as strict senior product managers. Check their points before changing anything.

## 3. An AI output I rejected, and why

**What AI gave me:** a helper that judged the claim. It checked what was damaged and worked out a refund amount.

**Why I rejected it:** the merchant's hard question is not "what broke?" It is "what should I do now?" Refund everything and they lose money. Argue and they may lose the customer.

**What I changed:** the four choices became the main screen. Each one shows its cost today and what could happen next.

**What testing then corrected:** on the demo's own message, the smaller AI read "money back" as final. It saw the puja the next day, but still suggested a refund when fresh sweets would have helped more. So AI no longer guesses what the customer will accept. It only finds facts, and fixed rules of Atticus AI makes the suggestion.

**Two more AI mistakes that were caught**

- It scored the no-AI rules before they were finished: 65%. The real score was 85%.
- It called a feature new. I asked whether Razorpay already does it, and it partly does. So Atticus covers the step before Razorpay's Money Back Promise.

## 4. What AI did, and what I decided

**AI did**

- Read Razorpay's public pages, government replies and 50 public food refund policies.
- Wrote the prototype's code, the money rules, the tests and the video.
- Wrote first drafts of the note, deck and this log.

**I decided**

- To drop five earlier ideas. Four of them had already reached a prototype. One was a GST summary: when payment notes were blank, AI had to ask the merchant about roughly 87% of those payments.
- To work on refunds, and to sell the decision rather than the claim check.
- To rule out electrical goods, because faults need a technician. AI then compared the options and suggested food, and I agreed.
- To pitch it for any small online merchant, and use food only as the demo.
- To add the "what could happen next" lines and the refund rating.
- To give the customer a say in that rating. AI tested three formulas on made-up complaints. The more generous one gave 55 points to a merchant who refunds everything, so it was dropped. Now points fall the more a merchant overpays, and an unfair answer scores 0.
- To cut the prototype down when it had too much in it.

I directed the product strategy, architecture boundaries, evaluation criteria, and final calls rather than writing the code by hand.

## 5. Limits, risks and checks

**Known limits**

- No real merchant has used it. How merchants work today is my assumption.
- All 120 test complaints are made up, and AI wrote them.
- The prototype shows saved sample AI answers. No AI model or payment feature is connected.

**Test results, misses included**

- Right next step on 100 hidden messages, first version: AI 96%, no-AI rules 85%. I had set a 15-point lead as the goal, so this **missed** it. I still proceeded with AI because rules only handled structured text and could not parse messy wording, voice notes, or photos—as shown in the loosely worded test below.
- Today's version gets 99% on the same messages. 
- Loosely worded messages: 24 of 24 right.
- Bad batch warning: caught 99.5% in time for batches of 120, but only 30% for batches of 40. That **missed** the mark, so it is only for big batches.

**Main risks, and what limits them**

- **Wrong amount:** fixed rules set the money, never AI.
- **Wrong refund:** nothing is sent until the merchant approves.
- **Someone is ill:** prices disappear, and the merchant is told to call. All 11 health complaints in the test were caught.
- **False claims:** not solved. The merchant can edit the facts or refuse.

**How the work was checked**

- 19 automatic checks on the money and rating rules, and 23 click-through screens.
- Test numbers in the documents were compared with the saved results.
- Government and Razorpay numbers were read at the source.
- No real customer data, merchant account or Razorpay account was used.

*Concept prototype, not a Razorpay product. Sample data.*