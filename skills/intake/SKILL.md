---
name: intake
description: >
  This skill should be used whenever new material reaches an engagement —
  files dropped in <project>/inbox/ (notes, emails, SOWs, client policies,
  spreadsheets, transcripts) — and when the user says "process the inbox",
  "I dropped some files in", "triage this", "where did this come from?",
  "intake", or "/intake". Also at the start of each gate and at every weekly
  close-out. Run by the project-manager agent; routing into discovery
  findings or the brief goes through architecture-lead. It registers each
  input with an IN-### ID and checksum, extracts the items it contains and
  proposes a destination for each, writes them only after the user confirms,
  moves the original to the permanent sources/ store, and checks which
  inputs are fully absorbed.
metadata:
  version: "0.1.0"
---

## The idea

Every input gets an ID when it lands; every fact derived from it cites that ID; "fully absorbed" is computed, not judged. Originals live permanently in `sources/IN-###-<name>`, so citations never break and nothing needs re-reading to know where it went. Ledger schema: `templates/intake-ledger-template.yaml`. Worked example: `examples/riverbend-supply/intake/ledger.yaml`.

```
<project>/
  inbox/                     # landing zone: anything not yet triaged
  sources/IN-007-<name>      # permanent store of originals (paths never change)
  outputs/intake/ledger.yaml # every input: ID, checksum, received, items, where each went
```

`notes/` and `reference/` still work for engagements that started before intake: the sweep (`workspace-maintenance`, sweep mode) backfills IN IDs for them.

All commands: `python scripts/intake.py <command> <project> ...` (`scripts/` is relative to this plugin's root).

## Steps

1. **Register.** `intake.py register <project>` registers every file in `inbox/`: next `IN-###`, SHA-256, received date (file date; pass `--received` if the user says otherwise), original name, `state: registered`. A file identical to an earlier input is registered as `duplicate` with `duplicate_of:`; say so and propose archiving it rather than triaging it again.
2. **Triage: read and extract.** Read each registered input in full. Fill in its `kind` and one-line `summary` in the ledger. Extract every item that matters, and propose a destination for each:

   | Item | Destination |
   |---|---|
   | Requirement, constraint | `outputs/discovery-findings.md` before Gate 1 closes; after Gate 1, a proposed change to architecture-lead (it owns the findings and the brief) |
   | Risk, assumption, issue, dependency, blocking question | `outputs/raid.yaml` (`raid-log` skill), with `source: "IN-007 §2"` |
   | Decision | an ADR candidate for architecture-lead (`architecture-decision-record`) |
   | Client action, readiness item | the plan's "what we need from you" / a RAID dependency with an `ask:` |
   | Business term, system fact | the library (librarian), citing the input |
   | Standing policy or standard | `reference/`-class constraint: summarise in findings as a Hard constraint; the original stays in `sources/` |
   | Change to what the baselined plan promised | the project-manager, as a candidate change request |
   | Nothing actionable | `rejected`, with a one-line reason (an aside, a duplicate fact, a preference already captured) |

   Record each as a proposed route: `intake.py route <project> IN-007 --text "..." --kind risk --to outputs/raid.yaml --as R-06 --ref "§2"`.
3. **Confirm in one pass.** Show the user one table for the whole batch: input, item, kind, proposed destination (and ID it becomes). They confirm, correct or reject in one reply. Nothing is written to a destination before this.
4. **Write and cite.** Write each confirmed item to its destination with the citation: `source: IN-007` in YAML, a short `(IN-007)` tag in internal Markdown, and an invisible `<!-- source: IN-007 -->` comment in client Markdown (the Word builder skips comments, so client documents stay clean). Library concepts cite the stored original as a `sources` entry with `id: IN-007` and `resource: project://sources/IN-007-<name>`. Then `intake.py confirm <project> IN-007`.
5. **Store.** `intake.py store <project> IN-007` moves the original to `sources/IN-007-<name>` (it refuses while any item is still proposed). Moving is part of the confirmed triage; never move anything the user hasn't confirmed.
6. **Check.** `intake.py check <project>` reports, per input, whether it's absorbed and why not: an item still proposed, a destination that no longer cites the ID, an open RAID question sourced from it, a missing original. Also files in `inbox/` not registered yet, and inputs registered but still sitting in `inbox/`. Report the gaps; fix what's yours to fix.
7. **Library.** The librarian's sync runs `python scripts/okf_sync.py intake outputs/intake/ledger.yaml library --producer <actor> --project <project>`, giving each input an `Input` concept: what it was, what it fed (linked to the concepts it became), where it is now, absorbed or not.

`intake.py resolve <project> IN-007` answers "where is it now?" at any time.

## When it runs

- New files in `inbox/`, or the user says to process it.
- The start of each gate: architecture-lead asks for the inbox to be processed so the gate works from everything received.
- Weekly close-out: the project-manager reports inbox items not yet triaged and inputs not yet absorbed (from `check`).
- Requirements gathering at Gate 1 reads the triaged items and the originals in `sources/`, and every findings line carries its IN tag.

## Never

- Never delete an input, or move one without the user confirming the triage.
- Never write a routed item to a destination before the user confirms the batch.
- Never mark an input absorbed by hand; `check` computes it.
- Never copy credentials, personal data beyond a person's role, or secrets from an input into any destination; note that the input contains them and tell the user.
