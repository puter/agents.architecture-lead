# RAID log — riverbend-margin

*Internal. Generated from `outputs/raid.yaml` on 15 Jan 2027 by `scripts/raid.py render`; edit the YAML, not this file. Last register change: 15 Jan 2027.*

Open: 4 risks · 2 assumptions · 1 issue · 2 dependencies pending.

## Issues

| ID | Issue | Kind | Severity | Owner | Unblocks when | Need by | Links | State |
|----|-------|------|----------|-------|---------------|---------|-------|-------|
| I-01 | No rule yet for which branch a drop-shipped order belongs to | question | Medium | Mark Ellison | Riverbend chooses: the branch that took the order, or the branch nearest the customer | 22 Jan 2027 | R-05 | open |

## Risks

| ID | Risk | Outcomes | L | I | Mitigation | Owner | State |
|----|------|----------|---|---|------------|-------|-------|
| R-02 | Historical cost data has errors that make some months hard to reconcile | O2 | M | M | Start reconciling the oldest months first, so problems surface early | Data architect | open |
| R-03 | Controller's availability is squeezed by month-end close | O2 | H | M | Ask Luis now whether he can review in the week of 1 March (Decision 2) | Jordan Ames | open |
| R-04 | Branch managers don't build the dashboard into their routine | O3 | M | H | Pilot managers co-design it; Mark sponsors adoption; usage tracked after go-live | Mark Ellison | open |
| R-05 | Some sales can't be credited to a branch | O3 | M | M | Decision 1: Riverbend chooses the drop-ship attribution rule | Mark Ellison | open |
| R-01 | SAP access takes longer than expected to approve over the holidays | O1, O2 | M | H | Access request submitted 2 Dec, before the holiday freeze; weekly check-in with Priya | Jordan Ames | happened → DEV-001 |

## Assumptions

| ID | Assumption | If false | Outcomes | Revisit if | Source | State |
|----|------------|----------|----------|------------|--------|-------|
| A-01 | SAP is the only source of sales and cost — online orders already flow into SAP | Each extra source adds about 1–2 weeks to O1 | O1 | Any order channel found that does not post to SAP | practical-planner, gate 1; IN-001 | holding |
| A-02 | Margin is calculated from SAP standard cost, as Finance confirmed in discovery | A different basis (for example actual landed cost) is a scope change | O2 | Finance asks for landed or actual cost in reconciliation reviews | practical-planner, gate 1; IN-001 | open |
| A-04 | 14 branches; no new branches open during the project | Each new branch adds about 2 days | O1, O3 | An acquisition or branch opening is announced | plan; IN-001 | open |
| A-03 | Overnight refresh is enough; no one needs figures during the day | Intraday figures are a different design and a change request | O3, O5 | Anyone asks for figures during the trading day | practical-planner, gate 2 | invalidated → CR-01 |

## Dependencies

| ID | Who provides what | Unlocks | Need by | Actual | State |
|----|-------------------|---------|---------|--------|-------|
| DEP-01 | Riverbend IT: Project accounts | P1 | 4 Dec 2026 | 3 Dec 2026 | met |
| DEP-02 | Riverbend IT: Read-only SAP access | O1, M2, M3 | 28 Dec 2026 | 6 Jan 2027 | met → DEV-001 |
| DEP-03 | Luis Ortega, Controller: Reconciliation reviews and sign-off | M3 | 15 Feb 2027 | — | pending |
| DEP-04 | Mark Ellison: Three pilot branch managers | M4 | 1 Mar 2027 | 14 Jan 2027 | met |
| DEP-05 | Riverbend IT: Two IT staff for handover | O6, M5 | 22 Mar 2027 | — | pending |

## Risk history

- 2027-01-12 — R-05 raised (Medium): drop-ships, about 6% of sales
- 2027-01-08 — R-03 rating (Low → High): M3 now falls in February close week
- 2027-01-08 — R-01 happened: now tracked as DEV-001; risk closed
- 2026-12-01 — R-04 raised (M/H)
- 2026-12-01 — R-03 raised (L/M)
- 2026-12-01 — R-02 raised (M/M)
- 2026-12-01 — R-01 raised (M/H)
