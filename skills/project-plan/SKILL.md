---
name: project-plan
description: >
  This skill should be used after Gate 3 — once the decision brief and
  outputs/estimate.md exist — when the user says "build the project plan",
  "draft the plan", "make the roadmap", "baseline the plan", or
  "/project-plan". Run by the project-manager agent. It turns the brief's
  phasing and the estimate into a client-facing project plan with a visual
  roadmap, recorded in outputs/plan/roadmap.yaml and instantiated in the
  Smart Data document template. On client approval it locks the plan as
  the baseline that every progress update reports against.
metadata:
  version: "0.1.0"
---

## When to invoke

- The decision brief exists (ideally client-approved at Gate 3) and `outputs/estimate.md` exists.
- The user asks for a project plan, roadmap, or to baseline the plan.
- The client has approved a draft plan and it needs to be locked as **Baseline v1.0** (see "Locking the baseline").
- A change request has been approved and the plan needs re-baselining.

## Write for the customer

The plan is a promise of **outcomes on dates**, written for the client sponsor. An outcome is something the business can do once we've delivered — a solution to its problem — stated professionally ("Riverbend has a single, trusted source of truth for customer master data"). There is one list of outcomes: no separate capabilities or benefits; anything worth calling out is its own outcome. Follow `templates/writing-for-the-customer.md` throughout: outcomes first; technical detail only where it explains what an outcome depends on or what could stop it. Every phase and milestone must trace to an outcome or be plainly labelled as enabling work. Model the finished document on `examples/riverbend-supply/project-plan.docx`.

## Inputs

- [ ] `outputs/decision-brief.md` — Section 1 (problem), Section 5 (phasing), Section 4 (risks / assumptions)
- [ ] `outputs/estimate.md` — hours/cost ranges by phase
- [ ] Discovery findings — client obligations, dependencies, stated deadlines
- [ ] The RAID register, `outputs/raid.yaml` — assumptions and open questions since Gate 1
- [ ] The Smart Data template and its profile in `templates/smartdata/` (see the `smartdata-document` skill)

If the brief or estimate is missing, say which and stop — don't invent phasing. **The deliverable is a Word document in the Smart Data template**; the Markdown is the working source only. If the template can't be found, build everything else and say plainly that the `.docx` is owed.

## Steps

1. **Outcomes first.** Draft the plan's outcomes (`O#`) from the brief — each with who benefits, how they'll know, and the phase that delivers it — and confirm them with the user before scheduling anything. Record them in `roadmap.yaml`'s `outcomes` block.
1b. **Phases, milestones, dates → `outputs/plan/roadmap.yaml`.** Copy `templates/roadmap-template.yaml` and replace the sample content. Phases come from brief Section 5 (you inform the phasing; `architecture-lead` owns the narrative). Name each milestone for the outcome it marks, in terms the client can verify. Fill only `baseline` blocks; leave `forecast`, `actual`, `deviations` empty and `baseline.approved` blank. Set `tolerance_days` with the user (default 2). Assign IDs: `P#`, `M#`, and number deliverables `D#`. Assumptions, dependencies and risks are **not minted here**: read their existing IDs from `outputs/raid.yaml`, and add the plan's new risks and client dependencies to the register (`raid-log` skill; `raid.py next`) before drafting. Link each to the outcomes it affects.
2. **Sequencing check.** Confirm every phase start sits after its dependencies and the end date lands on any stated deadline. If it doesn't, say so before going further.
3. **Render the roadmap.** Copy `roadmap_style` from `templates/smartdata/template-profile.yaml` into `roadmap.yaml`'s `style:` first, then
   `python scripts/render_roadmap.py outputs/plan/roadmap.yaml --mode plan-compact --width <profile text_width_in> -o outputs/plan/roadmap-baseline.png`
   (`scripts/` is relative to this plugin's root). `plan-compact` matches the status strip used in every progress update, so the client sees the same picture throughout. Look at the image before using it.
4. **Provenance.** When you start drafting, run `python scripts/disclosure.py init <doc>.md --kind project-plan`; after every write or revision, `disclosure.py stamp <doc>.md --by project-manager` with the files and IN IDs it was written from (`--input`) and the library concepts the librarian returned (`--concepts`); and *before* every revision, `disclosure.py observe <doc>.md`, so the user's own edits are recorded as edits. See `smartdata-document`, "AI usage disclosure".
   **Draft the plan** at `outputs/plan/project-plan.md`, following `templates/project-plan-blueprint.md` section by section, using the Markdown conventions in `scripts/build_docx.py` (front matter for the title block, document-control table and footer title; `> [!NOTE]` / `> [!WARNING]` for callouts). Every table that has a source in `roadmap.yaml` is generated from it — never retyped dates. Sections 8 and 9 are generated from the register: `python scripts/raid.py table outputs/raid.yaml plan-assumptions` and `plan-risks`.
5. **Instantiate in the Smart Data template** → `outputs/plan/project-plan.docx`, by running the `smartdata-document` skill (read the template if its profile is missing or stale, build with `build_docx.py`, check every page).
6. **Review.** Run the self-check in `templates/writing-for-the-customer.md` against page 1 and every phase block, reading as the client sponsor; rewrite anything that fails. Then open the `.docx` (render to PDF/images) and check the roadmap, tables and cover page before handing it over. Present the plan with its section checklist (`disclosure.py status`); record reviews only as the user states them; revise; regenerate `.md`, image and `.docx` together on every revision.

## Locking the baseline

When the user says the client has approved the plan:

- Set `baseline.approved` to the approval date and `baseline.version` to `"1.0"`.
- Re-render the roadmap (subtitle now shows "approved"), update the plan's document control and Section 11 baseline history, regenerate the `.docx`.
- From here on **never edit any `baseline` block** except through a re-baseline.
- Dispatch the `librarian` (or run `library-sync`) so the library records the approved baseline: its outcomes, phases and milestones lose `status: draft`.

## Re-baselining (approved change request only)

- The CR must be in `change_requests` with `status: approved`, `decided_on` and `decided_by`, recorded only when the user said the client approved it (`change-request` skill). `render_roadmap.py --check` fails on a `rebaselines` entry whose CR isn't approved.
- Record the CR in `rebaselines` with version, date, CR id, summary.
- Bump version: minor (1.0 → 1.1) for date shifts, major (→ 2.0) for scope change.
- Overwrite the affected `baseline` blocks with the approved new dates, close the deviations the CR resolved, and archive the previous `roadmap.yaml` as `outputs/plan/archive/roadmap-v<old>.yaml` so the old baseline stays visible.
- Regenerate the plan with the new version and an updated baseline-history table.

## Never

- Never present dates in the plan that aren't in `roadmap.yaml`.
- Never re-baseline without an approved change request named by the user.
- Never rewrite the decision brief's Section 5 — flag conflicts to `architecture-lead`.
