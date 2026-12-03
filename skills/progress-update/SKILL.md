---
name: progress-update
description: >
  This skill should be used on the engagement's reporting cadence (weekly or
  biweekly, per the plan's Section 11) when the user says "progress update",
  "client update", "status for the client", "biweekly update", or
  "/progress-update". Run by the project-manager agent. It updates
  forecasts and actuals in outputs/plan/roadmap.yaml, records every
  departure from the baseline as a DEV-### deviation, renders the "where we
  are" roadmap, and produces a client-facing progress update instantiated in
  the Smart Data document template.
metadata:
  version: "0.1.0"
---

## When to invoke

- A baselined plan exists (`outputs/plan/roadmap.yaml` with `baseline.approved` set).
- The reporting period has ended, or the user asks for a client update.

If the plan isn't baselined yet, say so — an update against an unapproved plan has nothing stable to report against. Offer the `project-plan` skill instead.

## Write for the customer

The update tells the client sponsor **what they can do now, what's coming, what has changed for them, and what they need to decide** — in that order. Follow `templates/writing-for-the-customer.md` as a hard standard. The internal close-outs you build from are task- and component-level; your job is to translate them into outcome terms — what the business can now do, or is waiting to be able to do. A technical fact appears only when it explains why an outcome is available, late, limited or blocked, and is always followed by what it means for the client. Detail the client's technical lead asked for goes in the appendix. Model the finished document on `examples/riverbend-supply/progress-update-03-2027-01-15.docx`.

## Inputs

- `outputs/plan/roadmap.yaml` (baseline + last period's forecasts)
- Internal weekly close-outs for the period: `outputs/status/status-*.md` and `log.md`
- The previous progress update (to carry forward open deviations, decisions, "coming next")
- The RAID register, `outputs/raid.yaml`
- Anything the user tells you about the period
- The Smart Data template in `templates/smartdata/`

## Steps

1. **Update `roadmap.yaml` — forecasts and actuals only.**
   - Set `actual.start` / `actual.end` / milestone `actual` for anything that started or finished.
   - Update `percent_complete` per phase.
   - Revise `forecast` dates where the expected date has changed. Be honest; a forecast that quietly equals the baseline when everyone knows it won't is the failure this skill exists to prevent.
   - **Never touch a `baseline` block.**
2. **Record deviations.** Run
   `python scripts/render_roadmap.py outputs/plan/roadmap.yaml --check`
   Every warning is a slip without a DEV entry. For each, add a `DEV-###` (next unused number) with `type`, `affects`, `summary`, `baseline_to_forecast`, `impact`, `response` (absorbed / mitigating / cr_raised), `owner`, `status`. Scope or budget changes that don't show up as dates still get a DEV entry. Close deviations that are resolved (`status: closed`). Ask the user for cause or response if you don't know it — never invent one.
   **Reconcile the RAID register** (`raid-log` skill) in the same pass: a risk that happened gets `state: happened` and `became: DEV-###`; a late dependency gets its `actual` and `dev`; new risks, rating changes and closures get `history` lines dated in this period; blockers from the period's close-outs are `I-##` issues; client decisions and actions are `ask:` blocks. `--check` runs the register check too.
   **Change requests:** a deviation that can't be absorbed gets `response: cr_raised` and a `cr: CR-##`, and the `change-request` skill drafts the CR. Re-run `--check` until it exits 0.
2b. **Update outcome status** in your draft's Section 2 — available / in progress / later than planned / not started, with a plain sentence on what each means for the client right now (including partial availability).
3. **Set overall status** using the rules in the blueprint's Section 1 (🟢/🟡/🔴 per schedule, scope, budget). Apply them literally; don't round a 🟡 up to 🟢.
4. **Render.**
   - Status strip (always): `python scripts/render_roadmap.py outputs/plan/roadmap.yaml --mode compact --as-of <report date> --width <profile text_width_in> -o outputs/updates/strip-<report date>.png` — width from `templates/smartdata/template-profile.yaml`.
   - Full roadmap (only when Section 2 is included, or for the appendix): `python scripts/render_roadmap.py outputs/plan/roadmap.yaml --mode status --as-of <report date> -o outputs/updates/roadmap-<report date>.png`
   - `python scripts/render_roadmap.py outputs/plan/roadmap.yaml --as-of <report date> --milestone-table` → paste into Section 4.
   - `python scripts/render_roadmap.py outputs/plan/roadmap.yaml --raid-table asks` → Section 5 (then add a line for each CR awaiting a decision).
   - `python scripts/render_roadmap.py outputs/plan/roadmap.yaml --raid-table update-risks --since <previous report date>` → Section 7 (changes only).
   Look at the image before using it.
5. **Provenance.** When you start drafting, run `python scripts/disclosure.py init <doc>.md --kind progress-update`; after every write or revision, `disclosure.py stamp <doc>.md --by project-manager` with the files and IN IDs it was written from (`--input`) and the library concepts the librarian returned (`--concepts`); and *before* every revision, `disclosure.py observe <doc>.md`, so the user's own edits are recorded as edits. See `smartdata-document`, "AI usage disclosure". Progress updates are reviewed as a whole document.
   **Draft** `outputs/updates/progress-update-<NN>-<report date>.md` following `templates/progress-update-blueprint.md` and the Markdown conventions in `scripts/build_docx.py` — front matter for the title block (no document-control table, so the status strip lands in the top half of page 1), `> [!WARNING] DEV-### — …` for each deviation block. Translate the internal close-outs into client language: drop per-role burn and internal-only detail, keep every deviation. If there are no deviations, say so explicitly in Section 1 and Section 3.
6. **Instantiate in the Smart Data template** → same name, `.docx`, by running the `smartdata-document` skill. **The `.docx` is the deliverable.** Embed the status strip at full text width at the top of Section 1, directly under the header, so it and the at-a-glance summary share the top half of page 1. Embed the full roadmap in Section 2 or the appendix only if used.
7. **Review and present.** Run the self-check in `templates/writing-for-the-customer.md`, reading page 1 as the client sponsor; rewrite anything that fails. Open the `.docx` and check it. Present it with a short summary of what changed since last report — especially new deviations and anything needing a client decision. Sending it to the client is the user's call. Hand it over with `disclosure.py status`, record the review only when the user says they reviewed it, and run `disclosure.py send` when they say it went out.
8. **Log** one line in `outputs/updates/log.md`: update #, date, overall status, open DEV ids.
9. **Update the library.** Dispatch the `librarian` (or run `library-sync`) to fold this update, the roadmap changes and any new deviations, risks, decisions or definitions into the engagement's OKF library.

## If a deviation needs a change request

When a deviation can't be absorbed (moves a client-visible milestone, scope, or budget beyond tolerance), mark `response: cr_raised`, give it `cr: CR-##`, and run the `change-request` skill, which records the CR in `roadmap.yaml` `change_requests` and drafts the client document. Put the decision in Section 5. Once the user confirms the client approved it, re-baseline via the `project-plan` skill.

## Never

- Never move a baseline date to make a report look on track.
- Never issue an update while `--check` fails (undocumented slips, CR problems, or a failing RAID register).
- Never send the update anywhere yourself.
