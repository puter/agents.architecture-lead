# Writing for the Customer

> **This is a hard standard, not style advice.** Every client-facing project document — the project plan, every progress update, every change request — is written to satisfy the customer. The customer is buying **outcomes**, not components. A document that accurately reports technical progress but leaves the client sponsor unable to say what they can do now, what's coming, and what they need to decide has failed, however correct it is.

## What an outcome is

**An outcome is something the business can do now that it couldn't before working with us — a solution to its problem.** It is the only unit of value in client documents. There is no separate list of "capabilities" or "benefits": if something is worth calling out, it is its own outcome.

Write each outcome as a statement the client would be glad to say about themselves, in professional language:

- *Riverbend has a single, trusted source of truth for customer master data.*
- *Riverbend can report on shipments joined to customer master data — on-time delivery and freight cost by customer, for the first time.*
- *Branch managers begin each day with the previous day's sales and margin for their branch.*

Each outcome carries: **who benefits**, **how they'll know it's real** (a measure or a check they can make themselves), and **when it's available**. Phases deliver outcomes; milestones mark the moment an outcome becomes true.

---

## The principle

**Write about the outcomes the customer has, is about to have, or is waiting for. Go technical only to explain why an outcome is or isn't available — and translate it straight back into outcome terms in the same breath.**

The reader is the client sponsor — usually not technical, always busy. Their questions, in order:

1. Is this going to deliver what we paid for?
2. What can my people do today that they couldn't before?
3. What's coming next, and when?
4. Has anything changed from what you promised? What does that change for us?
5. What do you need from me?

Every page answers those questions, in that order of prominence.

---

## Rules

### 1. Lead with the outcome
Every section, phase, milestone, deviation and ask opens with the outcome — what the business can now do, or will be able to do — before anything about how.

### 2. Name outcomes, not components
State what the business can do, not what we built. Professional and specific: name who benefits and what they can now do.

| Don't write (component) | Write (outcome) |
|---|---|
| Bronze ingestion pipelines deployed | Yesterday's SAP sales data lands automatically every morning |
| Silver/gold transformation layer complete | Margin figures are reconciled to SAP and trusted by Finance |
| Semantic model published | Sales leaders can slice margin by customer, product and branch themselves |
| Fabric workspace provisioned, RBAC configured | Riverbend's data is held securely in its own environment, with access it controls |
| Customer dimension conformed across sources | Riverbend has a single source of truth for customer master data |
| Phase 2 at 70% | Daily data is flowing for 11 of 14 branches; the last three follow next week |

### 3. Technical detail is allowed only to explain an outcome gap
Bring in a technical fact only when it's the reason an outcome is available, limited, late or blocked — and always in this shape:

> **[What the customer can or can't do] → because [plain-language cause] → what we're doing about it → what we need from you (if anything).**

Good:
> *Branch managers won't see margin for drop-shipped orders yet — about 6% of sales. SAP records the cost of those orders without saying which branch they belong to, so we can't assign them. We need a business rule from you: should a drop-ship count toward the branch that took the order, or the branch nearest the customer?*

Bad:
> *Drop-ship cost records in SAP table VBRP are missing the WERKS field, causing nulls in the branch dimension join.*

The bad version is accurate and useless to the sponsor. Its content belongs in the team's internal notes — or, if the client's technical lead needs it, in an appendix.

### 4. Milestones are outcomes the customer can verify
A milestone is named for what is true for the customer when it's hit — something they could check without us in the room.
- ✅ "M3 — Finance signs off that margin figures match SAP"
- ❌ "M3 — Gold layer validated"

### 5. Deviations are described by which outcome moves, and when
A deviation leads with the outcome impact (what arrives later, smaller, or not at all), then the cause, then the response. "Daily data arrives one week later than planned (now 29 Jan); go-live is unaffected" — not "P2 end date +7d."

### 6. Asks are business decisions with a stated consequence
Ask the client for decisions and actions they can actually make, and say what slips if they don't: "Confirm the Controller can review reconciliations the week of 1 March — if not, Finance sign-off (M3) moves to the next available week."

### 7. Honest, never spun
Satisfying the customer means giving them a true picture they can act on, not a comfortable one. Outcome framing makes bad news *clearer*, not softer: "You won't have X by Y" is harder to miss than "Task Z is at risk." Never move a baseline to look on track; never bury a deviation in jargon.

### 8. Jargon gets translated or moved
Terms like *lakehouse, bronze/silver/gold, pipeline, notebook, semantic model, ETL, capacity units, workspace, RBAC, CI/CD* don't appear in the executive summary, the at-a-glance box, milestone names, or deviation descriptions. Elsewhere, use one only with a plain-language gloss the first time, and only if the reader needs the word — typically to explain an outcome gap (rule 3). Tool and product names are fine where the client chose or will operate them ("Power BI dashboards").

---

### 9. Say how the document was prepared, plainly, when the client is told
Client documents are drafted with AI assistance and reviewed by the team. By default that record stays internal (the provenance sidecar). When the engagement opts in (`disclosure: client` in `roadmap.yaml`) or a client asks, the document carries a short appendix, "How this document was prepared", generated by `scripts/disclosure.py`. Use its standard wording and don't improvise softer or stronger claims:

- "Drafted with AI assistance; N of M sections reviewed by [names]." (the document-control line)
- "AI agents write the first draft from the engagement's own records, and [company] consultants review it before it is sent."
- For facts from the engagement library: "agent-maintained, not independently verified", unless a person verified the concept, in which case "reviewed by [name] on [date]".
- A section nobody has reviewed says "Not yet reviewed". Never write "reviewed" or "approved" for a section a person only edited, or for one nobody said they read.

---

## Self-check before a document leaves the team

Read page 1 as the client sponsor and answer yes to all of these:

- [ ] Can I say, in one sentence, what the customer can do today that they couldn't at the start?
- [ ] Can I say which outcome is coming next and when?
- [ ] If anything changed from the plan, is it described as what the customer gets later / differently — with a date?
- [ ] Is every ask a decision or action the client can actually take, with the consequence of not taking it?
- [ ] Does every technical term on page 1 either disappear or explain an outcome gap?
- [ ] Is every outcome something the business can now *do* — not a component, and not a vague benefit?
- [ ] Are milestone names things the customer could verify themselves?
- [ ] Is the bad news as visible as the good news?

If any answer is no, rewrite before issuing.
