# Change Request Blueprint

> **What this is:** the content outline for a client-facing change request (`CR-##`): the document that asks the client to decide on a change to what the baselined plan promised, whether that's an outcome's date, what an outcome includes, or the budget. Like the plan and progress updates, it is **instantiated in the Smart Data document template** (`templates/smartdata/`) when produced.
>
> **Who it's for:** the client sponsor who has to say yes or no. Write it to the standard in `templates/writing-for-the-customer.md`: **lead with the decision and what changes for them**, then why, then the options. Technical detail only to explain why an outcome would move, translated straight back.
>
> **The one rule:** a change request asks; it never assumes. The plan does not change until the user says the client approved it. Then the plan is re-baselined (`project-plan` skill) and the CR is logged in the plan's baseline history.
>
> **Source of truth:** `roadmap.yaml` `change_requests` (status, proposed dates, decision). The schedule table is generated from it (`render_roadmap.py --cr-table CR-##`); hours come from `outputs/estimate.md`.
>
> **Worked example:** `examples/riverbend-supply/change-request-01-2027-01-15.md`.

---

## Document control (header)

Front matter: `byline` ("Prepared for: … · Prepared by: … · Issued …"), `title` ("Change Request CR-## — [what is being asked for, in client terms]"), `subtitle` (one sentence: what this changes and the date a decision is needed), `footer_title`, and a `doc_control` table with CR ID, status, raised, decision needed by, reported against (Baseline v[x.y]), linked IDs.

---

## 1. The Decision We Need

One sentence: what we are asking the client to decide, and **by when**. Then one sentence on what happens if they don't decide by that date.

> *Do you want sales leaders to see figures refreshed at midday, and if so, now (go-live moves a week) or straight after go-live (no date moves)? We need your answer by 29 January to keep testing on track.*

## 2. What Changes for You

Outcome first, before any cause:

- Which outcomes arrive **later**, **smaller** or **differently**, with baseline → proposed dates (for the recommended option, and for each option where it differs).
- What is **not** affected: say plainly which outcomes and milestones hold. A reader should be able to tell in ten seconds what they keep.

Use a `> [!WARNING]` callout for the one-paragraph impact summary.

## 3. Why

The cause in plain language, and the IDs it links to (`DEV-###`, `R-##`, `I-##`, `A-##`). If the client asked for the change, say so; if a risk happened, say which and when. Never blame; state facts.

## 4. Options

Two to four options, always including **"Don't approve"** and its consequence. For each: what you get, what it changes (dates, scope, cost), and when it's best. Then the recommended option and one sentence on why.

| Option | What you get | Dates | Effort and cost | Best if… |
|--------|--------------|-------|-----------------|----------|
| A | | | | |
| B | | | | |
| Don't approve | | | | |

## 5. Impact

- **Scope:** what is added, removed or changed, as outcomes. Link to the plan's outcome IDs.
- **Effort:** extra hours as a **range with confidence**, by role, as a delta against `outputs/estimate.md`. Round to half-days. Show the new total range against the plan's total.
- **Schedule:** generated with `python scripts/render_roadmap.py outputs/plan/roadmap.yaml --cr-table CR-##` (baseline → now expected → if approved, for every phase and milestone the option moves; then what's not affected). Optionally the picture: `--mode cr --cr CR-## --width <text width>`.
- **Cost:** the effort delta at the commercial basis in the SOW (T&M, fixed fee, not-to-exceed). Only figures the SOW supports; no invented rates.
- **Risks:** any risk this change adds or retires (by ID, from `outputs/raid.yaml`).

## 6. Sign-off

What approving means, plainly: "Approving option A re-baselines the plan to v1.1 with these dates; we'll report progress against it."

| Name | Role | Decision (approve option … / reject / defer) | Date |
|------|------|----------------------------------------------|------|
| | Client sponsor | | |
| | Smart Data engagement lead | | |

---
*Produced by the Architecture Lead engagement workflow, Project Manager. Source of truth for the request's status and dates: `outputs/plan/roadmap.yaml` `change_requests`.*
