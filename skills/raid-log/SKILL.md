---
name: raid-log
description: >
  This skill should be used whenever a risk, assumption, issue or dependency
  is raised, changes or closes on an engagement, or when the user says
  "RAID", "RAID log", "risk register", "log a risk", "log an assumption",
  "add a blocker", "what are our open risks", or "/raid-log". Run by the
  project-manager agent (architecture-lead writes to the register at each
  gate). It keeps outputs/raid.yaml — the engagement's single register of
  risks (R-##), assumptions (A-##), issues (I-##) and dependencies
  (DEP-##) — checks it, renders the internal RAID log, and generates the
  RAID tables that the brief, the plan and progress updates use.
metadata:
  version: "0.1.0"
---

## The register

`outputs/raid.yaml` is the one place risks, assumptions, issues and dependencies are recorded. Schema, states and rules: `templates/raid-template.yaml`. Worked example: `examples/riverbend-supply/raid.yaml`.

- **Started at Gate 1**, by architecture-lead: every tracked assumption and every blocking gap from the Skeptic/Practical Planner check gets an ID here. The roadmap doesn't exist until after Gate 3, which is why the register is its own file.
- **Written first, reported second.** Plan sections 8 and 9, the brief's section 4, progress-update sections 5 and 7, and the Gate 1 findings' assumptions and open questions are generated from the register. Never retype a risk into a document; change the register and regenerate the table.
- **IDs are permanent.** `python scripts/raid.py next outputs/raid.yaml R` gives the next free ID. Plan-time IDs (`A-##`, `DEP-##`, `R-##` in `templates/project-plan-blueprint.md`) are the register's IDs, not a second numbering.
- **Nothing is deleted.** A risk that happens is set to `happened` with `became: DEV-###` (if it moved a date) or `I-##` (if it's now a live blocker). An assumption that proves false is `invalidated` with `resolved_by: DEV-###` or `CR-##`. A closed issue keeps its resolution.

## Operations

**Add or change an item.** Edit `outputs/raid.yaml` (create it from `templates/raid-template.yaml` if it doesn't exist, keeping only the header comments). Set `updated:` to today. For a risk, add a `history` line for every change (`raised`, `rating`, `happened`, `closed`) with the date; progress-update section 7 reads those lines. Record `source:` (the gate, the close-out, the plan, or an intake ID such as `IN-007 §2`).

**Where items come from:**

| Event | Goes in as |
|---|---|
| Practical Planner "non-blocking" verdict | `A-##`, with its *if false* and *revisit trigger* |
| Skeptic gap the Lead rules blocking | `I-##`, `kind: question`, with the unblock condition and who must answer |
| Plan drafted (project-plan step 1b) | `R-##`, `DEP-##` for each plan risk and client dependency; reuse existing IDs |
| Weekly close-out blocker | `I-##`, `kind: blocker`, owner and unblock condition (or update the existing one) |
| A risk happens | risk `happened` + `became:`; a new `DEV-###` in `roadmap.yaml` if a date moved, or a new `I-##` |
| Dependency arrives late | `actual:` date, `dev: DEV-###` |
| Assumption proves false | `invalidated` + `resolved_by:`; raise a CR (`change-request` skill) if it changes scope, dates or budget |
| Client must decide or act | an `ask:` block (text, why in outcome terms, who, need-by) on the issue or dependency |

**Check.** `python scripts/raid.py check outputs/raid.yaml --roadmap outputs/plan/roadmap.yaml` (omit `--roadmap` before Gate 3). It fails (exit 2) when an open risk has no owner or mitigation, a dependency is past need-by with no DEV, an invalidated assumption has no DEV or CR, an open issue has no unblock condition, or an ID or reference is wrong. `render_roadmap.py --check` runs the same check, so a progress update can't be issued past a failing register. Fix the register; never weaken the item to pass.

**Generate a table.** `python scripts/raid.py table outputs/raid.yaml <kind>`:

| Kind | Used in |
|---|---|
| `assumptions`, `questions` | Gate 1 discovery findings (tracked assumptions; blocking open questions) |
| `brief` | Decision brief section 4 |
| `plan-assumptions`, `plan-risks` | Project plan sections 8 and 9 |
| `update-risks --since <last report date>` | Progress update section 7 (changes only) |
| `asks` | Progress update section 5 (client decisions and actions) |

The generated text is the starting point: tighten the wording for the reader if needed, but never change an ID, a date, an owner or a rating in the document without changing the register.

**Render the internal log.** `python scripts/raid.py render outputs/raid.yaml -o outputs/raid/raid-log.md`. Internal: open items first, all four lists, risk history, and any check failures at the top. Regenerate it whenever the register changes; never edit it by hand. The client sees RAID through the plan and progress updates, not as a separate document.

**Library.** After the register changes, the librarian's sync runs `python scripts/okf_sync.py raid outputs/raid.yaml library --producer <actor> --roadmap outputs/plan/roadmap.yaml`, which keeps `Risk`, `Assumption`, `Issue` and `Dependency` concepts in step deterministically (see `library-sync`).

## Writing items

Write each item the way the client will read it in the plan: what could stop or delay which outcome, not which component might break. "Some sales can't be credited to a branch (O3)", not "drop-ship rows have null plant codes". Owners are named people or roles, never "TBD". Mitigations are actions with an owner, not hopes.

## Never

- Never delete an item or reuse an ID.
- Never mark a risk closed or an assumption holding to make a report look better; the state follows the facts.
- Never put hours, rates or credentials in the register.
- Never invent an owner, a cause or a date; ask the user.
