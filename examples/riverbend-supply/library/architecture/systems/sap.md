---
type: Source System
title: SAP (Riverbend sales and cost)
description: "Riverbend's SAP system, the single source of sales and cost data for the engagement, read with read-only access."
tags: [source-system, sap]
x-sd-engagement: riverbend-margin
sources:
  - id: plan
    resource: "project://outputs/plan/project-plan.md"
    title: Project Plan, Baseline v1.0
    last_modified: "2026-12-01T17:00:00Z"
  - id: pu03
    resource: "project://outputs/updates/progress-update-03-2027-01-15.md"
    title: "Progress Update #3"
    last_modified: "2027-01-15T20:58:00Z"
generated: { by: "claude-code/claude-opus-5-5", at: "2027-01-15T21:05:00Z" }
---

SAP is the only source of sales and cost; online orders already flow into it.[^plan] The project team reads it with read-only access, granted by [Priya Raman](../../engagement/stakeholders/priya-raman.md). Access arrived on 6 January 2027, against a need-by date of 28 December, because approval was held over the holiday change freeze ([DEV-001](../../changes/DEV-001-single-source-of-daily-data-o1.md)).[^pu03]

# Structure that matters

- The first 11 branches record sales in SAP company code 1000; the three branches acquired in 2024 (Dayton North, Springfield, Xenia) are in a separate company code, 2000, and need their own extract configuration.[^pu03]
- Drop-ship billing documents carry no plant on the item line, so a drop-shipped sale cannot be tied to a branch from the record itself ([R-05](../../risks/R-05-sales-cant-be-credited-to-branch.md)).[^pu03]
- The overnight refresh completes by about 5:30 a.m. on average (latest 6:10 a.m. in the first weeks), ahead of the 7:00 a.m. target for branch managers ([O3](../../outcomes/O3-branch-managers-begin-each-day-with.md)).[^pu03]

[^plan]: Project Plan, Baseline v1.0
[^pu03]: Progress Update #3
