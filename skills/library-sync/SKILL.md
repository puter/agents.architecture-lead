---
name: library-sync
description: >
  This skill should be used by the librarian agent — or when the user says
  "sync the library", "update the library", "library health", or
  "/library-sync" — to bring an engagement's OKF v0.3 knowledge library
  (<project>/library/) up to date with the engagement's roadmap, documents
  and git history. It runs unattended after engagement events (gate
  closures, plan baseline, progress updates, weekly close-outs) and on a
  schedule, and leaves the bundle validated with every change logged.
metadata:
  version: "0.1.0"
---

## Before you start

- Load the `okf-generate` skill (how to write OKF correctly) and read `templates/library-types.md` (what this library contains and how it's laid out).
- Find the engagement project folder and its `library/`. If there is no library, create it — the first roadmap sync writes the root `index.md` (with `okf_version: "0.3"`, title, description) and `log.md`.
- Read the root `index.md` frontmatter: `x-sd-sync` tells you what was ingested last time (`at`, `roadmap_modified`, per-repo `last_commit`, `documents` with their modified times). Everything newer is in scope.
- Your actor for `generated.by` is `<agent product>/<model>` — for example `claude-code/claude-opus-5-5`.

## Step 1 — Roadmap → plan concepts

```bash
python scripts/okf_sync.py roadmap <project>/outputs/plan/roadmap.yaml <project>/library \
    --producer "<your actor>"
```

Deterministic. It creates/updates Outcome, Phase, Milestone, Deviation, Change Request and Plan Baseline concepts, keeps every key and line it doesn't own (including `verified` history and text below its markers), advances `generated.at` only when meaning changes, deprecates items that left the roadmap, sets `status: draft` while the plan isn't approved, sets `stale_after` from `reporting.next_report`, regenerates indexes and logs the change. Skip if there's no roadmap yet (pre-Gate 3).

## Step 1b — RAID register → risk, assumption, issue and dependency concepts

```bash
python scripts/okf_sync.py raid <project>/outputs/raid.yaml <project>/library \
    --producer "<your actor>" [--roadmap <project>/outputs/plan/roadmap.yaml]
```

Deterministic, same guarantees as Step 1. One concept per `R-##` (`risks/`), `A-##` and `DEP-##` (`assumptions/`) and `I-##` (`issues/`). If a concept with the same `x-sd-id` already exists (one you wrote by hand before the register existed) it's updated in place: the generated block goes on top and your text below it survives. Open items get `stale_after` from the roadmap's reporting cadence. Runs from Gate 1 on; pass `--roadmap` once a roadmap exists. Don't write Risk, Assumption, Issue or Dependency concepts by hand when the register exists: change the register.

## Step 1c — Intake ledger → input concepts

```bash
python scripts/okf_sync.py intake <project>/outputs/intake/ledger.yaml <project>/library \
    --producer "<your actor>" --project <project>
```

One `Input` concept per `IN-###` under `inputs/`: what it was, where it is now, what it fed (linked to the concepts it became), and whether it's absorbed (computed by `intake.py`). Skip if the engagement has no ledger.

## Step 2 — Documents → knowledge

For each engagement document new or changed since the sync point, update the concepts it informs (see the source column in `templates/library-types.md`):

| Document | Concepts to create or update |
|---|---|
| `outputs/discovery-findings.md` | Engagement (problem, scope), Stakeholders, Assumptions, Source Systems, Definitions |
| `outputs/decision-brief.md` | Decision Brief, Architecture Options (rejected alternatives, `x-sd-state: rejected`), Risks |
| `outputs/adrs/ADR-*.md` | Decision (one per ADR; superseded ADR → `deprecated` + `superseded_by`) |
| `outputs/plan/project-plan.md` | Engagement, Stakeholders (roles, sign-offs), Definitions (scope terms); risks, assumptions and dependencies come from the register (Step 1b) |
| `outputs/updates/progress-update-*.md` | Progress Report; new Definitions or system facts from the appendix; Lessons from deviations; context paragraphs below the generated block of Risk and Change Request concepts |
| `outputs/changes/CR-*.md` | Context below the Change Request concept's generated block: why, options considered, the decision (never hours or cost) |
| `outputs/status/status-*.md` | Blockers that became knowledge (e.g. an access process); RAID changes come from the register |
| `outputs/diagrams/master-map.md`, matrices | Architecture concepts (link the diagram asset or `project://` path) |
| `reference/*` | Reference concepts for standing policies and standards (summarise; cite; don't copy wholesale) |

How to write each concept: follow `okf-generate` §3–§5 — one concept per file, `type` from the vocabulary, one-sentence `description`, `x-sd-id` for engagement IDs, `x-sd-state` for engagement state, `sources` with `project://` resources and `last_modified`, per-claim footnotes for anything disputable, relative body links to related concepts (outcomes, phases, decisions), `generated` with your actor. Update in place when the concept exists; write only what changed; keep everything you don't own.

Draft status: a concept sourced from an unapproved document (a brief before client approval, a plan before baseline, an ADR marked proposed) gets `status: draft`; remove it when the source is approved.

## Step 3 — Git history → as-built knowledge

For each repo in `roadmap.yaml` `time_tracking.repos`:

```bash
git -C <repo> log --since="<x-sd-sync.at>" --no-merges --name-status --pretty='@@%H|%aI|%s'
```

(or `<last_commit>..HEAD` when the sync point records it). Group commits by the asset they touch — a pipeline, a table or model definition, a report, infrastructure — and create or update `architecture/data/` and `architecture/systems/` concepts: what the asset is and does, its grain or schedule, lineage (links to upstream/downstream concepts), where it lives in the repo, and which outcome it serves. Cite commits as sources: `https://github.com/<org>/<repo>/commit/<sha>` when the remote is GitHub (from `git remote get-url origin`), otherwise `git://<repo-name>@<sha>`. Don't create a concept per commit; don't record secrets, connection strings, or credentials even if a commit contains them (note that access exists, and who grants it).

## Step 4 — Health

- **Stale:** for every concept with `stale_after` in the past (`okf-consume`'s `scan.py --stale`), re-check it against its sources. If still true, move `stale_after` to the next cycle (it's a review, so `generated.at` doesn't change unless the content does). If not, update it.
- **Superseded / moved:** deprecate, set `superseded_by`, leave a stub at the old path. Never delete.
- **Links:** repair broken links where the target was renamed; leave genuinely unwritten targets (OKF tolerates them) only if they point to knowledge worth writing next.
- **Indexes and log:** `python scripts/okf_sync.py index <library> --roadmap <roadmap>` after manual writes; `python scripts/okf_sync.py log <library> --entry "**Update**: …"` for each change you made by hand (the roadmap step logs its own).

## Step 5 — Validate

```bash
python3 <okf-generate skill dir>/scripts/validate.py <project>/library
```

Fix every error (conformance) and every warning, except W120 for a deliberate non-concept file. If the validator can't run, use `python scripts/okf_sync.py check <library>`. Don't finish with a non-conformant bundle.

## Step 6 — Record the sync point and report

Update the root `index.md` frontmatter key `x-sd-sync` (keep every other key):

```yaml
x-sd-sync:
  at: "2027-01-15T21:05:00Z"
  roadmap_modified: "2027-01-15T21:40:00Z"
  repos: { riverbend.fabric: 9f3c2a1 }
  documents: { "outputs/updates/progress-update-03-2027-01-15.md": "2027-01-15T20:58:00Z" }
```

Report in a few lines: created / updated / deprecated, stale concepts refreshed, facts left out for lack of a source, source conflicts, validation result. Raise to the user only what needs a person.

## Unattended runs

This skill is designed to run with no one watching: after `project-manager` issues a progress update or closes out a week, after `architecture-lead` closes a gate, or as a scheduled task (e.g. a weekly "sync the <engagement> library" task). In those runs, never stop to ask; leave out anything you can't source, log what you did, and put anything that needs a person in the report.
