# Progress Update Blueprint

> **What this is:** the content outline for the client-facing progress update, issued weekly or biweekly per the plan's Section 11. Like the plan, it is **instantiated in the Smart Data document template** (`templates/smartdata/`) when produced.
>
> **Who it's for:** the customer. Write it to the standard in `templates/writing-for-the-customer.md` — **lead with what the client can do now, what's coming, and what has changed for them**. Technical detail appears only to explain why an outcome is available, late, limited or blocked, and is always translated back into what it means for the client.
>
> **What it is not:** the internal weekly close-out (`templates/weekly-status-template.md`). The close-out is the team's candid working view — burn by role, task-level progress, internal blockers. It feeds this update; it never goes out as-is.
>
> **The one rule:** the update reports *against* the baseline plan. It never quietly moves a date. Anything that differs from the baseline appears as a deviation (`DEV-###`) — in the deviations section, on the roadmap strip, and in the milestone table. A reader should be able to tell in ten seconds whether anything has changed since the plan was approved.
>
> **Worked example:** `examples/riverbend-supply/progress-update-03-2027-01-15.md`.

---

## Document control (header)

- Client and engagement name
- **Progress Update #[n]** — reporting period [start] – [end]
- **Reported against:** Baseline v[x.y] (approved [date])
- Prepared by / date issued

---

## 1. At a Glance

*The top half of page 1. Many readers will stop here, so it has to be complete on its own. No technical terms.*

- **Status strip** — the compact roadmap, full text width, directly under the header. Generated with
  `scripts/render_roadmap.py --mode compact --as-of [report date] --width [template text width in inches]`.
  It shows milestones, the current schedule with % complete, the baseline underneath (any shift shows as an offset), a today line, and a one-line footer naming open deviations — or "No deviations from baseline." About 1.8 in tall for a sequential plan; never more than half a page.
- **Overall:** 🟢 On track / 🟡 At risk / 🔴 Off track — plus **one sentence in outcome terms** ("Go-live on 2 April is on track; Finance sign-off on the numbers has moved one week, to 5 March.").
- **You can now…** — outcomes that have become available so far (or "Nothing new is visible yet — [what the current work makes possible]").
- **Coming next:** the next outcome and its expected date.
- **Changed since the plan:** "Nothing — on plan" or a one-line summary per open deviation, in outcome terms.
- **We need from you:** the decision or action requested this period, with its deadline — or "Nothing this period."

| | Status | In a sentence |
|---|---|---|
| Schedule | 🟢 / 🟡 / 🔴 | |
| What you're getting (scope) | 🟢 / 🟡 / 🔴 | |
| Budget | 🟢 / 🟡 / 🔴 | |

*Status rules (apply them the same way every time; don't round a 🟡 up to 🟢):*
- 🟢 **On track** — every milestone forecast is on or before baseline, or slips are inside the plan's stated tolerance and don't touch a client-visible date.
- 🟡 **At risk** — a milestone has slipped beyond tolerance, or an open deviation will move a client-visible date unless something specific happens.
- 🔴 **Off track** — a client-visible milestone or the go-live date will be missed without a change request.

---

## 2. Outcomes — Where You Stand

*The plan's outcome table, with a status column. Every outcome, every report, so the client watches them turn green.*

| ID | Outcome | Planned | Now expected | Status | What it means for you right now |
|----|------------|---------|--------------|--------|---------------------------------|
| O1 | | [baseline] | [forecast / available since] | ✅ Available / 🔵 In progress / 🟡 Later than planned / ⚪ Not started | |

- The last column is the point: plain language about what the client can do today, partially do, or is waiting on.
- Partial availability is worth stating ("Available for 11 of 14 branches").

---

## 3. What Has Changed From the Plan

*The heart of the update. If there are no deviations, say so plainly: "No changes from Baseline v[x.y]." That sentence is itself good news worth stating.*

For each open deviation (and any closed this period), a short block — outcome impact first:

> **DEV-### — [what changes for the client, in a phrase]** · *New / Open / Closed*
> - **What changes for you:** which outcome arrives later, smaller, or differently — with old → new date. Say explicitly what is *not* affected (e.g. go-live).
> - **Why:** the plain-language cause. If the cause is technical, explain it only as far as needed to understand why the outcome is affected.
> - **What we're doing:** absorbed (and how) / recovering (plan, owner, date by which we'll know) / change request raised (`CR-##`, decision requested in Section 5).
> - **Affects:** phase / milestone / outcome IDs.

Then the register, for scanning and for history:

| ID | What changes for you | Affects | Planned → Now | Response | Status |
|----|----------------------|---------|---------------|----------|--------|
| DEV-001 | | O1, M2 | 22 Jan → 29 Jan | Absorbed / Recovering / CR raised | New / Open / Closed |

Rules:
- **Every** difference between a baseline date and its forecast or actual beyond tolerance has a DEV entry. `scripts/render_roadmap.py --check` flags any that don't — fix before issuing.
- Scope and budget changes get DEV entries even when no date moves.
- IDs are never reused. Closed deviations stay in the register for one more report, then live only in the appendix.

---

## 4. Milestones

*Generated from `roadmap.yaml` with `--milestone-table`. Every milestone, every report. Names are the outcomes each milestone marks.*

| ID | What's true for you | Planned | Expected / Actual | Variance | Status | Change |
|----|---------------------|---------|-------------------|----------|--------|--------|

---

## 5. Decisions and Actions We Need From You

*Business decisions and client actions only — each with why it matters in outcome terms and what slips if it's late. Generated from the `ask:` blocks in the RAID register: `render_roadmap.py ... --raid-table asks`.*

| # | Decision / action | Why it matters | Needed by | Who |
|---|-------------------|----------------|-----------|-----|
| | | [which outcome or milestone it unlocks or protects] | | |

- Any change request awaiting approval goes here with a one-line summary of what changes for the client and the decision date; the CR itself is a separate document (`templates/change-request-blueprint.md`).

## 6. This Period and Next

*Brief. Organised by outcome, not by task. Only the detail a client sponsor would want.*

- **This period** — what moved forward, grouped under the outcome it serves. "O1 Single source of daily sales and cost data: now in place for 11 of 14 branches." Not "built 6 pipelines."
- **Delivered / accepted** — any `D` items handed over or signed off.
- **Next period** — what will move forward, specific enough that the next update can say whether it happened, plus client touchpoints coming up (reviews, testing sessions, sign-offs) with dates.

## 7. Risks to Watch

*Changes only — new risks, ratings that moved, risks that became issues, risks closed. Each stated as the outcome it threatens. Generated from the register's risk `history`: `render_roadmap.py ... --raid-table update-risks --since <previous report date>`.*

| ID | What could affect an outcome | Outcome | Change this period | Rating | What we're doing | Owner |
|----|-------------------------------|------------|--------------------|--------|------------------|-------|

## 8. Budget

*Client-safe and at the level of the commercial agreement — not the internal per-role burn.*

- Spent to date vs. planned to date, against the plan's range.
- Expected total at completion vs. the baseline range.
- Any budget change cross-referenced to its DEV entry.

---

## Appendix

- **Detail for your technical team (optional)** — anything the client's technical lead has asked to see. Kept out of the body.
- **Full status roadmap** — `--mode status`, if a steering review or complex deviation warrants it.
- **Deviation and baseline history** — every deviation ever raised and how it was resolved; baseline history table from the plan.

---
*Produced by the Architecture Lead engagement workflow, Project Manager. Reported against the baseline recorded in `outputs/plan/roadmap.yaml`.*
