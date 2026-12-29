# Engagement Library — OKF v0.3 Conventions

Each engagement keeps one **OKF v0.3 bundle** at `<project>/library/`: the project's long-term memory, written and maintained by the `librarian` agent, read by people and by every other agent in this plugin. OKF itself is minimally opinionated (only `type` is required); this file is the *content model* the librarian applies so every engagement library has the same shape. Where this file and OKF disagree, OKF wins: the spec is `SPEC.md` in [open-knowledge-format/open-knowledge-format](https://github.com/open-knowledge-format/open-knowledge-format), and the bundled `okf-generate` / `okf-consume` skills implement it.

---

## Layout

```
library/
  index.md                    # bundle root: okf_version "0.3", title, description, x-sd-* sync state
  log.md                      # every change, newest date first
  engagement/
    overview.md               # Engagement — problem, scope, current state in one page
    stakeholders/<slug>.md    # Stakeholder — role, what they decide or sign off
  outcomes/O1-<slug>.md       # Outcome — what the business can now do (managed from roadmap.yaml)
  plan/
    baseline.md               # Plan Baseline — current baseline version, approval, link to the plan
    phases/P1-<slug>.md       # Phase (managed)
    milestones/M1-<slug>.md   # Milestone (managed)
  decisions/
    decision-brief.md         # Decision Brief — the chosen architecture and why
    ADR-001-<slug>.md         # Decision — one per ADR
    options/<slug>.md         # Architecture Option — alternatives considered, and why set aside
  changes/
    DEV-001-<slug>.md         # Deviation (managed)
    CR-01-<slug>.md           # Change Request (managed from roadmap.yaml change_requests)
  risks/R-01-<slug>.md        # Risk (managed from outputs/raid.yaml)
  issues/I-01-<slug>.md       # Issue (managed from outputs/raid.yaml)
  assumptions/A-01-<slug>.md  # Assumption   (and DEP-01-<slug>.md: Dependency) (managed from outputs/raid.yaml)
  architecture/
    systems/<slug>.md         # Source System, Platform — what it is, how we connect, constraints
    data/<slug>.md            # Dataset, Table, Pipeline, Semantic Model, Report — as built
  definitions/<slug>.md       # Definition — business terms as this client uses them ("margin")
  reports/progress-update-03.md   # Progress Report — what it said, links to what changed
  lessons/<slug>.md           # Lesson Learned — what we'd do differently, from deviations and retros
  references/<slug>.md        # Reference — pointers to (or copies of) external material
  inputs/IN-001-<slug>.md     # Input — every input received, what it fed, where it is now (managed from the intake ledger)
```

Create directories only when there is something to put in them. Reuse names already in the bundle.

## Concept types

| `type` | One file per | Key body sections | Typical source |
|---|---|---|---|
| `Engagement` | engagement | Problem · Scope · Current state · Key links | decision brief §1, plan §1/§3, latest progress update |
| `Stakeholder` | client or consultancy person with a role | Role · Decides / signs off · Involvement | plan §7, discovery findings |
| `Outcome` | plan outcome (`O#`) | What the business can do · How they'll know · Delivered in · State and history | `roadmap.yaml` `outcomes`, plan §2, progress updates §2 |
| `Phase` | plan phase (`P#`) | Outcomes delivered · Dates (baseline / current) · Exit criteria · State | `roadmap.yaml`, plan §5 |
| `Milestone` | plan milestone (`M#`) | What's true when hit · Baseline / expected / actual · Sign-off | `roadmap.yaml`, plan §6 |
| `Plan Baseline` | baseline version | Version · Approved by/when · What changed (re-baselines) | plan §11–12, `roadmap.yaml` `baseline`, `rebaselines` |
| `Decision Brief` | brief | Recommendation · Why · Alternatives · Risks | `outputs/decision-brief.md` |
| `Decision` | ADR | Context · Decision · Consequences · Status | `outputs/adrs/ADR-*.md` |
| `Architecture Option` | option considered at Gate 2 | What it was · Why set aside | Gate 2 discussion, brief §3 |
| `Deviation` | `DEV-###` | What changed for the client · Why · Response · Affects | `roadmap.yaml` `deviations`, progress updates §3 |
| `Change Request` | `CR-##` | Request · Arises from · Milestones if approved · Decision · Re-baseline (never hours) | `roadmap.yaml` `change_requests` (managed), CR documents |
| `Risk` / `Assumption` / `Dependency` | `R-##` / `A-##` / `DEP-##` | Statement · Outcome affected · Mitigation / if false · Owner · State | `outputs/raid.yaml` (managed); plan §8–9, progress updates §7 for context |
| `Issue` | `I-##` | Statement · Kind (blocker / question) · Unblocked when · Owner · Need by · From risk / DEV | `outputs/raid.yaml` (managed) |
| `Source System`, `Platform` | system | What it is · Access · Constraints · Gotchas | discovery, ADRs, commits, appendix notes |
| `Dataset`, `Table`, `Pipeline`, `Semantic Model`, `Report` | built asset | What it holds/does · Grain/schedule · Lineage (links) · Where it lives | git history, repo files, ADRs |
| `Definition` | business term | Definition as this client uses it · Rules · Where it's applied | definition documents, reconciliation notes |
| `Progress Report` | progress update issued | Summary · Deviations raised/closed · Decisions requested | `outputs/updates/*.md` |
| `Lesson Learned` | lesson | What happened · What we'd do differently | deviations, close-outs, retros |
| `Reference` | external material | What it is · Why it matters | links, `reference/` folder |
| `Input` | `IN-###` | What it was · Where it is now · What it fed (links) · Absorbed or not | `outputs/intake/ledger.yaml` (managed) |

Unknown types are always allowed (OKF §4.1); add one only when none of these fits, and reuse it consistently.

## Frontmatter conventions

```yaml
---
type: Outcome
title: "O1 — Single source of daily sales and cost data"
description: "Riverbend has a single, automatically refreshed source of daily sales and cost data for every branch."
tags: [outcome, p2]
x-sd-id: O1                       # the engagement's own stable ID (O#, P#, M#, DEV-###, ADR-###, R-##…)
x-sd-state: in-progress           # engagement state; see below — NOT the OKF status
x-sd-engagement: riverbend-margin
sources:
  - id: roadmap
    resource: "project://outputs/plan/roadmap.yaml"
    title: Engagement roadmap data
    last_modified: "2027-01-15T16:40:00-05:00"
generated: { by: "claude-code/claude-opus-5-5", at: "2027-01-15T21:05:00Z" }
stale_after: "2027-02-01"
---
```

- **Extension keys** use the `x-sd-` prefix (OKF §4.1). Keep every key you don't own.
- **`x-sd-state`** carries engagement state (`planned`, `in-progress`, `delivered`, `at-risk`, `late`, `open`, `closed`, `accepted`, `rejected`, `superseded`). It is separate from OKF **`status`**, which is about the *knowledge*: omit it (stable) normally; `draft` while the source itself is unapproved (a plan before baseline, a brief before client approval); `deprecated` + `superseded_by` when the knowledge is replaced (a superseded ADR, an old baseline, a moved concept). A closed risk or a delivered outcome is still *stable* knowledge.
- **Sources outside the bundle** use a `project://` URI for files in the engagement folder (`project://outputs/adrs/ADR-003-workspace-per-domain.md`) and a commit permalink for code (`https://github.com/<org>/<repo>/commit/<sha>`, or `git://<repo-name>@<sha>` when there's no remote). Both are absolute URIs, so consumers treat them as external (OKF §6). Copy a source into `references/` only when the original may move and the content matters.
- **Inputs** that came through intake are cited by their stored original, whose path never changes: `{ id: IN-007, resource: "project://sources/IN-007-<name>", title: "Mark Ellison's request, 13 Jan" }`. The ID resolves through the ledger (`scripts/intake.py resolve`), so a citation survives any later move.
- **Per-claim footnotes** for anything a reader might dispute: `Go-live holds.[^pu03]` with `[^pu03]` matching a `sources[].id`.
- **`generated`** is set by the librarian on every meaningful change: `by` is `<agent product>/<model>` (e.g. `claude-code/claude-opus-5-5`); `at` is the current UTC time. Format-only fixes keep the old value.
- **`verified`** is never written by the librarian for its own content. A `human:<id>` event is recorded only when a person confirms a concept, asks for it to be recorded, and states their id (OKF §5.3, `okf-generate` rule 4). The library is therefore mostly *unverified* — which is honest: it is agent-maintained memory, and every answer from it says so.
- **`stale_after`** only from a known cycle. State-bearing concepts (Engagement, Outcome, Phase, Milestone, open Risk, open Deviation) go stale shortly after the next scheduled progress update: `roadmap.yaml` `reporting.next_report` + 3 days. Decisions, definitions and as-built assets get no `stale_after` unless their source has a review date.
- **Links** in the body are relative to the file (`../plan/phases/P2-daily-data-flowing.md`); path fields (`superseded_by`, `sources[].resource` inside the bundle) start with `/`.

## What the library does *not* hold

- Hours, rates and individual time records (the time recap and estimate stay in `outputs/`).
- Personal or sensitive details about people beyond their role on the engagement.
- Credentials, connection strings, keys — describe *that* access exists and who grants it, never the secret.
- Unreviewed queries presented as sanctioned. A metric with a sanctioned computation may become an OKF `Attested Computation` only when copied from an approved source (`okf-generate` rule 5).
