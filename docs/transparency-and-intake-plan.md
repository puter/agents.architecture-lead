# Transparency capabilities plan and template mechanics

3 December 2026 · Planning record for the architecture-lead plugin (written against v0.8.0, commit `e0d3e7d`). **Built in v0.10.0** (both planned releases, v0.9.0 and v0.10.0, shipped together); see "Implementation notes" at the end for where each piece landed and what differs from the plan.

## Summary

Build the three capabilities as **one data spine plus two documents**: a RAID register in its own file, `outputs/raid.yaml` (v0.9.0), a change-request skill that reads and writes it (v0.9.0), then an AI usage disclosure kept internally and shown to a client only on request (v0.10.0), together with intake and the relevance sweep. Almost everything hooks into machinery that already exists: `DEV-###`/`CR-##` IDs, `render_roadmap.py --check`, the librarian's `Risk`/`Assumption`/`Dependency`/`Change Request` concept types, and `build_docx.py`. No new agents are needed.

One gap found while reading: `skills/smartdata-document/SKILL.md` tells the builder to use `--set`, `cover_map` and `--skip-example-banner`, but `scripts/build_docx.py` implements none of them. Worth fixing in the same release (details in Part 2).

## Part 1: Plan

### What exists today

The pieces are scattered rather than missing. IDs `A-##`, `DEP-##`, `R-##` and `CR-##` are defined in `templates/project-plan-blueprint.md` but only assigned at plan time (`skills/project-plan/SKILL.md` step 1b). Risks and assumptions live as prose tables in plan sections 8 and 9 and update section 7. Practical Planner assumptions land in `outputs/discovery-findings.md` with no ID. Blockers live only in weekly close-outs. The librarian rebuilds `Risk`/`Assumption`/`Dependency` concepts by reading documents, not from structured data. `CR-##` is referenced by `progress-update` and `project-plan` re-baselining, and `smartdata-document` lists "a change request" as a client document, but no blueprint or skill produces one.

### 1. RAID log

**Design.** One machine-readable register, `outputs/raid.yaml`, created at Gate 1, not inside `roadmap.yaml`. Assumptions exist from Gate 1, but the roadmap only exists after Gate 3. Four lists, all with permanent IDs:

- `assumptions` (`A-##`): statement, if-false impact, outcome affected, source (practical-planner, gate N), revisit trigger, state (open / holding / invalidated).
- `risks` (`R-##`): statement, outcomes at risk, likelihood, impact, mitigation, owner, state; `became: DEV-###` or `I-##` when it happens (the Riverbend R-01 → DEV-001 pattern, made explicit).
- `issues` (`I-##`, new): a risk or blocker that is happening now; owner, unblock condition, need-by date, linked DEV.
- `dependencies` (`DEP-##`): who provides what, need-by, actual, state; a late one must link a DEV.

**Feeds.**

1. `agents/practical-planner.md`: each non-blocking verdict also states *if false* and a *revisit trigger* (it stays Read-only).
2. `agents/architecture-lead.md`, Gatekeeping step 3: every tracked assumption and blocking gap gets an ID and is written to `raid.yaml`; the brief's section 4 table is generated from it.
3. `agents/project-manager.md` weekly close-out and `templates/weekly-status-template.md`: blockers become or update `I-##`; risk changes are written to the register first, then reported.
4. `skills/progress-update/SKILL.md`: step 2 also reconciles the register; section 7 and the client asks in section 5 are generated from it.
5. `skills/project-plan/SKILL.md`: step 1b reads existing IDs instead of minting new ones; plan sections 8 and 9 are generated.

**Enforcement.** Extend `scripts/render_roadmap.py --check` (or a small `scripts/raid.py check`) to fail when: an open risk has no owner or mitigation; a dependency is past need-by with no DEV; an invalidated assumption has no DEV or CR; an issue has no unblock condition. Add `--raid-table` beside `--milestone-table`.

**Library.** Teach `scripts/okf_sync.py` a `raid` subcommand so `Risk`, `Assumption`, `Issue`, `Dependency` concepts are managed deterministically like `Deviation` is today. Add `Issue` to `templates/library-types.md` and update the `library-sync` document table.

**New skill.** `skills/raid-log/SKILL.md` (run by project-manager; triggers "RAID", "risk register", "log a risk"), rendering an internal `outputs/raid/raid-log.md`. The client sees RAID through the plan and updates, not as a separate document (that's the later executive one-pager).

### 2. Change request

**New files.** `templates/change-request-blueprint.md` and `skills/change-request/SKILL.md` (project-manager). Blueprint sections, written to `writing-for-the-customer.md`:

1. The decision we need, in one sentence, and by when.
2. What changes for you: outcomes that arrive later, smaller or differently, and what is **not** affected.
3. Why: cause, linked `DEV`/`R`/`I` IDs.
4. Options, always including "don't approve" and its consequence.
5. Impact: scope; hours as a range with confidence by role (delta against `outputs/estimate.md`); schedule as baseline → proposed milestone dates, generated; cost.
6. Sign-off table: name, role, decision (approve / reject / defer), date.

**Data.** A `change_requests:` block in `roadmap.yaml` (id, raised, from_deviations, status draft/submitted/approved/rejected/withdrawn, proposed dates per milestone, decided_on, decided_by). Optional renderer work: `render_roadmap.py --cr CR-01` draws baseline vs proposed.

**Hooks.** progress-update invokes it when a deviation's response is `cr_raised`. `--check` fails if a `rebaselines` entry names a CR that isn't `approved`. Approval is recorded only when the user says the client approved, same rule as the baseline. The library gets the `Change Request` concept without hours (the librarian never stores hours). Output is a `.docx` via `smartdata-document`, using the warning callout for the impact summary.

### 3. AI usage disclosure

**Design.** A provenance sidecar per client document, `outputs/<doc>.provenance.yaml`, written as the work happens:

- Per section: drafted by (architecture-lead, project-manager, cartographer for diagrams), inputs (`project://` files), library concepts used with **trust tier, status and freshness** (okf-consume already reports these).
- `reviews`: who, when, what kind. Written only when the user says so, never inferred, the same rule as OKF `verified`. A review of a library-sourced fact can also be recorded as a `human:<id>` verification on that concept, so disclosure and library trust reinforce each other.

**Rendering.** A small `scripts/disclosure.py` turns the sidecar into an appendix ("How this document was prepared": section, drafted by, reviewed by, sources and their trust) plus one `doc_control` line. No `build_docx.py` change is needed; it's ordinary Markdown with an info callout.

**Hooks.** `smartdata-document` Step 2 appends the disclosure only when the engagement opts in (for example `disclosure: client` in `roadmap.yaml`); otherwise the sidecar stays in `outputs/`. `decision-brief`, `project-plan`, `progress-update` and `change-request` start a sidecar when drafting. The librarian returns used concepts in a structured list. Add standard client wording to `writing-for-the-customer.md` (for example, "agent-maintained, not independently verified").

### Release sequence

| Release | Scope | Main files |
| --- | --- | --- |
| v0.9.0 | RAID register, checks, library sync; change-request skill and blueprint; fix the builder/skill drift | `templates/raid-template.yaml` (schema for `outputs/raid.yaml`), `skills/raid-log/`, `skills/change-request/`, `templates/change-request-blueprint.md`, `scripts/render_roadmap.py`, `scripts/okf_sync.py`, `scripts/build_docx.py`, agent and skill edits above |
| v0.10.0 | Provenance release: AI usage disclosure, intake (inbox, ledger, triage), relevance sweep | `scripts/disclosure.py`, provenance schema, `skills/intake/`, `scripts/intake.py`, `workspace-maintenance`, `requirements-gathering`, `smartdata-document`, `writing-for-the-customer.md`, librarian output format, `templates/library-types.md` |
| Each | Extend the Riverbend example and `tests/scenario-acme-retail.md` | `examples/riverbend-supply/` (a CR-01, raid.yaml, an intake ledger) |

Nothing ships ahead of the spec, so each release can be judged as a whole.

### Decisions (all settled 3 Dec 2026)

- **RAID home:** its own file, `outputs/raid.yaml`, started at Gate 1.
- **Disclosure audience:** internal only unless a client asks; a per-engagement opt-in turns the appendix on.
- **Review gate:** warn, don't block. Unreviewed sections are listed at handover, and any send-without-review is recorded.
- **Review workflow:** review at handover. The agent gives a section checklist with the `.docx`; you reply in plain words and it records what you said. Your own file edits are recorded as "edited", never "approved". The weekly close-out lists anything still unreviewed as a safety net.
  - Defaults, not yet confirmed: per-section review for the plan, brief and change requests, whole-document for progress updates; one "reviewed" level plus an observed "edited", with approval left to client sign-off.
- **CR threshold:** judgment only for now. project-manager proposes a CR when it thinks one is needed, with no threshold rule in `--check`. A tolerance rule can be added later.

## Part 1b: Intake and garbage collection

Every input gets an ID when it lands, every derived fact cites that ID, and "fully absorbed" becomes a check rather than a judgment. That turns cleanup into a routine, and a one-time sweep untangles a folder that's already cluttered, like Fives.

### What exists today

- `skills/workspace-maintenance/SKILL.md` proposes moving stale files to `archive/`, never deletes, and moves nothing without your confirmation. But its main signal ("notes fully subsumed by discovery findings") is judged by reading, with nothing recorded to prove it.
- `requirements-gathering` reads everything in `notes/` once, at Gate 1. Inputs that arrive later have no defined path.
- The librarian already cites sources (`project://` paths, per-claim footnotes). But when a file moves to `archive/`, those links break.

### Flow

1. **Land.** You drop anything (notes, emails, SOWs, client policies, spreadsheets) into `inbox/`.
2. **Register.** Each file gets an `IN-###` ID, a checksum (catches duplicates), its received date and its original name, recorded in `outputs/intake/ledger.yaml`.
3. **Triage.** The file is classified, the items it contains are extracted, and each is routed to where it belongs:
    - requirements and constraints go to discovery findings, or to architecture-lead as a proposed change after Gate 1;
    - risks, assumptions, issues and dependencies go to `raid.yaml`;
    - decisions become ADR candidates;
    - client actions and readiness items go to checklists;
    - business terms and system facts go to the library;
    - standing policies go to `reference/`.
4. **Cite.** Every routed item carries `source: IN-007` (plus a section or page where useful). In Markdown outputs this is a short tag; in the library it's a `sources` entry.
5. **Close.** An input is *absorbed* when every item extracted from it has a destination that still cites it, and no open question depends on it. `scripts/intake.py check` computes this from the ledger.
6. **Store.** Once triaged, an original moves straight to a permanent store (for example `sources/IN-007-<name>`), so its path never changes and citations never break. The ledger, not the folder, says whether it is absorbed. The working folders only ever hold untriaged inbox items, and "where did this come from?" always resolves through the ID.

### New versus extended

| Piece | New or extended | Change |
| --- | --- | --- |
| `inbox/` folder, `sources/` store and `outputs/intake/ledger.yaml` | New | Landing zone, permanent originals, and register of every input, its routes and its state |
| `skills/intake/SKILL.md` | New | Triggers: "process the inbox", new files in `inbox/`, the start of a gate, weekly close-out |
| `scripts/intake.py` | New | register (ID, hash, duplicates), check (absorbed or not), resolve (IN-### to current path) |
| `workspace-maintenance` | Extended | "Subsumed" is read from the ledger instead of judged; a new `sweep` mode (below) |
| `requirements-gathering` | Extended | Reads triaged items instead of raw `notes/`; findings lines carry IN tags |
| Librarian, `templates/library-types.md` | Extended | Sources cite IN IDs (resolved through the ledger), and each input gets an `Input` concept: what it was, what it fed, where it is now |
| project-manager close-out | Extended | Reports inbox items not yet triaged and items not yet absorbed |
| Agents | None new | Intake is run by project-manager. Routing into findings or the brief goes through architecture-lead, which keeps ownership of those documents. |

### One-time relevance sweep (for Fives)

This is a `sweep` mode of `workspace-maintenance` for an engagement that's already far along. It inventories every file outside `archive/` and gives each one a verdict, with the evidence behind it:

- **Live:** it's a current output or reference document, or a current output cites it.
- **Superseded:** a newer version exists (by name, date or version marker, or an identical checksum), an ADR or the master map says so, or it was a Gate 2 option that got dropped.
- **Absorbed:** its content shows up in current outputs. The sweep quotes where, so you can check it.
- **Unclear:** no evidence either way. These come back to you as questions, never as moves.

It writes `outputs/workspace-sweep-<date>.md` (file, verdict, evidence, proposed action) and moves nothing until you confirm, as today. It also backfills `IN-###` IDs for everything it keeps or archives, so the Fives library and outputs get provenance after the fact.

### Intake decisions (settled 3 Dec 2026)

- **Where originals go:** straight into a permanent sources store at triage, not left in `notes/` until absorbed. Absorption state lives in the ledger.
- **Triage autonomy:** propose and confirm. Triage proposes a destination for each item and you confirm in one pass before anything is written.
- **Sequencing:** nothing ships ahead of the spec. The relevance sweep, intake, the ledger and provenance tags ship together in v0.10.0 with the AI usage disclosure (the sweep backfills IN IDs, so it needs the ledger; intake routes into `raid.yaml`, so it follows v0.9.0).

## Later phases

Each of these reuses the RAID register or the provenance sidecar, which is why they come after.

| Idea | Builds on | Likely shape |
| --- | --- | --- |
| Executive one-pager | progress-update, raid.yaml | A one-page blueprint: status strip, top 3 risks, open asks |
| Gate sign-off record | architecture-lead gates, provenance reviews | `outputs/gates/gate-N.yaml` with who confirmed what and when; a library `Decision` per gate |
| Client dependency tracker | `DEP-##` and `I-##` in raid.yaml | A filtered client-facing view of what we need from them, with need-by dates |
| RACI | plan section 7, Stakeholder concepts | A generated table from stakeholders x outcomes/milestones |
| Burn vs estimate chart | estimate.md, time-recap actuals | A render_roadmap-style PNG for close-outs (internal; library still holds no hours) |
| Traceability IDs | O/P/M/DEV/CR/R/A/I IDs | Requirement IDs from discovery (`FR-##`, `NFR-##`) linked through ADRs to outcomes and milestones |

## Part 2: How templates become documents

The plugin separates **what a document says** from **how it looks**. Content comes from a blueprint drafted as Markdown; every visual comes from the company's own `.docx`, reused component by component rather than imitated (`skills/smartdata-document/SKILL.md`, "The split").

### The four pieces

| Piece | File | Role |
| --- | --- | --- |
| Template | `templates/smartdata/Smartdata_Word_Template_v1.1.docx` | Source of page setup, header logo, footer, styles, list numbering and table designs. Its body is a usage guide that gets thrown away. |
| Inspector | `scripts/inspect_template.py` | Reads the template and writes `template-report.md` (evidence) and a draft profile (a guess). |
| Profile | `templates/smartdata/template-profile.yaml` | The hand-corrected contract: Markdown element → template style, which components to clone, footer placeholders, roadmap palette, notes. Pinned by `template_sha256`. |
| Blueprint | `templates/project-plan-blueprint.md`, `templates/progress-update-blueprint.md` | Section structure and writing rules for each document type, written to `templates/writing-for-the-customer.md`. |

### Understanding the template (once per version)

1. The skill hashes the template and skips this step if the profile's `template_sha256` still matches.
2. `inspect_template.py` reports page size, margins and **usable text width** (6.5 in here), theme colours and fonts, every style, the styles the template's own sample body uses in order, cover content before the first page break, placeholders (`[Bracketed]`, `{{Braced}}`, `«Merge»`) and Word content controls, and header/footer text.
3. The template is rendered to page images (LibreOffice → PDF → PNG) and looked at, because the report says which styles exist but the pictures show how the template intends them used.
4. The profile is corrected by hand. For Smart Data, that pass discovered things a style list can't tell you: bullets are `Normal` paragraphs with list numbering (num_id 2), not `List Bullet`; the standard table is body table 0 with a navy header and alternating rows; callouts are title+text style pairs whose borders join into a box; the logo lives in the header. These are recorded under `prototypes:` and `notes:`.

### Instantiating a document (`scripts/build_docx.py`)

1. **Harvest.** Open the template and deep-copy the prototypes the profile names: the paragraph properties of the first bullet, numbered and checklist paragraphs (matched by `num_id`), and whole tables by index (standard table, document-control table).
2. **Clear.** Delete the entire body except the section properties, so page setup, header logo and footer survive.
3. **Rebuild from Markdown.** Front matter becomes the title block (Byline, Title, Subtitle, Rule) and an optional document-control table. `##`/`###`/`####` become Heading 1/2/3. Lists clone the harvested list properties; numbered lists get a fresh `w:num` so each restarts at 1. Tables clone the prototype's header row and alternate its body rows, with widths sized to content, repeating headers and rows that never split. `> [!NOTE]` and `> [!WARNING]` become callout boxes kept on one page. Images go in at full text width with "Figure N." captions.
4. **Finish.** Replace footer placeholders (`[Document Title]` → `footer_title`) and save.
5. **Check.** Render the result and compare every page to the rendered template, then run the customer self-check (skill Step 3).

The same profile also styles the visuals: `roadmap_style` colours and font are copied into each engagement's `roadmap.yaml`, and roadmap PNGs are rendered at `text_width_in` so they sit full-width unscaled.

### Supporting another company's template

The builder itself is company-agnostic; everything company-specific is in the profile. To add a company:

1. Put its `.docx` or `.dotx` in `templates/<company>/`.
2. Run `inspect_template.py`, render the pages, and write `templates/<company>/template-profile.yaml`: map its styles, find its bullet/number `num_id`s and table indexes, and list its footer placeholders.
3. Build with `--template` and `--profile` pointing at that folder.

What it takes in practice:

- **Hard-coded Smart Data paths.** The skill name, `project-plan`, `progress-update` and the agent prompts all name `templates/smartdata/`. A clean route is a `document_template:` key in `roadmap.yaml` (or an engagement config) that the skills resolve, with Smart Data as default.
- **The template must contain samples.** Prototypes are harvested from the template body, so a template with no sample bullet or table gives the builder nothing to clone. Lists then fall back to body text, tables to pipe-separated paragraphs.
- **Cover pages and content controls aren't filled.** The builder clears the whole body, so a separate cover page or a content-control form would be lost. The skill describes `cover_map` and `--set` for this, but `build_docx.py` doesn't implement them (its CLI takes only markdown, `--template`, `--profile`, `-o`). Smart Data doesn't need it because its cover is the title block, but most corporate templates would.
- **Draft-profile schema mismatch.** `inspect_template.py` writes keys like `bullet: List Bullet`, `table_style` and `keep_cover`, while `build_docx.py` reads `prototypes:` (`num_id`, `index`) and `footer_placeholders:`. The hand-correction step is where that gap gets closed today; making the inspector emit `prototypes` candidates would make a new company mostly automatic.
- **Single-section assumption.** Text width is taken from the last section, and only headers/footers are searched for placeholders. Templates with landscape sections or first-page variants need more care.

Those last three would make a sensible small hardening task alongside v0.9.0.

## Part 3: How project knowledge is stored

Each engagement has one knowledge library at `<project>/library/`. It's plain Markdown files with YAML frontmatter, following the **Open Knowledge Format (OKF) v0.3** standard. The **librarian** agent writes and maintains it, and every other agent reads it through the librarian (`agents/librarian.md`, `templates/library-types.md`, `README.md`).

### Format and layout

- **One concept per file.** Each file has a `type` (the only field OKF requires), a title, a one-sentence description, its sources, and who generated it and when. The body is plain prose with relative links to related concepts.
- **Fixed layout per engagement** (`templates/library-types.md`): `engagement/`, `outcomes/`, `plan/` (baseline, phases, milestones), `decisions/` (brief, ADRs, rejected options), `changes/` (DEV, CR), `risks/`, `assumptions/` (A and DEP), `architecture/` (systems and as-built data assets), `definitions/`, `reports/` and `lessons/`, plus an `index.md` per folder and a `log.md` of every change. The Riverbend example shows a full bundle: `examples/riverbend-supply/library/`.
- **Engagement extensions** use an `x-sd-` prefix: `x-sd-id` (O1, DEV-001, R-05), `x-sd-state` (in-progress, late, closed) and `x-sd-engagement`. Engagement state is kept separate from OKF `status`, which describes the knowledge itself (`draft` while its source is unapproved, `deprecated` with `superseded_by` when it's replaced).
- **What it never holds:** hours or rates, credentials, or personal details beyond a person's role.

### The standard and tooling

OKF itself is vendored: `skills/okf-generate/` (write, migrate, validate, with `scripts/validate.py`) and `skills/okf-consume/` (read and answer, with `scripts/scan.py`), pinned in `third_party/okf/`. The plugin adds `scripts/okf_sync.py`, which converts `roadmap.yaml` into plan concepts deterministically.

### How a sync works (`skills/library-sync/SKILL.md`)

1. **Roadmap → plan concepts, deterministically.** `okf_sync.py roadmap` creates and updates Outcome, Phase, Milestone, Deviation and Plan Baseline concepts. It writes only inside its own marked blocks, so text a person adds below them survives. It deprecates items that left the roadmap and regenerates indexes.
2. **Documents → knowledge.** The librarian reads documents changed since the last sync (findings, brief, ADRs, plan, updates, close-outs, matrices, `reference/`) and writes the matching concepts using a fixed mapping table.
3. **Git → as-built knowledge.** It reads commits since the last sync in each repo listed in `roadmap.yaml` `time_tracking.repos`, and writes pipeline, table, model and system concepts that cite commit permalinks.
4. **Health.** It re-checks stale concepts, deprecates rather than deletes, and repairs links.
5. **Validate.** It runs the OKF validator and fixes every error and warning before finishing.
6. **Record the sync point.** It writes `x-sd-sync` in the root `index.md` (time, roadmap timestamp, last commit per repo, documents ingested), so the next sync only looks at what's newer.

### When it acts

| Trigger | Who dispatches it | Where it's defined |
| --- | --- | --- |
| Gate 1, 2 or 3 confirmed | architecture-lead, without waiting for a reply | `agents/architecture-lead.md`, Agent Roster |
| Plan baselined or re-baselined | project-manager | `agents/project-manager.md`, `skills/project-plan/SKILL.md` |
| Progress update issued | project-manager, step 9 | `skills/progress-update/SKILL.md` |
| Weekly close-out | project-manager, as the last step | `agents/project-manager.md` |
| You ask ("sync the library", "what did we decide about…") | you | `agents/librarian.md` |
| A schedule | a weekly task **you set up yourself** | `README.md` suggests it; nothing in the plugin creates it |

These triggers are instructions in agent prompts, not hooks. If an agent skips the dispatch, nothing catches it until the next event or a manual sync. The incremental sync point means nothing is lost, only delayed.

### Provenance, trust and freshness

- **Provenance.** Every concept lists `sources`. Engagement files are cited as `project://<path>` and code as commit permalinks. Claims someone might dispute get footnotes keyed to a source. A fact without a source is left out.
- **Trust tier** (`skills/okf-consume/references/trust.md`): *unverified* unless a `verified` event is at least as recent as the last change. A `human:<id>` event makes it *human-reviewed*; any other actor makes it *machine-confirmed*. The librarian never verifies its own content. It records a human verification only when you confirm a concept and give your ID, so most of the library is honestly *unverified*.
- **Freshness.** `stale_after` comes only from a real cycle. State-bearing concepts go stale three days after the next scheduled progress update (`roadmap.yaml` `reporting.next_report`). Stale means "re-check", not "false".
- **Conflicts** are resolved in a fixed order: current beats deprecated, then higher trust tier, then fresh over stale, then most recent.

### How answers are produced

The librarian uses `okf-consume`. It runs `scan.py` to list candidate concepts with their trust, status and freshness, opens only the ones it needs, checks for conflicting concepts on the same topic, and answers citing each concept used with its trust tier, status and freshness, plus the original sources. It names gaps rather than filling them from general knowledge. Other agents use it the same way: architecture-lead before Gate 2 and the brief, project-manager before plans and updates.

### How this connects to the plan

The RAID register adds deterministic Risk, Assumption, Issue and Dependency concepts, the way roadmap items work today. Intake replaces fragile `project://` paths with `IN-###` IDs resolved through the ledger, so sources survive file moves. The disclosure reuses the trust tier per fact. Your reviews can also be recorded as `human:` verifications, which is the first route by which concepts become *human-reviewed*.

## Implementation notes (v0.10.0)

| Plan item | Where it landed |
| --- | --- |
| RAID register | `templates/raid-template.yaml`, `scripts/raid.py` (check, tables, render, next), `skills/raid-log/`. `render_roadmap.py --check` runs the register check (it finds `raid.yaml` beside or one folder above the roadmap) and `--raid-table` prints its tables. `okf_sync.py raid` manages Risk, Assumption, Issue and Dependency concepts, reusing a hand-written concept with the same `x-sd-id`. |
| Blocking gaps | Recorded as issues with `kind: question` rather than a fifth list, so the brief's section 4 and the Gate 1 open questions come from the same register. |
| Client asks | An optional `ask:` block on issues and dependencies feeds progress-update section 5. |
| Change request | `templates/change-request-blueprint.md`, `skills/change-request/`, `change_requests:` in `roadmap.yaml`. `--check` requires `cr:` on `cr_raised` deviations and an approved CR behind every re-baseline. `--cr-table` and `--mode cr` draw baseline vs proposed. |
| Builder drift | `build_docx.py` implements `--set`, `cover_map` and `keep_cover`, and exits 3 on unfilled known placeholders. `--skip-example-banner` is now a guard: the builder refuses a document carrying a WORKED EXAMPLE banner unless it's passed. `inspect_template.py` drafts `prototypes` and `footer_placeholders` in the builder's schema; picture width uses the narrowest section; `document_template:` in `roadmap.yaml` selects another company's template. |
| AI usage disclosure | `templates/provenance-template.yaml`, `scripts/disclosure.py` (init, stamp, observe, review, status, send, appendix, outstanding). Opt-in with `disclosure: client`. |
| Intake | `templates/intake-ledger-template.yaml`, `scripts/intake.py` (register, route, confirm, store, check, resolve, inventory), `skills/intake/`. `okf_sync.py intake` manages `Input` concepts. The Word builder skips HTML comments, so client Markdown can carry `<!-- source: IN-007 -->` tags. |
| Relevance sweep | Sweep mode in `skills/workspace-maintenance/`, using `intake.py inventory` and in-place registration. |
| Examples | Riverbend: `raid.yaml`, `raid/raid-log.md`, CR-01 (`.md`, `.docx`, `cr-01-roadmap.png`), `intake/ledger.yaml` with `sources/` and one untriaged `inbox/` file, a provenance sidecar and rendered disclosure for Progress Update #3, and library concepts for all of it. |

Review defaults still not confirmed: per-section review for the plan, brief and change requests, whole-document for progress updates; one "reviewed" level plus an observed "edited".
