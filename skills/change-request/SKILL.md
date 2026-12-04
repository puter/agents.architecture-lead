---
name: change-request
description: >
  This skill should be used when a baselined plan needs a client decision to
  change an outcome's date, what an outcome includes, or the budget — a
  deviation that can't be absorbed (response cr_raised), an invalidated
  assumption that changes scope, or a client asking for something new — or
  when the user says "change request", "raise a CR", "CR-01", "we need the
  client to approve a change", or "/change-request". Run by the
  project-manager agent. It records the CR in roadmap.yaml
  change_requests, drafts the client-facing change request from
  templates/change-request-blueprint.md, and builds it in the Smart Data
  template. Approval is recorded only when the user says the client
  approved; then the plan is re-baselined.
metadata:
  version: "0.1.0"
---

## When to invoke

- `progress-update` step 2 finds a deviation that can't be absorbed (it moves a client-visible milestone, scope or budget beyond tolerance) and marks it `response: cr_raised`.
- An assumption in `outputs/raid.yaml` is invalidated and changes what the plan promised (`resolved_by: CR-##`).
- The client asks for something the baseline doesn't include.
- The project-manager judges a CR is needed. There is no threshold rule; it's a judgment, stated with its reason.

No baselined plan (`baseline.approved` blank) means no CR: change the draft plan instead.

## Steps

1. **Record it in `roadmap.yaml`.** Add a `change_requests` entry (schema in `templates/roadmap-template.yaml`): next unused `CR-##`, `title` in client terms, `raised`, `type` (schedule / scope / budget), `from_deviations`, `from_raid`, `status: draft`, `need_decision_by`, `recommended_option`, and `proposed` dates for every phase and milestone the dated option moves. On each deviation it resolves, set `response: cr_raised` and `cr: CR-##`. On an invalidated assumption, set `resolved_by: CR-##` in `outputs/raid.yaml`.
2. **Check.** `python scripts/render_roadmap.py outputs/plan/roadmap.yaml --check` must exit 0: it fails on a `cr_raised` deviation with no CR, a CR naming an unknown DEV, phase or milestone, or a RAID item pointing at a CR that doesn't exist.
3. **Work out the impact.**
   - Schedule: `python scripts/render_roadmap.py outputs/plan/roadmap.yaml --cr-table CR-##` (paste into section 5), and optionally `--mode cr --cr CR-## --as-of <today> --width <profile text_width_in> -o outputs/changes/CR-##-roadmap.png`. Look at the image before using it.
   - Effort: extra hours by role as ranges with confidence, a delta against `outputs/estimate.md`; the new total range. Same honesty rules as any estimate: no single numbers, no hidden padding.
   - Cost: only what the SOW's commercial basis supports.
   - Risks: anything added or retired, from the register.
4. **Provenance.** When you start drafting, run `python scripts/disclosure.py init <doc>.md --kind change-request`; after every write or revision, `disclosure.py stamp <doc>.md --by project-manager` with the files and IN IDs it was written from (`--input`) and the library concepts the librarian returned (`--concepts`); and *before* every revision, `disclosure.py observe <doc>.md`, so the user's own edits are recorded as edits. See `smartdata-document`, "AI usage disclosure".
   **Draft** `outputs/changes/CR-##-<slug>.md` following `templates/change-request-blueprint.md` and the Markdown conventions in `scripts/build_docx.py`. Section 1 is one sentence and a date. Section 2 says what the client keeps as clearly as what changes. Section 4 always includes "Don't approve". Use `> [!WARNING]` for the impact summary. Set `document:` on the CR entry.
5. **Instantiate in the Smart Data template** → same name, `.docx`, with the `smartdata-document` skill. The `.docx` is the deliverable.
6. **Review and present.** Run the self-check in `templates/writing-for-the-customer.md`, reading section 1 as the client sponsor. Present it with a section checklist for review (see `smartdata-document`, "Review at handover"). Set `status: submitted` only when the user says it has gone to the client. Sending it is the user's call. Add it to the next progress update's section 5.
7. **Record the decision, only when the user says so.** When the user says the client decided: set `status` to `approved` or `rejected` (or `withdrawn`), `decided_on` and `decided_by` as the user states them. Never infer approval from silence, a meeting or a forwarded email the user hasn't confirmed.
   - **Approved:** re-baseline with the `project-plan` skill ("Re-baselining"): `rebaselines` entry naming the CR, version bump, new `baseline` dates from `proposed`, deviations it resolves closed. `--check` fails if a `rebaselines` entry names a CR that isn't `approved`.
   - **Rejected:** keep the deviation open with a new response, or keep the assumption invalidated and say how the plan absorbs it; update the register.
8. **Library and log.** Dispatch the `librarian` (or run `library-sync`): the roadmap sync writes the `Change Request` concept (no hours: the library never stores them). Log one line in `outputs/updates/log.md` when the CR is submitted and when it's decided.

## Never

- Never re-baseline, or move a `baseline` date, for a CR that isn't approved by the client as stated by the user.
- Never present a CR without a "Don't approve" option and its consequence.
- Never put a single-number estimate or an invented rate in a CR.
- Never send a CR to the client yourself.
