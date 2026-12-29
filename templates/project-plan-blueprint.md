# Project Plan Blueprint

> **What this is:** the content outline for a client-facing project plan. It is format-agnostic. When a plan is actually produced, this outline is filled in and **instantiated in the Word document template** (`templates/word/`) — the outline supplies the sections and content, the template supplies the look.
>
> **Who it's for:** the customer. Write every section to the standard in `templates/writing-for-the-customer.md` — **outcomes first**; technical detail only where it explains what an outcome depends on or what could prevent it. The plan is a promise of outcomes on dates, not a task list.
>
> **The one rule:** once the client approves this plan, it becomes the **baseline** and is frozen. Progress updates report *against* it; they never rewrite it. The plan only changes through a re-baseline (Section 11), and every re-baseline is logged.
>
> **Worked example:** `examples/riverbend-supply/project-plan.md`.

---

## Conventions used throughout

**Stable IDs.** Every trackable item gets an ID the first time it appears, and that ID never changes or gets reused. Progress updates refer back to these IDs, which is what lets a reader line an update up against the plan without re-reading the plan.

| Prefix | Item | Example |
|--------|------|---------|
| `O` | Outcome — something the business can now do (see `writing-for-the-customer.md`) | O3 — Branch managers begin each day with the previous day's sales and margin |
| `P` | Phase | P2 — Daily data flowing |
| `M` | Milestone (the moment an outcome becomes true, on a date the client can verify) | M3 — Finance signs off that margin matches SAP |
| `D` | Deliverable (a thing handed over) | D4 — Branch performance dashboard |
| `A` | Assumption | A-03 — SAP read access is granted by 28 December |
| `DEP` | Dependency (external or client action) | DEP-02 — Riverbend IT grants SAP read access |
| `R` | Risk | R-05 — Some cost data can't be tied to a branch |
| `DEV` | Deviation (used only in progress updates) | DEV-001 |
| `I` | Issue — a risk or blocker happening now (RAID register; internal and progress updates) | I-01 — No rule yet for drop-shipped orders |
| `CR` | Change request / re-baseline (`templates/change-request-blueprint.md`) | CR-01 |

`A`, `DEP`, `R` and `I` IDs live in the RAID register, `outputs/raid.yaml`, from Gate 1 onward; the plan uses them, it doesn't mint them.

**Outcome → phase → milestone.** Outcomes are why the client is paying: each is something the business can do once we've delivered it. There is one list — no separate "capabilities" or "benefits"; anything worth calling out is its own outcome. Phases deliver outcomes; milestones mark the moment an outcome becomes true. Every phase and milestone traces to at least one outcome; anything that doesn't is either enabling work (say so plainly) or shouldn't be in the plan.

**Data lives in one place.** Phases, milestones and dates are recorded in `outputs/plan/roadmap.yaml`. The roadmap visual and milestone tables are generated from that file, so the picture and the tables can never disagree.

---

## Document control (cover / front matter)

- Client and engagement name
- Document title: *Project Plan*
- Version — `Baseline v1.0` once approved (`Draft v0.x` before)
- Baseline date (date of client approval) — blank until approved
- Prepared by / {Company name} contact
- Client sponsor
- Distribution list

---

## 1. Executive Summary

*Half a page, maximum. If the client reads nothing else, they read this. No technical terms.*

- **The problem** — one or two sentences, lifted from the decision brief's problem statement (don't rephrase it into something new).
- **What changes for you** — the outcomes, in business terms, and who benefits.
- **When you'll see it** — the outcomes in the order they arrive, with dates: "From late January, daily data… From early March, Finance… From April, all 14 branches…"
- **What we need from you** — the two or three client obligations that matter most (from Section 7).
- **Roadmap thumbnail** — the same image as Section 4, small.

---

## 2. Outcomes

*What the business will be able to do once we've delivered, how they'll know, and when. This is the heart of the plan; every phase delivers one or more of these.*

| ID | Outcome — what you will be able to do | Who benefits | How you'll know | Delivered in | Available from |
|----|----------------------------------------|--------------|-----------------|--------------|----------------|
| O1 | | | [measure: today → target, or a check the client can make] | P2 | [baseline date of the milestone that makes it true] |

- One list. If something is worth calling out — a new report, a trusted data source, a process that gets faster, the client running it themselves — it is its own outcome.
- Write each as a professional statement of what the business can now do: "Riverbend has a single, trusted source of truth for customer master data." Not a component ("customer dimension built"), not a vague benefit ("better insights").
- Every "How you'll know" is something the client can check without us in the room. Where there's a meaningful before/after number, give both.
- Usually 4–8 outcomes. Fewer than 3 suggests they're too broad; more than 10 suggests they're tasks.

---

## 3. Scope

*Scope stated as outcomes wherever possible, so the client can see what they are and aren't getting.*

- **In scope** — the outcomes above, plus any enabling work the client should know about (e.g. security setup), in plain terms.
- **Out of scope** — specific, concrete, in outcome language ("Forecasting future margin," "Data from the e-commerce platform"). Being explicit here prevents most later disputes.
- **Deferred** — outcomes intentionally parked, and what would trigger picking them up.

---

## 4. Roadmap

*The picture the client will remember. A compact version of it opens every progress update, so it must be readable on its own.*

- **Roadmap visual** — generated from `outputs/plan/roadmap.yaml` with
  `scripts/render_roadmap.py --mode plan`. One bar per phase, milestone diamonds labeled with their IDs.
- **Read-across** — one short paragraph walking the roadmap left to right *in terms of what becomes available*: "By late January your branches' data arrives daily; by early March Finance trusts the numbers; by mid-March managers are testing their dashboards; on 2 April it's live everywhere."
- **Milestone key** — a small table under the visual: ID, what's true for you when it's hit, baseline date.

---

## 5. Phases

*One block per phase. Same structure every time so the client learns to read it. Outcome first, activities second.*

### P1 — [Phase name — outcome-flavoured where possible]

- **By the end of this phase, you will…** — the outcome(s), by ID, that become true. If the phase is enabling work with nothing visible to the client, say so honestly and say what it makes possible: "Nothing new is visible yet — this phase makes the next three safe and fast."
- **Dates (baseline):** [start] – [end]
- **What we'll do:** 3–6 bullets, plain language. Technical terms only where the client will meet them.
- **What it depends on:** client actions and dependencies (`DEP-`) that this phase can't start or finish without — this is where a technical prerequisite belongs, stated as what it unlocks.
- **Deliverables:** `D#` (Section 6).
- **Milestone:** `M#` — what you'll be able to check.
- **How you'll know it's done (exit criteria):** written so the client can confirm it themselves.
- **Your involvement:** who from the client side, roughly how much time, and when.

*(repeat for P2 … Pn)*

---

## 6. Milestones and Deliverables

**Milestones** — generated from `roadmap.yaml`; each named for the outcome it marks:

| ID | What's true for you | Phase | Baseline date | Your sign-off? |
|----|---------------------|-------|---------------|----------------|
| M1 | | P1 | | Yes / No |

**Deliverables** — each described by what it lets the client do:

| ID | Deliverable | What it lets you do | Phase | Accepted when… | Accepted by |
|----|-------------|---------------------|-------|----------------|-------------|
| D1 | | | P1 | | [client role] |

---

## 7. Roles, Responsibilities, and What We Need From You

- **Team** — {Company name} roles and named people where known; client roles and named people.
- **Decisions and sign-offs** — who decides what (RACI only for the decisions and deliverables that matter, not every task):

| Decision / sign-off | {Company name} | Client sponsor | Client lead(s) |
|---------------------|------------|----------------|----------------|
| | R / A / C / I | | |

- **What we need from you** — the specific things the client must provide, each with a needed-by date and *what it unlocks* ("SAP read access by 28 Dec — unlocks O1, the single source of daily sales and cost data"). These become dependencies (`DEP-`) in Section 8.

---

## 8. Assumptions and Dependencies

*Framed as "this plan's dates hold if…". Only the ones that would move an outcome's date or the cost. Generated from the RAID register: `python scripts/raid.py table outputs/raid.yaml plan-assumptions`. IDs are the register's.*

| ID | Type | This plan assumes / depends on… | Needed by | If it doesn't hold… |
|----|------|----------------------------------|-----------|---------------------|
| A-01 | Assumption | | | [which outcome moves, roughly how much] |
| DEP-01 | Dependency | | | |

---

## 9. Risks

*Each risk stated as the outcome it threatens. Generated from the RAID register: `python scripts/raid.py table outputs/raid.yaml plan-risks`.*

| ID | Risk — what could stop or delay an outcome | Outcome at risk | Likelihood | Impact | What we're doing about it | Owner |
|----|---------------------------------------------|--------------------|------------|--------|---------------------------|-------|
| R-01 | | O# | L / M / H | L / M / H | | |

---

## 10. Investment

*Client-safe summary of `outputs/estimate.md` — not the full estimate.*

- Total as a range with stated confidence, split by phase — so the client can see what each outcome costs.
- Ongoing platform running cost as a separate line from project labour, if in scope.
- Commercial basis (T&M, fixed fee, not-to-exceed) — as agreed, not invented here.

---

## 11. How We'll Keep You Informed, and How Changes Are Handled

- **Progress updates** — weekly or biweekly (see `templates/progress-update-blueprint.md`), who receives them, the day they land. Say what the client will see: a one-glance picture of where we are on this roadmap, what they can do now, what's next, and anything that has changed from this plan.
- **Standing meetings** — status call, steering committee (who, how often).
- **Escalation path** — who to contact for what.
- **When reality departs from this plan:**
  - Any change to an outcome's date, to what an outcome includes, or to the budget is recorded as a **deviation** (`DEV-###`) and shown in the next progress update — on the roadmap and in the deviations section, described as what changes for you.
  - If we can absorb it (no change to a date you'd notice, to what you get, or to the budget beyond the stated range), we report it and keep the plan as is.
  - If we can't, we raise a **change request** (`CR-##`) for your decision. Once you approve it, the plan is **re-baselined** — version bumped (v1.0 → v1.1 for date changes, v2.0 for scope change) and logged below. Updates after that report against the new baseline, with the old one still visible.

**Baseline history:**

| Version | Date | Change request | What changed for you | Approved by |
|---------|------|----------------|----------------------|-------------|
| Baseline v1.0 | | — | Initial approved plan | |

---

## 12. Approval

*This section turns the plan into the baseline.*

- What approval means, plainly — "Approving this plan sets Baseline v1.0: these outcomes on these dates, for this investment. We'll report progress against it, and raise any change to dates, scope or budget as a change request for your decision."
- Approval lines — client sponsor, {Company name} engagement lead, date.

---
*Produced by the Architecture Lead engagement workflow, Project Manager. Source of truth for dates: `outputs/plan/roadmap.yaml`.*
