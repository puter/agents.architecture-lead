---
type: Input
title: IN-001 — Riverbend discovery 3-Nov.md
description: "Notes received 2026-11-03: Discovery session notes: margin latency, SAP as the source, standard cost, 14 branches."
tags: [input, notes]
x-sd-engagement: riverbend-margin
x-sd-id: IN-001
x-sd-state: absorbed
sources:
- id: intake
  resource: "project://outputs/intake/ledger.yaml"
  title: Intake ledger
  last_modified: "2027-01-15T21:40:00Z"
generated: { by: "claude-code/claude-opus-5-5", at: "2027-01-15T21:05:00Z" }
---

<!-- okf-sync:begin -->
- **What it was:** Discovery session notes: margin latency, SAP as the source, standard cost, 14 branches (notes, received 2026-11-03, originally `Riverbend discovery 3-Nov.md`)
- **Where it is now:** `sources/IN-001-discovery-notes-2026-11-03.md`
- **State:** absorbed
- **What it fed:**
  - assumption: SAP is the only source of sales and cost; web orders post into SAP → [A-01](../assumptions/A-01-sap-is-only-source-of-sales.md)
  - assumption: Margin is calculated from SAP standard cost → [A-02](../assumptions/A-02-margin-from-sap-standard-cost.md)
  - assumption: 14 branches; none planned to open → [A-04](../assumptions/A-04-14-branches-no-new-branches-open.md)
  - requirement: Margin seen only ~10 business days after month-end; ~4 days of manual work → `project-plan.md` (problem statement)
<!-- okf-sync:end -->
