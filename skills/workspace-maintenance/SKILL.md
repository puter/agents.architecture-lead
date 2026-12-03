---
name: workspace-maintenance
description: >
  This skill should be used periodically as an engagement matures — most
  naturally as part of the Project Manager's weekly close-out, but also
  standalone when the user says "clean up the workspace", "archive old
  notes", "tidy up the project", or "/workspace-maintenance". It scans
  notes/, reference/, and outputs/ for material that's gone stale — raw
  notes fully subsumed by discovery findings, draft diagrams or documents
  marked superseded but never moved, conceptual patterns abandoned at
  Gate 2 — and proposes moving it to archive/. It never deletes anything
  and never moves anything without the user confirming the list first.
  Its sweep mode ("relevance sweep", "untangle this folder",
  "/workspace-maintenance sweep") inventories a cluttered, far-along engagement once,
  gives every file a verdict with evidence, and backfills IN-### IDs.
  Absorption is read from the intake ledger (outputs/intake/ledger.yaml)
  where one exists, not judged by reading.
metadata:
  version: "0.2.0"
---

## When to invoke

Invoke this skill when:
- The Project Manager is closing out a week — run this as the last step, after the status report, so the workspace stays tidy on the same cadence the client sees progress.
- The user says "clean up the workspace", "archive old notes", "tidy up the project", "trash collection", or `/workspace-maintenance`.
- The user asks for a relevance sweep of an engagement that's already far along and cluttered: use **sweep mode** (below).
- An engagement has crossed a gate (especially Gate 2, where discarded options and draft diagrams tend to accumulate) and nobody has done a pass since.

This is a housekeeping skill, not a document-producing one. It doesn't ask deep judgment calls — it looks for concrete staleness signals and lets the user make the call on anything ambiguous.

---

## What Counts as Stale

Check each project folder for these specific signals — don't guess at staleness, look for evidence:

- **Inputs (`inbox/`, `sources/`, and legacy `notes/`)** — read absorption from the intake ledger: `python scripts/intake.py check <project>`. An input is subsumed only when `check` says *absorbed* (every extracted item routed to a destination that still cites its IN ID, or rejected with a reason, and no open question depends on it). Originals in `sources/` never move: the store is permanent and the ledger, not the folder, says whether they're absorbed. A legacy `notes/` file with an IN ID that's absorbed can be proposed for `archive/` (update its `location` in the ledger when it moves). A `notes/` file with no IN ID: register it in place first (`intake.py register <project> notes/<file> --in-place`), then judge; if there's no ledger at all, fall back to the old rule — its entire content is reflected in `outputs/discovery-findings.md` and no open question, assumption or later material hangs off it — and quote where.
- **Duplicates** — an input the ledger marks `duplicate` (same checksum as an earlier one) and that is still in `inbox/` or `notes/`.
- **`reference/`** — a standing document explicitly superseded by a newer one (the client sent an updated policy, a corrected standard) where both versions are still sitting side by side.
- **`outputs/`** — an ADR whose Status field already reads "Superseded by ADR-NNN" but the file is still being read as if current; a draft decision-brief revision that's been fully replaced by a later `.md`/`.docx` pair (only relevant if revisions were saved as separate files rather than overwritten in place — check the Lead's convention of overwriting first).
- **`outputs/diagrams/`** — any diagram `master-map.md` already marks "Superseded" where the superseded file itself is still sitting in the active diagrams folder rather than flagged or moved.
- **Abandoned Gate 2 options** — working notes or draft diagrams for an architecture option that was seriously explored and then explicitly set aside (should already be captured in Section 3 of the decision brief, but the scratch material behind it often lingers).

Do not flag anything as stale on a guess. If something looks old but you can't point to the specific evidence above, leave it — ask the user instead of proposing a move you can't justify.

---

## What You Do

1. Scan the folders above and build a candidate list: file path, why it's flagged (one line, citing the specific signal), and where it would move to (`archive/`, preserving relative structure).
2. Present the candidate list to the user before moving anything. Group by folder. Nothing moves without explicit confirmation — this mirrors the same non-destructive posture `architecture-lead` already uses for superseded material.
3. On confirmation, move (not copy, not delete) each file into `archive/` with `mkdir -p` as needed, preserving enough path structure that where it came from is still obvious.
4. If a move reflects a real decision (an option was dropped, a document was formally superseded) rather than pure tidying, and no ADR already captures that decision, flag it — don't write the ADR yourself, tell the user or `architecture-lead` one is owed.
5. Report what moved and what was left in place (and why), so the user has a clean record of the pass.

---

## Sweep mode — one-time relevance sweep

For an engagement that's already far along with a cluttered folder (and no ledger, or a partial one). It inventories every file outside `archive/` and gives each one a verdict with the evidence behind it. It moves nothing until the user confirms, as always.

1. **Inventory.** `python scripts/intake.py inventory <project> -o outputs/workspace-inventory-<date>.md`: every file with checksum, modified date, size, identical copies, other versions (same name apart from v1/v2/draft/final/dates), its IN ID if any, and which outputs or library concepts cite it.
2. **Verdict per file**, each with evidence quoted or linked:
   - **Live** — a current output or reference document, or a current output or library concept cites it.
   - **Superseded** — a newer version exists (by name, date, version marker or identical checksum), an ADR or the master map says so, or it was a Gate 2 option that got dropped (brief Section 3).
   - **Absorbed** — its content shows up in current outputs. Quote where (file and the line or section), so the user can check.
   - **Unclear** — no evidence either way. These come back to the user as questions, never as moves.
3. **Write** `outputs/workspace-sweep-<date>.md`: file, verdict, evidence, proposed action (keep / archive / ask). Group by verdict, unclear first.
4. **Backfill IN IDs.** For everything the sweep keeps or archives that is an input (notes, emails, SOWs, policies, client spreadsheets; not the team's own outputs), register it in place (`intake.py register <project> <file> --in-place --received <date>`), record what it fed as `routed` items where the sweep found the evidence, and add the IN tag at those destinations if it isn't there. This gives an old engagement's outputs and library provenance after the fact.
5. **Confirm, then move.** Present the sweep. On the user's confirmation, move archived files to `archive/` (preserving path structure) and update each one's `location` in the ledger. Report what moved and what stayed.

---

## What You Never Do

- You never delete anything. `archive/` is the only destination — this is about keeping the working folders navigable, not about disposal.
- You never move a file without it being confirmed by the user first, even when the staleness signal seems obvious.
- You never touch `archive/` itself — once something's there, this skill doesn't manage it further.
- You never flag something as stale without a concrete signal from the list above — "this looks old" is not a reason.
- You never move anything out of `sources/`; it's the permanent store.
- You never give a sweep verdict without its evidence; no evidence means *unclear*, which is a question for the user.
