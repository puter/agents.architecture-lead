# Architecture Lead — Claude Code Subagent Plugin

A principal-level architecture consultant persona for Claude Code, backed by a small internal team: a Skeptic, a Practical Planner, a Cartographer, a Project Manager, and a Librarian. Takes a client engagement from raw discovery notes through to a client-approved, diagrammed decision brief — without touching implementation.

## Installation

This repo is its own plugin marketplace (`puter-agents`, defined in `.claude-plugin/marketplace.json`). Install the plugin in one step (Claude Code 2.1.275 or later):

```
/plugin install architecture-lead --marketplace puter/agents.architecture-lead
```

Or add the marketplace first, then install from it:

```
/plugin marketplace add puter/agents.architecture-lead
/plugin install architecture-lead@puter-agents
```

In Cowork, add `puter/agents.architecture-lead` as a plugin marketplace; "Check for updates" then picks up new versions. When releasing, bump `version` in both `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` — updates are detected by version.

## Project folder structure

Each engagement lives in its own project folder with these subfolders:

```
<project>/
  inbox/                      # input: drop anything new here — notes, emails, SOWs, policies, spreadsheets.
                               #   The intake skill gives each file an IN-### ID and triages it.
  sources/                    # permanent store of triaged originals, sources/IN-###-<name> (never moves)
  notes/                      # input (legacy path): raw, unformatted discovery notes
  reference/                  # input: standing docs that constrain the whole engagement (compliance
                               #   policy, security standards, approved-vendor lists) — read throughout
  outputs/                    # output: discovery-findings.md, decision-brief.md, decision-brief.docx,
                               #   estimate.md, security-matrix.md, fabric-workspace-matrix.md,
                               #   adrs/ADR-NNN-*.md, raid.yaml (the RAID register, from Gate 1),
                               #   and a <doc>.provenance.yaml beside each client document
  outputs/raid/               # output: raid-log.md, the internal RAID log rendered from raid.yaml
  outputs/intake/             # output: ledger.yaml — every input, what it fed, absorbed or not
  outputs/changes/            # output: change requests, CR-##-<slug>.md / .docx
  outputs/diagrams/           # output: every diagram the Cartographer produces, plus master-map.md —
                               #   the living index of all of them
  outputs/status/             # output: the Project Manager's weekly close-outs, status-YYYY-MM-DD.md
                               #   plus log.md, a running rollup (internal)
  outputs/plan/               # output: roadmap.yaml (source of truth for every client-facing date),
                               #   roadmap-baseline.png, project-plan.md / .docx
  outputs/time/               # output: weekly time recaps (internal) + evidence logs
  outputs/updates/            # output: client progress updates, progress-update-NN-YYYY-MM-DD.md /
                               #   .docx, the status roadmap image for each, and log.md
  library/                    # the engagement's knowledge library: an Open Knowledge Format (OKF) v0.3
                               #   bundle kept current by the librarian (see templates/library-types.md)
  archive/                    # superseded material kept for documentation/audit only — an old SOW, a
                               #   replaced draft. Never read at any gate; the workspace-maintenance
                               #   skill proposes what moves here, never moves anything unconfirmed.
```

The Lead checks `notes/` and `reference/` at the start of an engagement and ingests whatever's there automatically — no need to paste notes into the conversation unless `notes/` is empty. `reference/` content is treated as a hard constraint the whole way through: it's folded into discovery findings, checked against every architecture option at Gate 2, and any conflict is called out explicitly in the decision brief. Everything the Lead and the Cartographer produce is written to `outputs/` as well as shown in the conversation, so the project folder stays the system of record. When something in `notes/` or `reference/` becomes superseded (a scope change, a corrected assumption), the Lead moves it into `archive/` rather than deleting it or leaving it live, and pairs the move with an ADR when it reflects a real decision.

## What it does

- Starts every engagement by pinning down the problem being solved, in one to two plain-business-language sentences, before any requirements table gets filled in
- Ingests raw, unformatted post-session notes — automatically from a project's `notes/` folder, or pasted directly — and structures them into findings
- Runs an internal Skeptic/Practical Planner check before presenting any gate: the Skeptic surfaces what isn't known well enough, the Practical Planner decides which gaps actually matter enough to chase versus which get a named, tracked assumption — the Lead weighs both and makes the call
- Asks clarifying questions for gaps rather than assuming answers
- Presents multiple architecture options with trade-offs — never a single answer
- Diagrams every architectural output document — Conceptual, Logical, Physical, and domain-specific views (Microsoft Fabric workspaces, bronze/silver/gold orchestration, security structure) — at whatever level of detail the audience needs, via the Cartographer
- Keeps a master map: a living index of every diagram produced, updated every time a new one is drawn
- Produces a six-section client-facing decision brief, as both Markdown and Word (`.docx`)
- Budgets hours by role, sequences work against deadlines, and closes out each week with a status report — via the Project Manager
- Keeps a living knowledge library per engagement in the Open Knowledge Format (OKF v0.3) — outcomes, plan, decisions, deviations, risks, systems, definitions and lessons, each sourced and dated — maintained unattended by the Librarian after every gate, plan baseline, progress update and close-out, and queryable by people and the other agents with trust and freshness on every answer
- Recaps your week for timesheets: reads Cowork chat history, documents created, session transcripts and git commits, and gives, for each day, total estimated hours and a one-line note of the work done toward the plan's outcomes — ready to paste into a time-entry app
- Builds a client-facing project plan with a visual roadmap, locks it as the baseline on client approval, and issues weekly/biweekly progress updates that show where the project is on that roadmap — with every deviation from the baseline called out in a register and drawn on the roadmap. Both documents are instantiated in the Smart Data Word template and written to a hard customer-outcome standard: outcomes — what the business can now do — first, technical detail only to explain why an outcome is or isn't available
- Keeps one RAID register (`outputs/raid.yaml`) from Gate 1: every risk, assumption, issue and dependency has a permanent ID, the brief's, plan's and progress updates' RAID tables are generated from it, and `--check` fails on an open risk with no owner, a late dependency with no deviation, or an invalidated assumption with no change request
- Raises client change requests (`CR-##`) from deviations, invalidated assumptions or client asks: decision first, what is *not* affected, options including "don't approve", effort as a range; approval recorded only on the user's word, then a logged re-baseline
- Registers every input with an `IN-###` ID as it lands in `inbox/`, proposes where each item it contains belongs, writes and moves nothing until you confirm, keeps originals in a permanent `sources/` store, and computes whether each input is fully absorbed — plus a one-time relevance sweep for a cluttered engagement
- Records how every client document was prepared — which agent drafted each section, from what, which sections a person edited and which they said they reviewed — and adds a plain "How this document was prepared" appendix only when the engagement opts in
- Produces a security matrix and, for Microsoft Fabric engagements, a workspace matrix, alongside the Cartographer's corresponding diagrams
- Keeps the project folder tidy as the engagement matures — the workspace-maintenance skill proposes archiving stale notes and superseded drafts, never deleting, never without confirmation
- Stops at three hard gates and refuses to proceed without user confirmation
- Hands off to implementation subagents only after client approval — never builds anything itself

## Agents

| Agent | Role |
|-------|------|
| `architecture-lead` | Orchestrates the engagement, runs the three gates, dispatches to the other agents, and is the sole gatekeeper — nothing advances without its blessing. |
| `skeptic` | Says what isn't known well enough yet — missing NFRs, unquantified constraints, untested assumptions. Never proposes solutions or says "good enough." |
| `practical-planner` | Counterweight to the Skeptic. Decides, gap by gap, whether resolving it would change the decision; if not, states the assumption that replaces it instead of letting the gap block progress. |
| `cartographer` | Draws Conceptual, Logical, and Physical Architecture views plus domain-specific views for every architectural output document, at the right level of detail, and owns the master map. |
| `librarian` | Maintains the engagement's OKF v0.3 knowledge library (`library/`) from the roadmap, engagement documents and git history, without a human in the loop; answers questions from it with provenance, trust tier and freshness. Uses the official OKF `okf-generate` / `okf-consume` skills. |
| `project-manager` | Budgets hours by role (as ranges with stated confidence, never false precision), sequences work against deadlines, and produces weekly close-out status reports. Builds the baselined project plan and roadmap, and the client progress updates that report against it. Also runs `workspace-maintenance` at each close-out. |

Only `architecture-lead` talks to the user directly by default. `skeptic`, `practical-planner`, and `cartographer` are dispatched internally via the `Task` tool and report back to the Lead, who synthesizes and decides. `project-manager` is the exception — it's also directly invocable by the user for anything project-management shaped, independent of the gate cycle.

## Three Gates

| Gate | Trigger | What the agent does |
|------|---------|---------------------|
| Gate 1 | Discovery notes ingested | States the problem first, structures findings, runs the Skeptic/Practical Planner check, asks clarifying questions, waits for the problem statement *and* scope to be confirmed |
| Gate 2 | Options reviewed | Presents 2–4 options, dispatches the Cartographer for at least the finalist's Conceptual and Logical views, dispatches the Project Manager for a rough-order estimate and sequencing check, runs the Skeptic/Practical Planner check against the option being locked in, waits for chosen-option confirmation |
| Gate 3 | Brief delivered | Dispatches the Cartographer for the full diagram set, dispatches the Project Manager for the full budget estimate, produces the security matrix (and Fabric workspace matrix, if applicable), packages the decision brief (Markdown + Word) with diagrams stitched in, refuses execution-ready status until client approval confirmed |

Before presenting any of the three gates, the Lead dispatches to the Skeptic, then the Practical Planner, and resolves each gap itself into: blocking (a real open question for the user), a tracked assumption, or an explicit override of one agent's position — stated with reasoning, never silently dropped.

## Files

```
.claude-plugin/
  plugin.json                              # Plugin manifest
.mcp.json                                  # Excalidraw MCP server (hosted API — see Requirements)
agents/
  architecture-lead.md                     # Orchestrator, gatekeeper, dispatch + document production rules
  skeptic.md                               # Gap-finding agent
  practical-planner.md                     # Counterweight agent — assumptions over infinite discovery
  cartographer.md                          # Diagramming agent — views, detail level, master map
  project-manager.md                       # Budgeting, sequencing, weekly close-out agent
  librarian.md                             # OKF knowledge library: store, update, retrieve
skills/
  requirements-gathering/SKILL.md          # Discovery checklist + findings format, problem statement first
  architecture-decision-record/SKILL.md    # ADR format for internal design choices
  decision-brief/SKILL.md                  # Six-section client brief authoring guide, diagrams + Word output
  security-matrix/SKILL.md                 # Asset/threat/control mapping behind a Security diagram
  fabric-workspace-matrix/SKILL.md         # Workspace/capacity/RBAC detail behind a Fabric diagram
  workspace-maintenance/SKILL.md           # Non-destructive archiving of stale notes and drafts
  project-plan/SKILL.md                    # Client project plan + roadmap, baseline lock, re-baseline
  smartdata-document/SKILL.md              # Reads the Smart Data Word template and builds client docs in it
  time-recap/SKILL.md                      # Weekly time recap: day-by-day activities vs. outcomes, est. hours
  library-sync/SKILL.md                    # Bring the engagement library up to date; validate; log
  okf-generate/, okf-consume/              # Official OKF v0.3 skills (Apache-2.0, see third_party/okf/)
  progress-update/SKILL.md                 # Client progress update against the baseline, deviations
  raid-log/SKILL.md                        # RAID register: risks, assumptions, issues, dependencies; checks, tables
  change-request/SKILL.md                  # Client change request (CR-##) and the decision/re-baseline that follows
  intake/SKILL.md                          # Inbox → IN-### register → confirmed triage → sources/ store → absorbed
scripts/
  render_roadmap.py                        # Renders plan / status / compact-strip / CR roadmaps, milestone, RAID and CR
                                           #   tables from roadmap.yaml; --check flags undocumented slips, CR and RAID problems
  inspect_template.py                      # Reads a Word template: styles, components, cover, header/footer
  build_docx.py                            # Builds a .docx from blueprint Markdown by cloning template components;
                                           #   fills cover/footer fields (--set, cover_map), refuses unfilled placeholders
  gather_activity.py                       # Week's evidence (commits, files, transcripts, chats) → sessions, hours
  okf_sync.py                              # roadmap.yaml, raid.yaml, intake ledger → OKF concepts; index, log, check
  raid.py                                  # RAID register: check, generated tables, internal log, next ID
  intake.py                                # Intake: register, route, confirm, store, check absorbed, resolve, inventory
  disclosure.py                            # Provenance sidecars: stamp, observe edits, record reviews, appendix
templates/
  discovery-findings.md                    # Blank findings template
  adr-template.md                          # Blank ADR template
  decision-brief-template.md               # Blank decision brief template
  master-map-template.md                   # Blank master map template
  budget-estimate-template.md              # Blank hours-by-role budget template
  weekly-status-template.md                # Blank weekly close-out template
  security-matrix-template.md              # Blank security matrix template
  fabric-workspace-matrix-template.md      # Blank Fabric workspace matrix template
  project-plan-blueprint.md                # Outline for the client project plan
  progress-update-blueprint.md             # Outline for the client progress update
  writing-for-the-customer.md              # Hard standard: outcome-first client writing
  library-types.md                         # Engagement library content model on top of OKF: layout, types, keys
  time-recap-template.md                   # Weekly time recap: per day, total hours + one note
  roadmap-template.yaml                    # roadmap.yaml schema with a worked example (incl. change_requests)
  raid-template.yaml                       # outputs/raid.yaml schema and rules
  change-request-blueprint.md              # Outline for a client change request
  intake-ledger-template.yaml              # outputs/intake/ledger.yaml schema
  provenance-template.yaml                 # <doc>.provenance.yaml schema (AI usage disclosure)
  smartdata/                               # Smart Data Word template, its profile and inspection report
examples/
  riverbend-supply/                        # Fictional worked example: full plan, progress update #3, CR-01,
                                           #   roadmap.yaml, raid.yaml, intake ledger, provenance sidecar, library
docs/
  transparency-and-intake-plan.md          # Design record for RAID, change requests, intake and disclosure
tests/
  scenario-acme-retail.md                  # Fictional engagement test: gate stop verification
```

## User workflow

0. Drop any standing compliance/policy/reference docs into the project's `reference/` folder once, up front — they'll apply for the life of the engagement.
1. After a client session, drop raw notes into the project's `notes/` folder (no reformatting needed) — or paste them directly if you'd rather.
2. The Lead reads `notes/` and `reference/`, states the problem being solved first, structures the rest of the notes (folding `reference/` in as hard constraints), runs the Skeptic/Practical Planner check, writes `outputs/discovery-findings.md`, and asks clarifying questions. Confirm the problem statement and scope at Gate 1.
3. Ask the Lead for architecture options. Review and discuss. The Cartographer diagrams the finalist(s). Confirm your choice at Gate 2. Log key choices with `/architecture-decision-record` as you go — these are written to `outputs/adrs/`, with a Cartographer diagram for structural ones.
4. Ask the Lead to produce the decision brief. The Cartographer builds the full diagram set, the Project Manager builds the budget estimate, the security matrix (and Fabric workspace matrix, if applicable) are produced; the brief is written to `outputs/decision-brief.md` and `outputs/decision-brief.docx`, and shown in chat. Review it. Gate 3: take it to the client.
5. When the client approves, tell the Lead. The engagement is now execution-ready.
6. Ask the Project Manager to "build the project plan." It turns the brief's phasing and the estimate into `outputs/plan/roadmap.yaml`, a roadmap visual, and a plan in the Smart Data template. When the client approves the plan, tell the Project Manager — it locks the plan as Baseline v1.0.
7. Any time during the engagement — not gated — ask the Project Manager to "close out the week." It writes `outputs/status/status-YYYY-MM-DD.md`, updates the rollup log, and runs a workspace-maintenance pass to keep `notes/`, `outputs/`, and `outputs/diagrams/` from accumulating stale material.
8. On the plan's reporting cadence, ask for a "progress update." The Project Manager updates forecasts and actuals, logs every departure from the baseline as a `DEV-###` deviation, reconciles the RAID register, renders the "where we are" roadmap, and produces the client-facing update in the Smart Data template. If a deviation can't be absorbed, or the client asks for something new, it raises a change request (`/change-request`); once you tell it the client approved, the plan is re-baselined and the change is logged.
9. Whenever new material arrives, drop it in `inbox/` and say "process the inbox" (`/intake`). Confirm the proposed destinations in one pass; originals move to `sources/`.
10. When a client document is handed to you, it comes with a section checklist. Tell the agent in plain words what you reviewed; it records exactly that. Set `disclosure: client` in `roadmap.yaml` if the client should see how documents were prepared.

## Skills

| Skill | Invoke with |
|-------|-------------|
| Requirements Gathering | `/requirements-gathering` |
| Architecture Decision Record | `/architecture-decision-record` |
| Decision Brief | `/decision-brief` |
| Security Matrix | `/security-matrix` |
| Fabric Workspace Matrix | `/fabric-workspace-matrix` |
| Workspace Maintenance | `/workspace-maintenance` |
| Project Plan | `/project-plan` |
| Progress Update | `/progress-update` |
| Smart Data Document | `/smartdata-document` |
| Time Recap | `/time-recap` |
| Library Sync | `/library-sync` |
| RAID Log | `/raid-log` |
| Change Request | `/change-request` |
| Intake | `/intake` |

The Cartographer, Skeptic, Practical Planner, and Project Manager don't have slash-invoked skills of their own (except workspace-maintenance, which the Project Manager also runs automatically) — they're full agents dispatched internally by the Lead, not something you call directly. `project-manager` is the one agent you can also address directly, outside the `Task` dispatch pattern, for close-outs and ad hoc estimates.

## Decision Brief structure

1. Problem Statement — plain business language, no jargon, a direct expansion of the Gate 1 statement
2. Recommended Architecture — plain language first, then the Cartographer's Conceptual diagram, then technical detail with Logical (and Physical / domain-specific, where warranted) diagrams
3. Alternatives Considered — honest, not dismissive
4. Risks and Open Questions — severity-rated, nothing hidden, includes any assumptions still live from Gate 1/2
5. Phasing and Sequencing — narrative, not a project plan
6. Explicit Ask — exactly what a "yes" starts

## Requirements

### Excalidraw (diagramming)

The Cartographer draws through the hosted Excalidraw API's MCP server, declared in this plugin's `.mcp.json`:

```json
{
  "mcpServers": {
    "excalidraw": {
      "type": "http",
      "url": "https://api.excalidraw.com/api/v1/mcp",
      "headers": {
        "Authorization": "Bearer ${EXCALIDRAW_API_KEY}"
      }
    }
  }
}
```

Get a personal API key from Excalidraw and set it as an environment variable — **never commit the real key**; `.mcp.json` only ever holds the `${EXCALIDRAW_API_KEY}` placeholder, which Claude Code expands from your shell environment at connect time:

```sh
export EXCALIDRAW_API_KEY="your-key-here"   # e.g. in ~/.zshrc, or your shell's env config
```

This hosted server supports importing icon libraries, including Azure service icons — the Cartographer uses them for Physical, Fabric workspace, and other diagrams depicting real Azure/Fabric services, once the product choice is actually settled (never for a component that's still undecided).

If the connector's actual tool names ever drift from what `cartographer.md` expects (`mcp__excalidraw__read_me`, `mcp__excalidraw__create_view`), the Cartographer is instructed to use whatever `mcp__excalidraw__*` tools are actually available and flag the mismatch — update the agent's `tools:` frontmatter to match once you see the real names.

### Word authoring

The Lead needs Word-document authoring tooling available to produce `decision-brief.docx`. The Project Manager needs the same tooling, plus the Smart Data template in `templates/smartdata/`, to produce the plan and progress update `.docx` files.

### Knowledge library (OKF)

The Librarian writes Open Knowledge Format v0.3 — markdown files with YAML frontmatter ([spec](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md)). The official `okf-generate` and `okf-consume` skills are bundled under `skills/` (pinned upstream commit and Apache-2.0 license in `third_party/okf/`); their `validate.py` and `scan.py` need Python 3.9+ and PyYAML. `scripts/okf_sync.py` keeps the plan-derived concepts in step with `roadmap.yaml`. For an unattended cadence beyond the automatic syncs, set up a weekly scheduled task: "Sync the <engagement> library."

### Roadmap rendering

`scripts/render_roadmap.py` needs Python 3 with `matplotlib` and `pyyaml`; `inspect_template.py` and `build_docx.py` also need `python-docx` (`pip install matplotlib pyyaml python-docx`).

### Microsoft Fabric specialist skills

If this environment also has the `fabric-skills:*` plugin skills installed, `architecture-lead` and `project-manager` can consult a narrow, read-only subset of them (`fabric-skills:search-consumption-cli`, `fabric-skills:e2e-fabric-cost-estimation`, `fabric-skills:fabriciq`/`fabriciq-ontology-cli`) for tenant discovery and cost estimation — see "Microsoft Fabric Specialist Skills (Reference Only)" in `architecture-lead.md`. They never invoke a Fabric skill capable of creating, modifying, or deploying anything; that stays off-limits the same way all implementation work does.

### Graceful degradation

All of the above degrade gracefully — the Cartographer, the Lead's Word authoring, and the Fabric skill consultations all flag the gap explicitly when their tooling isn't available. None of them fail silently or skip a deliverable without saying so.
